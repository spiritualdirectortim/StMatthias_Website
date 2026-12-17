#!/usr/bin/env python3
"""Regenerate the shared and data-driven regions of the St. Matthias site.

The site is plain static HTML. Shared pieces (header, mobile drawer, footer) and
data-driven pieces (events, giving options) live between marker comments:

    <!-- build:NAME -->  ...generated...  <!-- /build:NAME -->

Sources (edit these, never the generated HTML):
    data/site.json     parish facts, navigation, footer
    data/events.json   every event on the site
    data/giving.json   every giving option on the site
    data/image-alt.json   alt text for every photo

Usage:
    python3 scripts/build.py           rewrite the pages
    python3 scripts/build.py --check   exit 1 if any page is out of date
    python3 scripts/build.py --today 2026-11-04   build as of a given date

Standard library only. Python 3.8+.
"""

import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from html import escape
from urllib.parse import quote_plus
from pathlib import Path

import art as artwork

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# page file -> nav id used for aria-current (None for none)
PAGES = {
    "index.html": None,
    "about-us/index.html": "about-us",
    "sacraments/index.html": "sacraments",
    "faith-formation/index.html": "faith-formation",
    "ministries/index.html": "ministries",
    "events/index.html": "events",
    "support-us/index.html": "support-us",
    "privacy/index.html": None,
    "404.html": None,   # shown for any address that does not exist; kept out of search results
}

CHEVRON = (
    '<svg class="chev" viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false">'
    '<path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)
NEW_TAB = '<span class="visually-hidden"> (opens in a new tab)</span>'


def e(text):
    return escape(str(text), quote=True)


# ---------------------------------------------------------------- photos

# Web-ready photos, named by image slot: <name>-<width>.webp (see that folder's README).
# A slot with no matching file keeps its solid-colour placeholder.
PHOTO_DIR = "images/GeminiGeneratedImages/web"
FALLBACK_PHOTO = "events-weekend-mass-1200.webp"   # stands in for an event that has no photo yet
FALLBACK_NAME = "events-weekend-mass"
PHOTO_SIZES = {          # file widths available per kind, and their height at the largest width
    "hero": ([1200, 2400], 1340),
    "event": ([960], 540),
    "giving": ([800], 600),
}


ALT = {}   # photo name (file name without its width) -> alt text, from data/image-alt.json


def alt(name):
    """The alt text for a photo, ready for an attribute ("" if none has been written yet)."""
    return e(ALT.get(name, ""))


def photo(cls, slot, name, kind, sizes="100vw", eager=False):
    """An <img> for `name` if its files exist, else the original placeholder <div>."""
    widths, height = PHOTO_SIZES[kind]
    files = [(w, "%s/%s-%d.webp" % (PHOTO_DIR, name, w)) for w in widths]
    if not all((ROOT / f).exists() for _, f in files):
        return '<div class="%s" data-image-slot="%s" aria-hidden="true"></div>' % (cls, e(slot))
    srcset = ""
    if len(files) > 1:
        srcset = ' srcset="%s" sizes="%s"' % (", ".join("/%s %dw" % (f, w) for w, f in files), sizes)
    loading = ' fetchpriority="high"' if eager else ' loading="lazy"'
    return ('<img class="%s" data-image-slot="%s" src="/%s"%s width="%d" height="%d" alt="%s" decoding="async"%s>'
            % (cls, e(slot), files[-1][1], srcset, files[-1][0], height, alt(name), loading))


def load(name):
    with open(DATA / name, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- dates

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS_ABBR = [m[:3] for m in MONTHS]
DAYS_ABBR = [d[:3] for d in DAYS]


def parse(ts):
    return datetime.fromisoformat(ts)


def fmt_time(dt):
    if dt.hour == 12 and dt.minute == 0:
        return "noon"
    hour = dt.hour % 12 or 12
    return "%d:%02d %s" % (hour, dt.minute, "a.m." if dt.hour < 12 else "p.m.")


def fmt_range(start, end):
    same_half = (start.hour < 12) == (end.hour < 12)
    if same_half and not (end.hour == 12 and end.minute == 0):
        return "%s–%s" % (fmt_time(start).rsplit(" ", 1)[0], fmt_time(end))
    return "%s–%s" % (fmt_time(start), fmt_time(end))


def fmt_date(dt, year):
    text = "%s, %s %d" % (DAYS[dt.weekday()], MONTHS[dt.month - 1], dt.day)
    if dt.year != year:
        text += ", %d" % dt.year
    return text


def when(event, year):
    """Return (date_label, time_label, iso_start or None, iso_end or None)."""
    if event.get("recurrence"):
        return event["recurrence"], event.get("time", ""), None, None
    sessions = [(parse(s["start"]), parse(s["end"]) if s.get("end") else None, s.get("showEnd"))
                for s in event["sessions"]]
    first, last = sessions[0], sessions[-1]
    end = last[1] or last[0] + timedelta(hours=1)
    dates = {s[0].date() for s in sessions}

    def t(s):
        return fmt_range(s[0], s[1]) if (s[2] and s[1]) else fmt_time(s[0])

    if len(dates) == 1:
        date_label = fmt_date(first[0], year)
        times = [t(s) for s in sessions]
        time_label = times[0] if len(times) == 1 else ", ".join(times[:-1]) + " and " + times[-1]
    else:
        a, b = first[0], last[0]
        if a.month == b.month and a.year == b.year:
            date_label = "%s %d–%d" % (MONTHS[a.month - 1], a.day, b.day)
        else:
            date_label = "%s %d – %s %d" % (MONTHS[a.month - 1], a.day, MONTHS[b.month - 1], b.day)
        if a.year != year:
            date_label += ", %d" % a.year
        # Repeating weekly sessions (e.g. two weekends of Masses) list each weekday-time once.
        labels = []
        for s in sessions:
            label = "%s %s" % (DAYS[s[0].weekday()], t(s))
            if label not in labels:
                labels.append(label)
        time_label = " · ".join(labels)
    date_label = event.get("dateLabel", date_label)
    time_label = event.get("timeLabel", time_label)
    return date_label, time_label, first[0].isoformat(), end.isoformat()


def stays_until(start, end):
    """When a past event comes off the site: midnight at the end of the day it is on (Pacific),
    or when it ends if that is later (a Mass that runs past midnight)."""
    midnight = datetime(start.year, start.month, start.day, tzinfo=start.tzinfo) + timedelta(days=1)
    return max(end, midnight)


def event_until(event):
    """When the whole event comes off the site (None for weekly and monthly gatherings)."""
    if event.get("recurrence"):
        return None
    return max(session_until(s) for s in event["sessions"])


def event_start(event):
    return None if event.get("recurrence") else parse(event["sessions"][0]["start"])


def upcoming(events, now):
    """Published events still on the site (until midnight after their last date), recurring first, then by date."""
    out = []
    for ev in events:
        if ev.get("status") != "verified":
            raise SystemExit("events.json: '%s' is not verified; only verified events are published." % ev.get("id"))
        until = event_until(ev)
        if until is not None and until <= now:
            continue
        out.append(ev)
    recurring = [ev for ev in out if ev.get("recurrence")]
    dated = sorted((ev for ev in out if not ev.get("recurrence")), key=event_start)
    return recurring + dated


def expires_attr(ev):
    """When js/events.js takes the event off the page: midnight after its last date."""
    until = event_until(ev)
    return ' data-expires="%s"' % e(until.isoformat()) if until else ""


def event_href(ev):
    return "/events/#%s" % ev["id"]


def time_html(date_label, iso):
    if iso:
        return '<time datetime="%s">%s</time>' % (e(iso), e(date_label))
    return e(date_label)


# ---------------------------------------------------------------- navigation

def nav_children(item, giving):
    if item.get("childrenFrom") == "giving":
        # Every active giving option, linked to its card on the Support Us page so visitors
        # stay on the parish site until they choose to give.
        return [{"label": opt["name"], "href": "/support-us/#%s" % opt["id"]} for opt in active_giving(giving)]
    return item.get("children", [])


def is_external(href):
    return href.startswith("http")


def render_header(site, giving, current):
    p = site["parish"]
    items = []
    for item in site["nav"]:
        kids = nav_children(item, giving)
        cls = ["nav-item"]
        if kids:
            cls.append("has-sub")
        if item.get("style"):
            cls.append("nav-item-" + item["style"])
        current_attr = ' aria-current="page"' if current == item["id"] else ""
        if item.get("style") == "external":
            link = ('<a class="nav-link nav-external" href="%s" target="_blank" rel="noopener">%s%s</a>'
                    % (e(item["href"]), e(item["label"]), NEW_TAB))
        else:
            link = '<a class="nav-link" href="%s"%s>%s</a>' % (e(item["href"]), current_attr, e(item["label"]))
        parts = ['<li class="%s">' % " ".join(cls), link]
        if kids:
            sub_id = "sub-" + item["id"]
            parts.append('<button class="sub-toggle" type="button" aria-expanded="false" aria-controls="%s">'
                         '<span class="visually-hidden">%s menu</span>%s</button>' % (sub_id, e(item["label"]), CHEVRON))
            parts.append('<ul class="subnav" id="%s">' % sub_id)
            for kid in kids:
                parts.append("<li>%s</li>" % ext_link(kid["label"], kid["href"]))
            parts.append("</ul>")
        parts.append("</li>")
        items.append("".join(parts))

    drawer_items = []
    for i, item in enumerate(site["nav"]):
        kids = nav_children(item, giving)
        cls = ["drawer-item"]
        if item.get("style"):
            cls.append("drawer-item-" + item["style"])
        current_attr = ' aria-current="page"' if current == item["id"] else ""
        if item.get("style") == "external":
            link = ('<a href="%s" target="_blank" rel="noopener">%s%s</a>'
                    % (e(item["href"]), e(item["label"]), NEW_TAB))
        else:
            link = '<a href="%s"%s>%s</a>' % (e(item["href"]), current_attr, e(item["label"]))
        row = ['<li class="%s"><div class="drawer-row">' % " ".join(cls), link]
        if kids:
            sub_id = "dsub-" + item["id"]
            row.append('<button class="drawer-sub-toggle" type="button" aria-expanded="false" aria-controls="%s">'
                       '<span class="visually-hidden">Show %s links</span>%s</button>' % (sub_id, e(item["label"]), CHEVRON))
        row.append("</div>")
        if kids:
            row.append('<ul class="drawer-sub" id="dsub-%s" hidden>' % item["id"])
            for kid in kids:
                row.append("<li>%s</li>" % ext_link(kid["label"], kid["href"]))
            row.append("</ul>")
        row.append("</li>")
        drawer_items.append("".join(row))

    pills = "".join(
        '<span class="pill"><span class="pill-day">%s</span><span class="pill-time">%s</span></span>'
        % (e(m["day"]), e(m["time"])) for m in p["massTimes"])

    return "\n".join([
        '<header class="site-header">',
        '  <div class="container header-inner">',
        '    <div class="header-start">',
        '    <a class="brand" href="/" aria-label="%s home" data-load style="--d:0ms">' % e(p["shortName"]),
        '      <img class="brand-mark" src="%s-128.webp" srcset="%s-128.webp 1x, %s-256.webp 2x" width="128" height="128" alt="">' % (LOGO, LOGO, LOGO),
        '      <span class="brand-text"><span class="brand-name">%s</span><span class="brand-tag">%s</span></span>'
        % (e(p["shortName"]), e(p["tagline"])),
        "    </a>",
        '    <a class="btn btn-primary btn-sm header-join" href="%s" target="_blank" rel="noopener" data-load style="--d:60ms">Join Us%s</a>'
        % (e(p["registrationUrl"]), NEW_TAB),
        "    </div>",
        '    <nav class="nav-primary" aria-label="Primary" data-load style="--d:120ms">',
        '      <ul class="nav-list">',
        "\n".join("        " + li for li in items),
        "      </ul>",
        "    </nav>",
        '    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open menu" data-load style="--d:120ms">',
        "      <span></span><span></span><span></span>",
        "    </button>",
        "  </div>",
        "</header>",
        "",
        '<div class="drawer" id="drawer" aria-hidden="true">',
        '  <div class="drawer-scrim"></div>',
        '  <div class="drawer-panel" role="dialog" aria-modal="true" aria-label="Menu">',
        '    <div class="drawer-top">',
        '      <a class="drawer-title" href="/"><img src="%s-128.webp" width="128" height="128" alt="" loading="lazy">%s</a>' % (LOGO, e(p["shortName"])),
        '      <button class="drawer-close" type="button" aria-label="Close menu">',
        '        <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
        "      </button>",
        "    </div>",
        '    <nav class="drawer-nav" aria-label="Mobile">',
        "      <ul>",
        "\n".join("        " + li for li in drawer_items),
        "      </ul>",
        "    </nav>",
        '    <a class="btn btn-primary drawer-join" href="%s" target="_blank" rel="noopener">Join Us%s</a>' % (e(p["registrationUrl"]), NEW_TAB),
    '    <div class="drawer-meta">',
        "      <strong>Mass this weekend</strong>",
        '      <div class="pills">%s</div>' % pills,
        '      <address>%s<br>%s, %s %s<br><a href="%s">%s</a></address>'
        % (e(p["street"]), e(p["city"]), e(p["region"]), e(p["postalCode"]), e(p["phoneHref"]), e(p["phone"])),
        "    </div>",
        "  </div>",
        "</div>",
    ])


def ext_link(label, href, cls=None):
    c = ' class="%s"' % cls if cls else ""
    if is_external(href):
        return '<a%s href="%s" target="_blank" rel="noopener">%s%s</a>' % (c, e(href), e(label), NEW_TAB)
    return '<a%s href="%s">%s</a>' % (c, e(href), e(label))


def footer_name(name):
    """The parish name in the footer: "St. Matthias" over "Catholic Church"."""
    first, sep, rest = name.partition(" Catholic ")
    if not sep:
        return e(name)
    return '<span>%s</span> <span>Catholic %s</span>' % (e(first), e(rest))


def render_footer(site, year):
    p = site["parish"]
    legal = site.get("legal", {})
    nav_by_id = {item["id"]: item for item in site["nav"]}
    explore = "".join('<li><a href="%s">%s</a></li>' % (e(nav_by_id[i]["href"]), e(nav_by_id[i]["label"]))
                      for i in site["footer"]["explore"])
    action = "".join("<li>%s</li>" % ext_link(a["label"], a["href"]) for a in site["footer"]["takeAction"])
    times = "".join("<li><span>%s</span><strong>%s</strong></li>" % (e(m["day"]), e(m["time"])) for m in p["massTimes"])
    hours = ""
    if p.get("officeHours"):
        hours = "<br>Office hours: %s" % e(p["officeHours"])
    social = " &middot; ".join(ext_link(s["label"], s["url"]) for s in site["social"])

    identity = []
    if legal.get("legalName"):
        identity.append("<span>%s</span>" % e(legal["legalName"]))
    if legal.get("nonprofitStatus"):
        identity.append("<span>%s</span>" % e(legal["nonprofitStatus"]))
    if legal.get("ein"):
        identity.append("<span>EIN %s</span>" % e(legal["ein"]))
    identity_html = ('<p class="footer-legal">%s</p>' % " &middot; ".join(identity)) if identity else \
        "<!-- Legal identity: set legalName, nonprofitStatus, and ein in data/site.json once confirmed. -->"

    return "\n".join(line for line in [
        '<footer class="site-footer on-dark">',
        '  <div class="container">',
        '    <div class="footer-grid">',
        '      <div class="footer-brand">',
        '        <img class="footer-badge" src="%s-256.webp" srcset="%s-256.webp 1x, %s-512.webp 2x" width="256" height="256" alt="St. Matthias Parish logo" loading="lazy">' % (LOGO, LOGO, LOGO),
        '        <div class="footer-brand-name">',
        '          <h2>Contact</h2>',
        "          <strong>%s</strong>" % footer_name(p["name"]),
        "        </div>",
        "        <address>%s<br>%s, %s %s<br>" % (e(p["street"]), e(p["city"]), e(p["region"]), e(p["postalCode"])),
        '          <a href="%s">%s</a><br>' % (e(p["phoneHref"]), e(p["phone"])),
        '          <a href="mailto:%s">%s</a>%s</address>' % (e(p["email"]), e(p["email"]), hours),
        "      </div>",
        "      <div>",
        "        <h2>Mass</h2>",
        '        <ul class="footer-times">%s</ul>' % times,
        '        <ul class="footer-links footer-links-tight">',
        "          <li>%s</li>" % ext_link("Get directions", p["directionsUrl"]),
        "          <li>%s</li>" % ext_link("Watch the livestream", p["livestreamUrl"]),
        "        </ul>",
        "      </div>",
        "      <div>",
        "        <h2>Explore</h2>",
        '        <ul class="footer-links">%s</ul>' % explore,
        "      </div>",
        "      <div>",
        "        <h2>Take Action</h2>",
        '        <ul class="footer-links">%s</ul>' % action,
        "      </div>",
        "    </div>",
        '    <div class="footer-bottom">',
        '      <div class="footer-identity">',
        "        <p>&copy; %d %s &middot; %s</p>" % (year, e(p["shortName"]), e(p["archdiocese"])),
        "        " + identity_html,
        "      </div>",
        ('      <p class="footer-social">%s</p>' % social) if social else None,
        "    </div>",
        "  </div>",
        "</footer>",
    ] if line is not None)


# ---------------------------------------------------------------- events

STAGE_LIMIT = 5          # slides shown in the homepage hero carousel
SIMBANG_LENGTH = timedelta(minutes=90)   # how long a night's Mass runs (Next Mass bar, "Happening now")
LOGO = "/images/logo/st-matthias-logo"

STAR = ('<svg class="sg-star" viewBox="0 0 16 16" width="12" height="12" aria-hidden="true" focusable="false">'
        '<path d="M8 0 9.3 4.9 13.7 2.3 11.1 6.7 16 8 11.1 9.3 13.7 13.7 9.3 11.1 8 16 6.7 11.1 2.3 13.7 '
        '4.9 9.3 0 8 4.9 6.7 2.3 2.3 6.7 4.9Z" fill="currentColor"/></svg>')
PLAY = ('<svg class="ico-play" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false">'
        '<path d="M6.5 4.2v11.6a.8.8 0 0 0 1.2.7l9.3-5.8a.8.8 0 0 0 0-1.4L7.7 3.5a.8.8 0 0 0-1.2.7Z" fill="currentColor"/></svg>')
ARROW_L = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m14.5 5-7 7 7 7"/></svg>'
ARROW_R = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m9.5 5 7 7-7 7"/></svg>'
SKY = '<canvas class="sky" data-sky aria-hidden="true"></canvas>'


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def session_end(s):
    return parse(s["end"]) if s.get("end") else parse(s["start"]) + timedelta(hours=1)


def session_until(s):
    return stays_until(parse(s["start"]), session_end(s))


def next_session(ev, now):
    """(start, end) of the first session still on the site, so one that ended earlier today still
    counts until midnight (the last session if none is)."""
    pairs = [(parse(s["start"]), session_end(s), session_until(s)) for s in ev["sessions"]]
    for start, end, until in pairs:
        if until > now:
            return start, end
    return pairs[-1][:2]


def timeline_start(ev, now):
    """Where an entry sits in a timeline: its next date, or today for a drive or collection that is
    already under way (one long session), so it stays with the current week until it ends."""
    start, end = next_session(ev, now)
    if start < now < end and end - start > timedelta(days=1):
        return now.astimezone(start.tzinfo)
    return start


ANNOUNCE_LIMIT = 3       # announcements shown on the homepage; the rest are on /events/


def announcements(events_doc, now):
    """The bulletin's announcements still current, in the bulletin's order (data/events.json)."""
    out = []
    for a in events_doc.get("announcements", []):
        if a.get("status") != "verified":
            raise SystemExit("events.json: announcement '%s' is not verified; only verified ones are published." % a.get("id"))
        if not a.get("sessions"):
            raise SystemExit("events.json: announcement '%s' needs 'sessions' (its date, or first and last day)." % a.get("id"))
        if event_until(a) > now:
            out.append(a)
    return out


def sessions_attr(ev, now):
    """Remaining sessions for js/events.js as start/end/until (until = midnight after that date):
    sorts the homepage and writes "Today", "Tomorrow"."""
    if ev.get("recurrence"):
        return ""
    pairs = ["%s/%s/%s" % (s["start"], session_end(s).isoformat(), session_until(s).isoformat())
             for s in ev["sessions"] if session_until(s) > now]
    return ' data-sessions="%s"' % e(" ".join(pairs))


def advent_sundays(year):
    """The four Sundays of Advent in `year` (the last falls on or before December 24)."""
    d = date(year, 12, 24)
    while d.weekday() != 6:
        d -= timedelta(days=1)
    return [d - timedelta(weeks=3 - i) for i in range(4)]


def advent_year(d):
    return d.year if d.month >= 11 else d.year - 1


def tone_of(ev, now):
    """The colour mood of an event's card: Advent violet, rose for Gaudete Sunday, Christmas gold."""
    if ev.get("tone"):
        return ev["tone"]
    if ev.get("recurrence"):
        return "navy"
    d = next_session(ev, now)[0].date()
    if ev.get("season") == "advent-christmas":
        year = advent_year(d)
        if d >= date(year, 12, 24):
            return "gold"
        return "rose" if d == advent_sundays(year)[2] else "violet"
    return "navy"


def has_photo(ev):
    return (ROOT / PHOTO_DIR / ("event-%s-960.webp" % ev["id"])).exists()


MISSING_PHOTOS = []


def media(ev, cls, eager=False):
    """The event's photo. An event without one borrows the weekend Mass photo (never a drawing)
    and is listed when the build finishes, so its own photo can be added."""
    if has_photo(ev):
        return photo(cls + " media-ph", "event-%s" % ev["id"], "event-%s" % ev["id"], "event", eager=eager)
    if ev["id"] not in MISSING_PHOTOS:
        MISSING_PHOTOS.append(ev["id"])
    return ('<img class="%s media-ph" data-image-slot="event-%s" src="/%s/%s" width="1200" height="900" alt="%s" decoding="async"%s>'
            % (cls, e(ev["id"]), PHOTO_DIR, FALLBACK_PHOTO, alt(FALLBACK_NAME), ' fetchpriority="high"' if eager else ' loading="lazy"'))


def date_badge(ev):
    """(top, middle, bottom, modifier) for a date tile."""
    if ev.get("dateBadge"):
        top, mid, bottom = ev["dateBadge"]
        return top, mid, bottom, " is-word"
    if ev.get("recurrence"):
        return "Every", "week", "", " is-word"
    a, b = parse(ev["sessions"][0]["start"]), parse(ev["sessions"][-1]["start"])
    if a.date() == b.date():
        return DAYS_ABBR[a.weekday()], str(a.day), MONTHS_ABBR[a.month - 1], ""
    month = MONTHS_ABBR[a.month - 1] if a.month == b.month else "%s–%s" % (MONTHS_ABBR[a.month - 1], MONTHS_ABBR[b.month - 1])
    return "%s–%s" % (DAYS_ABBR[a.weekday()], DAYS_ABBR[b.weekday()]), "%d–%d" % (a.day, b.day), month, " is-range"


def date_tile(ev):
    top, mid, bottom, mod = date_badge(ev)
    return ('<p class="date-tile%s" aria-hidden="true"><span>%s</span><strong>%s</strong><span>%s</span></p>'
            % (mod, e(top), e(mid), e(bottom)))


def short_when(ev):
    """A few words for a carousel tab: "Mon, Dec 7"."""
    if ev.get("recurrence"):
        return ev["recurrence"]
    if ev.get("dateBadge"):
        return ev.get("dateLabel", " ".join(ev["dateBadge"]))
    a, b = parse(ev["sessions"][0]["start"]), parse(ev["sessions"][-1]["start"])
    if a.date() == b.date():
        return "%s, %s %d" % (DAYS_ABBR[a.weekday()], MONTHS_ABBR[a.month - 1], a.day)
    if a.month == b.month:
        return "%s %d–%d" % (MONTHS_ABBR[a.month - 1], a.day, b.day)
    return "%s %d – %s %d" % (MONTHS_ABBR[a.month - 1], a.day, MONTHS_ABBR[b.month - 1], b.day)


def event_actions(ev):
    out = ""
    for key in ("action", "registration"):
        if ev.get(key):
            a = ev[key]
            out += '<p class="event-action">%s</p>' % ext_link(a["label"], a["url"], cls="link-arrow")
    return out


def simbang_entries(sg, now):
    """The highlighted Simbang Gabi nights (ours and our sister parish's) as event-like entries,
    so they take their place in date order on the homepage and in the season's timeline."""
    out = []
    if not sg:
        return out
    total = len(sg["nights"])
    for n, night in enumerate(sg["nights"], start=1):
        if not night.get("highlight"):
            continue
        start = parse(night["start"])
        end = start + SIMBANG_LENGTH
        if stays_until(start, end) <= now:
            continue
        short = re.sub(r"\s+Church$", "", night["church"])
        out.append({
            "id": "simbang-gabi-" + slug(short),
            "title": "Simbang Gabi at %s" % short,
            "category": "Simbang Gabi · %s" % night["highlight"],
            "sessions": [{"start": night["start"], "end": end.isoformat()}],
            "location": "%s, %s" % (night["church"], night["city"]),
            "description": "Night %s of Simbang Gabi, the %s-night Christmas novena of evening Masses shared by the parishes of the "
                           "South San Mateo Deanery. Everyone is welcome."
                           % (NUMBER_WORDS.get(n, str(n)), NUMBER_WORDS.get(total, str(total))),
            "tone": "night", "season": sg.get("season"),
            "href": "/events/#simbang-gabi",
            "action": {"label": "See all %s nights" % NUMBER_WORDS.get(total, str(total)), "url": "/events/#simbang-gabi"},
        })
    return out


def home_entries(events, events_doc, now):
    """(dated, recurring) for the homepage: every dated event plus our Simbang Gabi nights, soonest first."""
    shown = [ev for ev in events if ev.get("homepage", True)]
    dated = [ev for ev in shown if not ev.get("recurrence")] + simbang_entries(events_doc.get("simbangGabi"), now)
    dated.sort(key=lambda ev: next_session(ev, now)[0])
    return dated, [ev for ev in shown if ev.get("recurrence")]


def entry_href(ev):
    return ev.get("href") or event_href(ev)


# ----- homepage: Next Mass bar

def render_massbar(site, events, events_doc, now):
    p = site["parish"]
    weekly = [{"d": m["weekday"], "h": m["hour"], "m": m["minute"], "day": m["day"], "time": m["time"],
               "live": bool(m.get("livestream"))} for m in p["massTimes"] if "weekday" in m]
    special = []
    for ev in events:
        if ev.get("mass") and not ev.get("recurrence"):
            for s in ev["sessions"]:
                if session_end(s) >= now:
                    special.append({"s": s["start"], "e": session_end(s).isoformat(), "n": ev["title"]})
    for night in (events_doc.get("simbangGabi") or {}).get("nights", []):
        start = parse(night["start"])
        if night.get("home") and start + SIMBANG_LENGTH >= now:
            special.append({"s": night["start"], "e": (start + SIMBANG_LENGTH).isoformat(), "n": "Simbang Gabi"})
    special.sort(key=lambda x: parse(x["s"]))
    week = "".join('<li><span>%s</span><strong>%s</strong>%s</li>'
                   % (e(m["day"][:3]), e(m["time"]), "<em>streamed live</em>" if m.get("livestream") else "")
                   for m in p["massTimes"])
    plain = " &middot; ".join("%s %s" % (e(m["day"]), e(m["time"])) for m in p["massTimes"])
    return "\n".join([
        '<div class="massbar" data-massbar data-length="%d" data-weekly="%s" data-special="%s" data-live-url="%s" data-latest-url="%s" data-channel="%s">'
        % (p.get("massLengthMinutes", 60), e(json.dumps(weekly, separators=(",", ":"))),
           e(json.dumps(special, separators=(",", ":"))), e(p["livestreamUrl"]), e(p["latestMassUrl"]), e(p["youtubeChannelId"])),
        '  <div class="container massbar-inner">',
        '    <div class="massbar-next">',
        '      <span class="massbar-dot" aria-hidden="true"></span>',
        '      <p class="massbar-text"><span class="massbar-label" data-mass-label>Mass this weekend</span>'
        '<strong class="massbar-when" data-mass-when>%s</strong><span class="massbar-name" data-mass-name hidden></span></p>' % plain,
        "    </div>",
        '    <p class="massbar-count" data-mass-count hidden aria-hidden="true">'
        '<span><b data-u="d">0</b><i>days</i></span><span><b data-u="h">00</b><i>hrs</i></span>'
        '<span><b data-u="m">00</b><i>min</i></span><span><b data-u="s">00</b><i>sec</i></span></p>',
        '    <ul class="massbar-week" aria-label="Weekend Mass times">%s</ul>' % week,
        '    <div class="massbar-actions">',
        '      <a class="massbar-watch" href="%s" target="_blank" rel="noopener" data-watch="latest">%s<span data-watch-label>Watch the latest Mass</span>'
        '<span class="visually-hidden" data-watch-newtab> (opens YouTube in a new tab)</span></a>' % (e(p["latestMassUrl"]), PLAY),
        '      <a class="massbar-link" href="%s" target="_blank" rel="noopener">Directions%s</a>' % (e(p["directionsUrl"]), NEW_TAB),
        "    </div>",
        "  </div>",
        "</div>",
    ])


# ----- homepage: hero carousel of the closest upcoming events

def render_stage(dated, year, now, site, massbar):
    # Every upcoming event gets a slide; all but the first STAGE_LIMIT start hidden. When one
    # of the five ends, js/events.js removes it and the next one moves up, so the hero stays
    # full between builds instead of running out.
    slides = []
    for i, ev in enumerate(dated):
        date_label, time_label, iso, _ = when(ev, year)
        first = i == 0
        bg = ""
        if has_photo(ev):
            bg = ('<img class="stage-bg-img" src="/%s/event-%s-960.webp" width="960" height="540" alt="" decoding="async"%s>'
                  % (PHOTO_DIR, e(ev["id"]), ' fetchpriority="high"' if first else ' loading="lazy"'))
        state = ' class="stage-slide is-active"' if first else ' class="stage-slide" aria-hidden="true"'
        slides.append("\n".join([
            '<article%s data-slide data-id="%s" data-tone="%s" data-tab="%s"%s%s%s aria-roledescription="slide" aria-labelledby="stage-%s">'
            % (state, e(ev["id"]), tone_of(ev, now), e(short_when(ev)), expires_attr(ev), sessions_attr(ev, now),
               " hidden" if i >= STAGE_LIMIT else "", e(ev["id"])),
            '  <div class="stage-bg" aria-hidden="true">%s</div>' % bg,
            '  <div class="container stage-grid">',
            '    <div class="stage-copy">',
            '      <p class="stage-kicker"><span class="chip-rel" data-rel hidden></span><span class="stage-cat">%s</span></p>' % e(ev["category"]),
            '      <h2 class="stage-title" id="stage-%s">%s</h2>' % (e(ev["id"]), e(ev["title"])),
            '      <p class="stage-meta"><strong>%s</strong><span>%s</span><span>%s</span></p>'
            % (time_html(date_label, iso), e(time_label), e(ev["location"])),
            '      <p class="stage-desc">%s</p>' % e(ev["description"]),
            '      <div class="btn-row"><a class="btn btn-primary" href="%s">Event details<span class="visually-hidden">: %s</span></a></div>'
            % (e(entry_href(ev)), e(ev["title"])),
            "    </div>",
            '    <div class="stage-card" data-tilt>',
            '      <div class="stage-card-inner">',
            "        " + media(ev, "stage-media", eager=first),
            "        " + date_tile(ev),
            "      </div>",
            "    </div>",
            "  </div>",
            "</article>",
        ]))
    p = site["parish"]
    times = "".join("<span>%s %s</span>" % (e(m["day"]), e(m["time"])) for m in p["massTimes"])
    slides.append("\n".join([
        '<article class="stage-slide%s" data-slide-fallback data-tone="navy"%s aria-labelledby="stage-fallback">'
        % ("" if dated else " is-active", " hidden" if dated else ""),
        '  <div class="stage-bg" aria-hidden="true"><img class="stage-bg-img" src="/%s/hero-weekend-mass-1200.webp" width="1200" height="670" alt="" decoding="async" loading="lazy"></div>' % PHOTO_DIR,
        '  <div class="container stage-grid">',
        '    <div class="stage-copy">',
        '      <p class="stage-kicker"><span class="stage-cat">Join us this weekend</span></p>',
        '      <h2 class="stage-title" id="stage-fallback">Mass at St. Matthias</h2>',
        '      <p class="stage-meta"><strong>%s</strong><span>%s</span></p>' % (times, e("St. Matthias Church")),
        '      <p class="stage-desc">New events are added regularly. Until then, come pray with us this weekend.</p>',
        '      <div class="btn-row"><a class="btn btn-primary" href="/events/">See the calendar</a></div>',
        "    </div>",
        '    <div class="stage-card" data-tilt><div class="stage-card-inner">%s</div></div>' % ('<img class="stage-media media-ph" data-image-slot="featured-event-fallback" src="/%s/%s" width="1200" height="900" alt="%s" decoding="async" loading="lazy">' % (PHOTO_DIR, FALLBACK_PHOTO, alt(FALLBACK_NAME))),
        "  </div>",
        "</article>",
    ]))
    return "\n".join([
        '<section class="stage on-dark" data-stage aria-roledescription="carousel" aria-label="Coming up next at St. Matthias">',
        "  " + SKY,
        massbar,
        '  <div class="stage-slides" data-stage-slides>',
        "\n".join(slides),
        "  </div>",
        '  <div class="container stage-chrome" data-stage-chrome hidden>',
        '    <div class="stage-tabs" data-stage-tabs role="group" aria-label="Choose an event"></div>',
        '    <div class="stage-ctrl">',
        '      <button class="stage-btn" type="button" data-stage-prev aria-label="Previous event">%s</button>' % ARROW_L,
        '      <button class="stage-btn" type="button" data-stage-pause aria-pressed="false" aria-label="Pause the slideshow">'
        '<svg class="ico-pause" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 6v12M15 6v12"/></svg>'
        '<svg class="ico-resume" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8.5 5.5v13l10-6.5z"/></svg></button>',
        '      <button class="stage-btn" type="button" data-stage-next aria-label="Next event">%s</button>' % ARROW_R,
        "    </div>",
        "  </div>",
        '  <p class="visually-hidden" data-stage-status aria-live="polite"></p>',
        '  <a class="stage-scroll" href="#upcoming" aria-hidden="true" tabindex="-1"><span>Scroll</span></a>',
        "</section>",
    ])


# ----- homepage: the rest of the events, in date order

def rail_card(ev, year, now, month):
    date_label, time_label, iso, _ = when(ev, year)
    return "\n".join([
        '<li class="rail-card" data-id="%s" data-tone="%s" data-month="%s"%s%s>'
        % (e(ev["id"]), tone_of(ev, now), e(month), expires_attr(ev), sessions_attr(ev, now)),
        '  <a class="rail-link" href="%s">' % e(entry_href(ev)),
        '    <span class="rail-media-wrap">%s%s</span>' % (media(ev, "rail-media").replace("<div", "<span").replace("</div>", "</span>"),
                                                         date_tile(ev).replace("<p", "<span").replace("</p>", "</span>")),
        '    <span class="rail-body">',
        '      <span class="rail-kicker"><span class="chip-rel" data-rel hidden></span><span class="eyebrow">%s</span></span>' % e(ev["category"]),
        '      <span class="rail-title" role="heading" aria-level="3">%s</span>' % e(ev["title"]),
        '      <span class="rail-when">%s &middot; %s</span>' % (time_html(date_label, iso), e(time_label)),
        '      <span class="rail-where">%s</span>' % e(ev["location"]),
        "    </span>",
        "  </a>",
        "</li>",
    ])


def render_rail(dated, recurring, year, now):
    cards = [rail_card(ev, year, now, MONTHS[next_session(ev, now)[0].month - 1]) for ev in dated]
    cards += [rail_card(ev, year, now, "Every week and every month") for ev in recurring]
    if not cards:
        return ""
    cards.append("\n".join([
        '<li class="rail-card rail-more">',
        '  <a class="rail-link" href="/events/"><span class="rail-more-inner"><span class="rail-more-mark" aria-hidden="true">%s</span>'
        '<span class="rail-title">See the whole calendar</span><span class="rail-when">Every date, with details and directions.</span></span></a>' % ARROW_R,
        "</li>",
    ]))
    return "\n".join([
        '<section class="rail" id="upcoming" data-rail aria-labelledby="rail-title">',
        '  <div class="rail-sticky">',
        '    <div class="container rail-head">',
        '      <div data-fx="rise">',
        '        <p class="overline">After that</p>',
        '        <h2 class="h-xl" id="rail-title">Everything ahead, <em>in order.</em></h2>',
        "      </div>",
        '      <div class="rail-tools">',
        '        <a class="link-arrow" href="/events/">Open the full calendar</a>',
        '        <button class="rail-btn" type="button" data-rail-prev aria-label="Earlier events">%s</button>' % ARROW_L,
        '        <button class="rail-btn" type="button" data-rail-pause aria-pressed="false" aria-label="Pause the moving events">'
        '<svg class="ico-pause" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 6v12M15 6v12"/></svg>'
        '<svg class="ico-resume" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8.5 5.5v13l10-6.5z"/></svg></button>',
        '        <button class="rail-btn" type="button" data-rail-next aria-label="Later events">%s</button>' % ARROW_R,
        "      </div>",
        "    </div>",
        '    <div class="rail-viewport" data-rail-viewport>',
        '      <ol class="rail-track" data-rail-track data-sort-upcoming>',
        "\n".join(cards),
        "      </ol>",
        "    </div>",
        '    <div class="container"><div class="rail-progress" aria-hidden="true"><span data-rail-progress></span></div></div>',
        "  </div>",
        "</section>",
    ])


# ----- homepage: announcements from the bulletin

def ann_card(a, year, now, hidden=False, on_events_page=False):
    """One announcement card. The homepage shows the short summary and links to the announcement's
    place in the /events/ timeline; the /events/ section shows the full text and links down to it."""
    date_label, time_label, iso, _ = when(a, year)
    href = "#%s" % a["id"] if on_events_page else event_href(a)
    action = ""
    if a.get("action"):
        action = ext_link(a["action"]["label"], a["action"]["url"], cls="link-arrow")
    details = "See it in the schedule" if on_events_page else "Details"
    text = a["description"] if on_events_page else (a.get("summary") or a["description"])
    return "\n".join([
        '<li class="ann-card" data-id="%s"%s%s%s>'
        % (e(a["id"]), expires_attr(a), sessions_attr(a, now), " hidden" if hidden else ""),
        '  <a class="ann-media" href="%s" tabindex="-1" aria-hidden="true">%s%s</a>'
        % (e(href), media(a, "ann-pic"), date_tile(a).replace("<p", "<span").replace("</p>", "</span>")),
        '  <div class="ann-body">',
        '    <p class="ann-kicker"><span class="chip-rel" data-rel hidden></span><span class="eyebrow">%s</span></p>' % e(a["category"]),
        '    <h3 class="ann-title"><a href="%s">%s</a></h3>' % (e(href), e(a["title"])),
        '    <p class="ann-when">%s &middot; %s</p>' % (time_html(date_label, iso), e(time_label)),
        '    <p class="ann-desc">%s</p>' % e(text),
        '    <p class="ann-actions"><a class="link-arrow" href="%s">%s<span class="visually-hidden">: %s</span></a>%s</p>'
        % (e(href), details, e(a["title"]), action),
        "  </div>",
        "</li>",
    ])


def render_events_announcements(events_doc, year, now):
    """Every current announcement from the bulletin, at the top of /events/. Each one also keeps
    its place in the season's timeline (or Looking ahead), which the cards link down to."""
    items = announcements(events_doc, now)
    if not items:
        return ""
    return "\n".join([
        '<section class="ann ann-events" id="announcements" aria-labelledby="ann-title" data-event-section>',
        '  <div class="container">',
        '    <div class="ann-head" data-fx="rise">',
        '      <p class="overline">From the bulletin</p>',
        '      <h2 class="h-xl" id="ann-title">Parish <em>announcements.</em></h2>',
        "    </div>",
        '    <ol class="ann-list" data-section-list data-fx-stagger>',
        "\n".join(ann_card(a, year, now, on_events_page=True) for a in items),
        "    </ol>",
        "  </div>",
        "</section>",
    ])


def render_home_announcements(events_doc, events, year, now):
    """The first three announcements from the current bulletin. Every current one is written into
    the page and all but three start hidden, so when one ends js/events.js moves the next one up."""
    items = announcements(events_doc, now)
    if not items:
        return ""
    cards = [ann_card(a, year, now, hidden=i >= ANNOUNCE_LIMIT) for i, a in enumerate(items)]
    extra = max(0, len(items) - ANNOUNCE_LIMIT)
    more_href = "/events/#announcements"
    return "\n".join([
        '<section class="ann" id="announcements" aria-labelledby="ann-title" data-event-section>',
        '  <div class="container">',
        '    <div class="ann-head" data-fx="rise">',
        '      <p class="overline">From the bulletin</p>',
        '      <h2 class="h-xl" id="ann-title">Parish <em>announcements.</em></h2>',
        "    </div>",
        '    <ol class="ann-list" data-section-list data-announce-limit="%d" data-fx-stagger>' % ANNOUNCE_LIMIT,
        "\n".join(cards),
        "    </ol>",
        '    <p class="ann-more" data-announce-more%s><a class="btn btn-secondary" href="%s"><span data-announce-count>%d more %s</span> on the Events page</a></p>'
        % ("" if extra else " hidden", e(more_href), extra, "announcement" if extra == 1 else "announcements"),
        "  </div>",
        "</section>",
    ])


# ----- homepage and /events/: Simbang Gabi

def lantern_string(sg):
    lamps = "".join('<li class="%s" style="--i:%d">%s</li>' % ("is-ours" if n.get("highlight") else "", i, artwork.mini_parol())
                    for i, n in enumerate(sg["nights"]))
    return '<ol class="lanterns" aria-hidden="true">%s</ol>' % lamps


def night_map(night):
    return night.get("mapUrl") or "https://www.google.com/maps/search/?api=1&query=" + quote_plus(
        "%s, %s, CA" % (night["church"], night["city"]))


def simbang_photos(sg):
    """Two overlapping photos, one per highlighted parish, for the homepage section."""
    shots = []
    for night in sg["nights"]:
        if not night.get("highlight"):
            continue
        name = "event-simbang-gabi-%s-960.webp" % slug(re.sub(r"\s+Church$", "", night["church"]))
        if (ROOT / PHOTO_DIR / name).exists():
            shots.append('<img class="sgh-photo media-ph" data-image-slot="%s" src="/%s/%s" width="960" height="540" alt="%s" decoding="async" loading="lazy">'
                         % (e(name[:-9]), PHOTO_DIR, name, alt(name[:-9])))
    if not shots:
        return ""
    return '    <div class="sgh-photos" data-fx="zoom" aria-hidden="true">%s</div>' % "".join(shots[:2])


def render_home_simbang(sg, now):
    """The homepage shows only the highlighted nights: St. Matthias and St. Charles."""
    if not sg:
        return ""
    total = NUMBER_WORDS.get(len(sg["nights"]), str(len(sg["nights"])))
    cards = []
    for n, night in enumerate(sg["nights"], start=1):
        start = parse(night["start"])
        end = start + SIMBANG_LENGTH
        until = stays_until(start, end)
        if not night.get("highlight") or until <= now:
            continue
        cards.append("\n".join([
            '<li class="sgh-night%s" data-expires="%s" data-sessions="%s/%s/%s">'
            % (" is-home" if night.get("home") else "", e(until.isoformat()), e(night["start"]), e(end.isoformat()), e(until.isoformat())),
            '  <p class="sg-tag">%s%s</p>' % (STAR, e(night["highlight"])),
            '  <p class="sgh-date"><span>%s</span><time datetime="%s">%s %d</time></p>'
            % (DAYS[start.weekday()], e(start.isoformat()), MONTHS[start.month - 1], start.day),
            '  <p class="sgh-time">%s <span class="chip-rel" data-rel hidden></span></p>' % fmt_time(start),
            '  <h3 class="sgh-church">%s</h3>' % e(night["church"]),
            '  <p class="sgh-city">%s &middot; Night %d of %d</p>' % (e(night["city"]), n, len(sg["nights"])),
            '  <a class="btn btn-ghost btn-sm" href="%s" target="_blank" rel="noopener">Get directions<span class="visually-hidden"> to %s, %s (opens in a new tab)</span></a>'
            % (e(night_map(night)), e(night["church"]), e(night["city"])),
            "</li>",
        ]))
    if not cards:
        return ""
    return "\n".join(p for p in [
        '<section class="sgh on-dark" id="simbang-gabi" aria-labelledby="sgh-title" data-event-section>',
        "  " + SKY,
        "  " + lantern_string(sg),
        '  <div class="container sgh-grid">',
        '    <div class="sgh-intro" data-fx="rise">',
        '      <p class="overline">%s</p>' % e(sg["overline"]),
        '      <h2 class="sgh-title" id="sgh-title">Simbang Gabi, <em>close to home.</em></h2>',
        '      <p class="copy">%s</p>' % e(sg["intro"]) if sg.get("intro") else "",
        '      <div class="btn-row"><a class="btn btn-primary" href="/events/#simbang-gabi">See all %s nights</a></div>' % total,
        '      <p class="sg-greeting" lang="fil">%s</p>' % e(sg["greeting"]) if sg.get("greeting") else "",
        "    </div>",
        simbang_photos(sg),
        '    <ol class="sgh-nights" data-section-list data-fx-stagger>',
        "\n".join(cards),
        "    </ol>",
        "  </div>",
        "</section>",
    ] if p)


def render_simbang_gabi(sg, now):
    """The deanery's Simbang Gabi novena, with our own nights emphasized."""
    tiles = []
    for n, night in enumerate(sg["nights"], start=1):
        start = parse(night["start"])
        end = start + SIMBANG_LENGTH
        until = stays_until(start, end)
        if until <= now:
            continue
        hl = night.get("highlight")
        note = '<span class="sg-note">%s</span>' % e(night["note"]) if night.get("note") else ""
        tiles.append("\n".join(p for p in [
            '<li class="sg-night%s" data-expires="%s" data-sessions="%s/%s/%s">'
            % (" is-highlight" if hl else "", e(until.isoformat()), e(night["start"]), e(end.isoformat()), e(until.isoformat())),
            '  <p class="sg-when"><span class="sg-dow">%s</span> <time class="sg-date" datetime="%s">%s %d</time> <span class="sg-time">%s</span></p>'
            % (DAYS_ABBR[start.weekday()], e(start.isoformat()), MONTHS_ABBR[start.month - 1], start.day, fmt_time(start)),
            '  <div class="sg-place">',
            '    <p class="sg-tag">%s%s</p>' % (STAR, e(hl)) if hl else "",
            '    <h3 class="sg-church">%s</h3>' % e(night["church"]),
            '    <p class="sg-city">%s%s</p>' % (e(night["city"]), note),
            '    <a class="sg-map" href="%s" target="_blank" rel="noopener">Directions<span class="visually-hidden"> to %s, %s (opens in a new tab)</span></a>'
            % (e(night_map(night)), e(night["church"]), e(night["city"])),
            "  </div>",
            '  <p class="sg-count">Night %d</p>' % n,
            "</li>",
        ] if p))
    if not tiles:
        return ""
    foot = []
    if sg.get("note"):
        foot.append('<p class="sg-note-line">%s</p>' % e(sg["note"]))
    if sg.get("greeting"):
        foot.append('<p class="sg-greeting" lang="fil">%s</p>' % e(sg["greeting"]))
    return "\n".join(p for p in [
        '<section class="sg on-dark" id="simbang-gabi" aria-labelledby="simbang-gabi-title" data-event-section>',
        "  " + SKY,
        "  " + lantern_string(sg),
        '  <div class="container">',
        '    <div class="sg-head">',
        '      <div data-fx="rise"><p class="overline">%s</p><h2 class="h-xl" id="simbang-gabi-title">%s</h2></div>' % (e(sg["overline"]), e(sg["title"])),
        '      <p class="copy" data-fx="rise" style="--d:120ms">%s</p>' % e(sg["intro"]) if sg.get("intro") else "",
        "    </div>",
        '    <div class="sg-parol" data-parallax=".1" aria-hidden="true">%s</div>' % artwork.art("parol"),
        '    <ol class="sg-grid" data-section-list data-fx-stagger>',
        "\n".join(tiles),
        "    </ol>",
        '    <div class="sg-foot">%s</div>' % "".join(foot) if foot else "",
        "  </div>",
        "</section>",
    ] if p)


# ----- /events/: a season's timeline

def advent_group(d):
    """(key, label, dates) of the part of the season a date falls in."""
    year = advent_year(d)
    if d > date(year + 1, 1, 13):   # past the Baptism of the Lord (January 13 at the latest)
        return "after", "In the New Year", "After the Christmas season"
    if d >= date(year, 12, 24):
        return "christmas", "The Christmas Season", "From Christmas Eve"
    sundays = advent_sundays(year)
    week = max(0, min(3, (d - sundays[0]).days // 7))
    a = sundays[week]
    b = min(a + timedelta(days=6), date(year, 12, 23))
    span = ("%s %d–%d" % (MONTHS[a.month - 1], a.day, b.day) if a.month == b.month
            else "%s %d – %s %d" % (MONTHS[a.month - 1], a.day, MONTHS[b.month - 1], b.day))
    return "advent-%d" % (week + 1), "%s Week of Advent" % ["First", "Second", "Third", "Fourth"][week], span


def month_group(d):
    return "%d-%02d" % (d.year, d.month), MONTHS[d.month - 1], str(d.year)


def season_items(season, items, events_doc, now):
    """A season's own events, our Simbang Gabi nights, and the bulletin announcements that name
    this season, soonest first."""
    sg = events_doc.get("simbangGabi") or {}
    extra = simbang_entries(sg, now) if sg.get("season") == season["id"] else []
    extra += [a for a in announcements(events_doc, now) if a.get("season") == season["id"]]
    return sorted(items + extra, key=lambda ev: timeline_start(ev, now))


def render_day_ribbon(items, now):
    days = {}
    for ev in items:
        for s in ev["sessions"]:
            end = session_until(s)
            if end <= now or session_end(s) - parse(s["start"]) > timedelta(days=1):
                continue   # past, or a drive that runs for days: it has no one day to jump to
            d = parse(s["start"])
            slot = days.setdefault(d.date(), {"first": d, "end": end, "events": []})
            slot["end"] = max(slot["end"], end)
            if ev not in slot["events"]:
                slot["events"].append(ev)
    chips = []
    for day in sorted(days):
        slot = days[day]
        d = slot["first"]
        names = "; ".join(ev["title"] for ev in slot["events"])
        chips.append(
            '<li data-expires="%s" data-day="%s"><a href="#%s" aria-label="%s, %s %d: %s">'
            '<span>%s</span><strong>%d</strong><span>%s</span><i data-n="%d"></i></a></li>'
            % (e(slot["end"].isoformat()), day.isoformat(), e(slot["events"][0]["id"]), DAYS[d.weekday()], MONTHS[d.month - 1], d.day, e(names),
               DAYS_ABBR[d.weekday()], d.day, MONTHS_ABBR[d.month - 1], min(len(slot["events"]), 3)))
    return "\n".join([
        '  <nav class="dayribbon" data-dayribbon aria-label="Jump to a date">',
        '    <div class="container dayribbon-inner"><span class="dayribbon-label" aria-hidden="true">Jump to</span><ol>%s</ol></div>' % "".join(chips),
        "  </nav>",
    ])


def render_season(season, items, year, now, events_doc):
    """A season as a day-by-day timeline: date on the spine, details on one side, picture on the other."""
    items = season_items(season, items, events_doc, now)
    grouper = advent_group if season.get("grouping") == "advent" else month_group
    rows, last_group = [], None
    for ev in items:
        start = timeline_start(ev, now)
        key, label, span = grouper(start.date())
        if key != last_group:
            last_group = key
            rows.append('<li class="tl-group" data-tl-group><p><strong>%s</strong><span>%s</span></p></li>' % (e(label), e(span)))
        date_label, time_label, iso, _ = when(ev, year)
        dates = ""
        if ev.get("listDates"):
            chips = []
            for s in ev["sessions"]:
                if session_until(s) <= now:
                    continue
                d = parse(s["start"])
                chips.append('<li data-expires="%s"><time datetime="%s">%s, %s %d</time></li>'
                             % (e(session_until(s).isoformat()), e(d.isoformat()), DAYS_ABBR[d.weekday()], MONTHS_ABBR[d.month - 1], d.day))
            dates = '      <ul class="session-dates" aria-label="Dates">%s</ul>' % "".join(chips)
            when_html = e(date_label)
        else:
            when_html = time_html(date_label, iso)
        action = event_actions(ev)
        rows.append("\n".join(p for p in [
            '<li class="tl-item" id="%s" data-tone="%s" data-day="%s"%s%s>'
            % (e(ev["id"]), tone_of(ev, now), start.date().isoformat(), expires_attr(ev), sessions_attr(ev, now)),
            '  <div class="tl-node">%s</div>' % date_tile(ev),
            '  <article class="tl-card">',
            '    <p class="tl-kicker"><span class="chip-rel" data-rel hidden></span><span class="eyebrow">%s</span></p>' % e(ev["category"]),
            '    <h3>%s</h3>' % e(ev["title"]),
            '    <p class="season-when">%s &middot; %s</p>' % (when_html, e(time_label)),
            '    <p class="season-where">%s</p>' % e(ev["location"]),
            dates,
            '    <p class="season-desc">%s</p>' % e(ev["description"]) if ev.get("description") else "",
            "    " + action if action else "",
            "  </article>",
            '  <div class="tl-media">%s</div>' % media(ev, "tl-pic"),
            "</li>",
        ] if p))
    sid = e(season["id"])
    return "\n".join(p for p in [
        '<section class="tl-sec" id="%s" aria-labelledby="%s-title" data-event-section>' % (sid, sid),
        '  <div class="container tl-head" data-fx="rise">',
        '    <p class="overline">%s</p>' % e(season["overline"]),
        '    <h2 class="h-xl" id="%s-title">The season, <em>day by day.</em></h2>' % sid,
        '    <p class="copy">%s</p>' % e(season["intro"]) if season.get("intro") else "",
        "  </div>",
        render_day_ribbon(items, now),
        '  <div class="container">',
        '    <ol class="tl" data-section-list data-timeline>',
        '      <li class="tl-fill" data-tl-group aria-hidden="true"><span data-tl-fill></span></li>',
        "\n".join(rows),
        "    </ol>",
        "  </div>",
        "</section>",
    ] if p)


def events_page_parts(events, events_doc, now):
    seasons = [(s, [ev for ev in events if ev.get("season") == s["id"] and not ev.get("recurrence")])
               for s in events_doc.get("seasons", [])]
    seasons = [(s, items) for s, items in seasons if items]
    season_ids = {s["id"] for s, _ in seasons}
    dated = [ev for ev in events if not ev.get("recurrence") and ev.get("season") not in season_ids]
    # A bulletin announcement sits in its season's timeline; with no timeline, it goes under Looking ahead.
    dated += [a for a in announcements(events_doc, now) if a.get("season") not in season_ids]
    dated.sort(key=lambda ev: timeline_start(ev, now))
    recurring = [ev for ev in events if ev.get("recurrence")]
    return seasons, dated, recurring


def events_jump(events, events_doc, now):
    seasons, dated, recurring = events_page_parts(events, events_doc, now)
    links = [("#announcements", "Announcements")] if announcements(events_doc, now) else []
    links += [("#%s" % s["id"], s["overline"]) for s, _ in seasons]
    if events_doc.get("simbangGabi") and render_simbang_gabi(events_doc["simbangGabi"], now):
        links.append(("#simbang-gabi", "Simbang Gabi"))
    if dated:
        links.append(("#looking-ahead", "Looking ahead"))
    if recurring:
        links.append(("#regular-gatherings", "Regular gatherings"))
    if not links:
        return ""
    return ('          <nav class="jump-links" aria-label="On this page" data-jump>\n%s\n          </nav>'
            % "\n".join('            <a href="%s">%s</a>' % (e(h), e(t)) for h, t in links))


def render_events_hero(events, events_doc, now, parish):
    """While Advent and Christmas events remain, the page opens on the season: wreath, countdown, night sky.
    The rest of the year it opens on the plain Events hero."""
    seasons, _, _ = events_page_parts(events, events_doc, now)
    jump = events_jump(events, events_doc, now)
    advent = next((s for s, _ in seasons if s.get("grouping") == "advent"), None)
    directions = ('<a class="btn btn-ghost" href="%s" target="_blank" rel="noopener">Get directions%s</a>'
                  % (e(parish["directionsUrl"]), NEW_TAB))
    if not advent:
        return "\n".join(p for p in [
            '    <section class="page-hero" aria-labelledby="page-title">',
            '      <div class="container page-hero-grid">',
            '        <div class="page-hero-copy">',
            '          <p class="overline">Events</p>',
            '          <h1 id="page-title">Come for an event. <em>Leave knowing someone.</em></h1>',
            '          <p class="lede">Upcoming Masses, holy days, and parish gatherings at St. Matthias, plus the regular gatherings that happen every week and every month.</p>',
            '          <div class="btn-row">%s</div>' % directions,
            jump,
            "        </div>",
            '        <img class="page-hero-media media-ph ph-moss" data-image-slot="events-hero" src="/%s/events-hero-960.webp" width="960" height="1200" alt="%s" decoding="async" fetchpriority="high">' % (PHOTO_DIR, alt("events-hero")),
            "      </div>",
            "    </section>",
        ] if p)
    local = now.astimezone(timezone(timedelta(hours=-8)))
    year = advent_year(local.date())
    sundays = advent_sundays(year)
    eve = datetime(year, 12, 24, 16, 0, tzinfo=timezone(timedelta(hours=-8)))
    if now >= eve:
        lit, caption = 5, "The Christmas Season"
    else:
        # Each Sunday's candle is lit at the Saturday 5 p.m. vigil Mass (js/season.js does the same).
        vigil = (local + timedelta(hours=7)).date()
        lit = sum(1 for s in sundays if s <= vigil)
        caption = "%s Week of Advent" % ["Before the First", "First", "Second", "Third", "Fourth"][lit] if lit else "Advent is coming"
    # A photo for the season's header, if one has been made: web/events-<season id>-hero-1200.webp.
    # Later weeks can have their own photo, so the candles in the picture match the wreath:
    # events-<id>-hero-week3, -week4 and -christmas. Each stage uses the latest photo made so far,
    # and js/season.js swaps it on the day, so the page needs no rebuild when a Sunday comes.
    base = "events-%s-hero" % advent["id"]
    stages = {}
    for stage, suffix in [(0, ""), (3, "-week3"), (4, "-week4"), (5, "-christmas")]:
        name = base + suffix
        f = "%s/%s-1200.webp" % (PHOTO_DIR, name)
        if (ROOT / f).exists():
            stages[stage] = {"src": "/" + f, "alt": ALT.get(name, "")}
    hero_photo = ""
    if stages:
        pick = stages[max(s for s in stages if s <= lit or s == min(stages))]
        hero_photo = ('          <img class="adv-photo media-ph" data-image-slot="%s" src="%s" width="1200" height="900" '
                      'alt="%s" decoding="async" fetchpriority="high"%s>'
                      % (base, e(pick["src"]), e(pick["alt"]),
                         ' data-wreath-photos="%s"' % e(json.dumps(stages, separators=(",", ":"))) if len(stages) > 1 else ""))
    words = advent["title"].split(" ")
    half = max(1, len(words) // 2)
    title = "%s <em>%s</em>" % (e(" ".join(words[:half])), e(" ".join(words[half:])))
    return "\n".join(p for p in [
        '    <section class="adv-hero on-dark" aria-labelledby="page-title">',
        "      " + SKY,
        '      <div class="container adv-hero-grid">',
        '        <div class="adv-hero-copy">',
        '          <p class="overline" data-fx="rise">Events &middot; %s %d</p>' % (e(advent["overline"]), year),
        '          <h1 id="page-title" data-fx="rise" style="--d:90ms">%s</h1>' % title,
        '          <p class="lede" data-fx="rise" style="--d:180ms">%s</p>' % e(advent.get("intro", "")),
        '          <p class="adv-count" data-fx="rise" style="--d:270ms" data-countdown="%d-12-25T00:00:00-08:00">'
        '<span class="adv-count-static">Christmas Day is %s, December 25.</span></p>' % (year, DAYS[date(year, 12, 25).weekday()]),
        '          <div class="btn-row" data-fx="rise" style="--d:340ms"><a class="btn btn-primary" href="#%s">See the schedule</a>%s</div>' % (e(advent["id"]), directions),
        jump,
        "        </div>",
        '        <div class="adv-visual%s" data-fx="zoom" style="--d:200ms">' % (" has-photo" if hero_photo else ""),
        hero_photo,
        '          <figure class="wreath" data-wreath data-sundays="%s" data-christmas="%s">'
        % (",".join(s.isoformat() for s in sundays), eve.isoformat()),
        "            " + artwork.wreath(lit),
        '            <figcaption><strong data-wreath-caption>%s</strong><span data-wreath-sub>%s</span></figcaption>'
        % (e(caption), "The light grows each Sunday until Christmas." if lit < 5 else "Every candle is lit."),
        "          </figure>",
        "        </div>",
        "      </div>",
        "    </section>",
    ] if p)


def render_events_page(events, events_doc, year, parish, now):
    seasons, dated, recurring = events_page_parts(events, events_doc, now)

    def item(ev):
        date_label, time_label, iso, _ = when(ev, year)
        action = event_actions(ev)
        return "\n".join([
            '<article class="event-item" id="%s"%s>' % (e(ev["id"]), expires_attr(ev)),
            "  " + photo("event-item-media media-ph", "event-%s" % ev["id"], "event-%s" % ev["id"], "event"),
            '  <div class="event-item-body">',
            '    <p class="eyebrow">%s</p>' % e(ev["category"]),
            "    <h3>%s</h3>" % e(ev["title"]),
            '    <dl class="event-facts">',
            "      <div><dt>When</dt><dd>%s &middot; %s</dd></div>" % (time_html(date_label, iso), e(time_label)),
            "      <div><dt>Where</dt><dd>%s</dd></div>" % e(ev["location"]),
            "    </dl>",
            "    <p>%s</p>" % e(ev["description"]),
            "    " + action if action else "",
            "  </div>",
            "</article>",
        ])

    parts = [render_events_announcements(events_doc, year, now)]
    parts += [render_season(s, items, year, now, events_doc) for s, items in seasons]
    if events_doc.get("simbangGabi"):
        parts.append(render_simbang_gabi(events_doc["simbangGabi"], now))
    others = any(parts)
    # "Looking ahead" holds every other dated event. With none, it stays hidden while the
    # sections above have dates, and shows the empty message once they have all passed.
    parts += ['<section class="section" id="looking-ahead" aria-labelledby="coming-up-title" data-event-section data-events-fallback%s>'
              % (" hidden" if (not dated and others) else ""),
              '<div class="container">',
              '<div class="section-head" data-fx="rise"><p class="overline">Looking ahead</p><h2 class="h-xl" id="coming-up-title">Mark your calendar.</h2></div>',
              '<div class="event-list" data-section-list data-fx-stagger>']
    parts += [item(ev) for ev in dated]
    parts.append("</div>")
    parts.append('<p class="event-empty" data-events-empty%s>New events are being scheduled. Call the parish office at '
                 '<a href="%s">%s</a> or check back soon.</p>'
                 % (" hidden" if (dated or others) else "", e(parish["phoneHref"]), e(parish["phone"])))
    parts += ["</div>", "</section>"]
    if recurring:
        parts += ['<section class="section section-alt" id="regular-gatherings" aria-labelledby="regular-title">', '<div class="container">',
                  '<div class="section-head" data-fx="rise"><p class="overline">Every week and every month</p><h2 class="h-xl" id="regular-title">Regular gatherings.</h2></div>',
                  '<div class="event-list" data-fx-stagger>']
        parts += [item(ev) for ev in recurring]
        parts += ["</div>", "</div>", "</section>"]
    return "\n".join(p for p in parts if p != "")


# ---------------------------------------------------------------- giving

def active_giving(giving):
    opts = [o for o in giving["options"] if o.get("active")]
    for o in opts:
        if not o["url"].startswith("https://"):
            raise SystemExit("giving.json: '%s' must use an HTTPS donation URL." % o["id"])
    opts.sort(key=lambda o: (not o.get("primary"), giving["options"].index(o)))
    if not opts or not opts[0].get("primary"):
        raise SystemExit("giving.json: the Regular Collection must be active and primary.")
    return opts


def fan(count):
    """Fan layout for the stacked giving posters (matches the original five-card fan)."""
    odd_rise = [0, 0.8, 2.4, 3.6]      # rem; five cards reproduce the original 0 / .8 / 2.4 fan
    even_rise = [0.4, 1.6, 3.0]
    spacing = 21.5 if count >= 4 else 24
    out = []
    for i in range(count):
        offset = i - (count - 1) / 2
        step = int(abs(offset))
        y = (even_rise if count % 2 == 0 else odd_rise)[min(step, 2)]
        out.append({
            "x": "%.2f%%" % (50 + offset * spacing),
            "y": "%grem" % y,
            "z": count - step,
            "tilt": "%gdeg" % (offset * 4),
        })
    return out


def render_home_giving(giving):
    opts = active_giving(giving)
    fallback_layout = fan(min(len(opts), 5))
    posters = []
    for i, opt in enumerate(opts):
        fallback = fallback_layout[min(i, len(fallback_layout) - 1)]
        hidden = " hidden" if i >= 5 else ""
        posters.append("\n".join([
            '<article class="event-poster" data-carousel-card%s style="--fan-x:%s;--fan-y:%s;--fan-z:%d;--fan-tilt:%s">'
            % (hidden, fallback["x"], fallback["y"], fallback["z"], fallback["tilt"]),
            "  " + photo("card-media media-ph %s" % ("ph-clay" if i % 2 == 0 else "ph-slate"),
                         opt["imageSlot"], opt["imageSlot"], "giving"),
            '  <div class="poster-body">',
            '    <span class="poster-label">%s</span>' % e(opt["label"]),
            "    <h3>%s</h3>" % e(opt["name"]),
            "    <p>%s</p>" % e(opt["summary"]),
            "    %s" % give_link(opt, "poster-action"),
            "  </div>",
            "</article>",
        ]))
    dots = "".join(
        '<button type="button" data-support-dot data-index="%d" aria-label="Show %s"%s></button>'
        % (i, e(opt["name"]), ' aria-current="true"' if i == 0 else "")
        for i, opt in enumerate(opts)
    )
    return "\n".join([
        '<div class="event-stack" data-support-carousel data-count="%d" tabindex="0" aria-label="Giving options carousel">' % len(opts),
        "\n".join(posters),
        '  <div class="support-carousel-controls">',
        '    <button class="support-carousel-arrow support-carousel-prev" type="button" data-support-prev aria-label="Show previous giving option"><span aria-hidden="true">&#8592;</span></button>',
        '    <div class="support-carousel-pagination" aria-label="Choose a giving option">%s</div>' % dots,
        '    <button class="support-carousel-arrow support-carousel-next" type="button" data-support-next aria-label="Show next giving option"><span aria-hidden="true">&#8594;</span></button>',
        "  </div>",
        '  <p class="visually-hidden" data-support-status aria-live="polite">%s, 1 of %d</p>' % (e(opts[0]["name"]), len(opts)),
        "</div>",
    ])


VANCO_TAB = ' target="_blank" rel="noopener"'
VANCO_TAB_NOTE = '<span class="visually-hidden"> (opens Vanco in a new tab)</span>'


def give_link(opt, cls, new_tab=False):
    """A giving button. On the homepage it opens the Vanco page in the same tab. On the
    Support Us page (new_tab=True) it opens Vanco in a new tab, so the page stays open
    behind it, and its card's CSS stretches the link over the whole card."""
    if new_tab:
        return '<a class="%s" href="%s"%s>%s%s</a>' % (cls, e(opt["url"]), VANCO_TAB, e(opt["actionLabel"]), VANCO_TAB_NOTE)
    return '<a class="%s" href="%s">%s</a>' % (cls, e(opt["url"]), e(opt["actionLabel"]))


GROUP_PH = ["ph-1", "ph-2", "ph-3", "ph-5", "ph-moss", "ph-clay"]


def support_groups(giving):
    """Non-featured active options, bucketed by data/giving.json -> groups, in data order."""
    rest = [opt for opt in active_giving(giving) if not opt.get("featured")]
    groups = []
    for g in giving.get("groups", []):
        items = [opt for opt in rest if opt.get("group") == g["id"]]
        if items:
            groups.append(dict(g, items=items))
    known = {g["id"] for g in giving.get("groups", [])}
    loose = [opt for opt in rest if opt.get("group") not in known]
    if loose:
        groups.append({"id": "more", "title": "More collections", "intro": "", "items": loose})
    return groups


def render_support_jump(giving):
    links = [("#start", "Where to start")]
    links += [("#give-%s" % g["id"], g["title"]) for g in support_groups(giving)]
    links.append(("#questions", "Questions"))
    return "\n".join('          <a href="%s">%s</a>' % (e(h), e(t)) for h, t in links)


def render_support_options(giving, parish):
    opts = active_giving(giving)
    featured = [opt for opt in opts if opt.get("featured")] or opts[:1]
    provider = e(giving["provider"]["name"])
    out = [
        '<section class="page-section give-start" id="start" aria-labelledby="start-title">',
        '  <div class="container">',
        '    <div class="section-head">',
        '      <p class="overline">Where to start</p>',
        '      <h2 class="h-xl" id="start-title">The gifts that keep our doors open.</h2>',
        '      <p class="copy">Not sure where to give? Start here. Every gift is processed securely by %s, the parish&rsquo;s online giving provider.</p>' % provider,
        "    </div>",
        '    <div class="give-feature-grid">',
    ]
    for i, opt in enumerate(featured):
        details = "\n".join("          <p>%s</p>" % e(d) for d in opt["details"])
        out += [
            '      <article class="give-feature%s" id="%s" aria-labelledby="%s-title">'
            % (" is-primary" if opt.get("primary") else "", e(opt["id"]), e(opt["id"])),
            "        " + photo("give-feature-media media-ph %s" % ("ph-clay" if i % 2 == 0 else "ph-slate"),
                                 opt["imageSlot"], opt["imageSlot"], "giving"),
            '        <div class="give-feature-body">',
            '          <p class="eyebrow">%s</p>' % e(opt["label"]),
            '          <h3 id="%s-title">%s</h3>' % (e(opt["id"]), e(opt["name"])),
            details,
            '          <div class="btn-row">%s</div>' % give_link(opt, "btn btn-primary give-card-link", new_tab=True),
            "        </div>",
            "      </article>",
        ]
    out += ["    </div>", "  </div>", "</section>"]

    groups = support_groups(giving)
    count = sum(len(g["items"]) for g in groups)
    if groups:
        out += [
            '<section class="page-section section-alt give-ways" id="ways" aria-labelledby="ways-title">',
            '  <div class="container">',
            '    <div class="section-head">',
            '      <p class="overline">More ways to give</p>',
            '      <h2 class="h-xl" id="ways-title">Give where it means the most to you.</h2>',
            '      <p class="copy">%s more collections and offerings, from Mass intentions to missionaries abroad. Each button opens that gift&rsquo;s secure %s page.</p>'
            % (NUMBER_WORDS.get(count, str(count)).capitalize(), provider),
            "    </div>",
        ]
        n = 0
        for g in groups:
            out += [
                '    <div class="give-group" id="give-%s" aria-labelledby="give-%s-title">' % (e(g["id"]), e(g["id"])),
                '      <div class="give-group-head">',
                '        <h3 id="give-%s-title">%s</h3>' % (e(g["id"]), e(g["title"])),
            ]
            if g.get("intro"):
                out.append("        <p>%s</p>" % e(g["intro"]))
            out += ["      </div>", '      <ul class="give-cards" role="list">']
            for opt in g["items"]:
                out += [
                    '        <li class="give-card" id="%s">' % e(opt["id"]),
                    "          " + photo("give-card-media media-ph %s" % GROUP_PH[n % len(GROUP_PH)],
                                         opt["imageSlot"], opt["imageSlot"], "giving"),
                    '          <div class="give-card-body">',
                    '            <p class="eyebrow">%s</p>' % e(opt["label"]),
                    "            <h4>%s</h4>" % e(opt["name"]),
                    "            <p>%s</p>" % e(opt["summary"]),
                    "            %s" % give_link(opt, "btn btn-secondary btn-sm give-card-link", new_tab=True),
                    "          </div>",
                    "        </li>",
                ]
                n += 1
            out += ["      </ul>", "    </div>"]
        home = giving["provider"].get("homeUrl")
        if home:
            # A new tab, like the cards above.
            out += [
                '    <div class="give-all">',
                "      <p>Looking for something else, like a gift of stock or crypto, or a preschool payment? Every St. Matthias giving option is on one %s page.</p>" % provider,
                '      <a class="btn btn-secondary" href="%s"%s>See all giving options%s</a>' % (e(home), VANCO_TAB, VANCO_TAB_NOTE),
                "    </div>",
            ]
        out += ["  </div>", "</section>"]
    return "\n".join(out)


NUMBER_WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight",
                9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


def render_legal(site):
    legal = site.get("legal", {})
    rows = []
    if legal.get("legalName"):
        rows.append("<div><dt>Legal name</dt><dd>%s</dd></div>" % e(legal["legalName"]))
    if legal.get("nonprofitStatus"):
        rows.append("<div><dt>Nonprofit status</dt><dd>%s</dd></div>" % e(legal["nonprofitStatus"]))
    if legal.get("ein"):
        rows.append("<div><dt>EIN</dt><dd>%s</dd></div>" % e(legal["ein"]))
    if not rows:
        return "<!-- Legal identity rows appear here once legalName, nonprofitStatus, and ein are set in data/site.json. -->"
    return "\n".join(rows)


# ---------------------------------------------------------------- structured data (schema.org)

def jsonld(data):
    """One <script type="application/ld+json"> block for the page head."""
    text = json.dumps(data, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return '<script type="application/ld+json">\n%s\n</script>' % text


def site_url(site, path="/"):
    return site["seo"]["siteUrl"] + path


def postal_address(p):
    return {"@type": "PostalAddress", "streetAddress": p["street"], "addressLocality": p["city"],
            "addressRegion": p["region"], "postalCode": p["postalCode"], "addressCountry": "US"}


def church_schema(site):
    """The parish itself: who we are, where, how to reach us, and when Mass is."""
    p, seo = site["parish"], site["seo"]
    digits = re.sub(r"\D", "", p["phoneHref"])
    masses = " and ".join("%s %s" % (m["day"], m["time"]) for m in p["massTimes"])
    node = {
        "@type": "CatholicChurch",
        "@id": site_url(site, "/#church"),
        "name": p["name"],
        "alternateName": p["shortName"],
        "description": "%s Weekend Mass: %s" % (seo["description"], masses if masses.endswith(".") else masses + "."),
        "url": site_url(site),
        "telephone": "+%s-%s-%s-%s" % (digits[:-10], digits[-10:-7], digits[-7:-4], digits[-4:]),
        "email": p["email"],
        "address": postal_address(p),
        "geo": {"@type": "GeoCoordinates", "latitude": seo["latitude"], "longitude": seo["longitude"]},
        "hasMap": p["directionsUrl"],
        "image": site_url(site, seo["image"]),
        "logo": site_url(site, seo["logo"]),
        "areaServed": seo["areaServed"],
        "parentOrganization": {"@type": "Organization", "name": p["archdiocese"]},
    }
    if p.get("youtubeChannelId"):
        node["sameAs"] = ["https://www.youtube.com/channel/%s" % p["youtubeChannelId"]]
    return node


def breadcrumb_schema(site, label, path):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": site_url(site)},
            {"@type": "ListItem", "position": 2, "name": label, "item": site_url(site, path)},
        ],
    }


def event_place(ev, site):
    """Where an event is. Anything at the church or Fr. Lacey Hall gets the parish address;
    another place is written 'Name, town' (or 'Name, street, town') in events.json."""
    p, loc = site["parish"], ev["location"]
    if "Matthias" in loc or "Lacey" in loc:
        return {"@type": "Place", "name": loc, "address": postal_address(p)}
    name, _, rest = loc.partition(",")
    place = {"@type": "Place", "name": name.strip()}
    if rest.strip():
        place["address"] = "%s, %s" % (rest.strip(), p["region"])
    return place


def events_schema(events, events_doc, site, now):
    """One Event per date still to come, for every dated event and our Simbang Gabi nights."""
    church = {"@type": "CatholicChurch", "@id": site_url(site, "/#church"), "name": site["parish"]["name"],
              "url": site_url(site)}
    dated = [ev for ev in events if not ev.get("recurrence")] + simbang_entries(events_doc.get("simbangGabi"), now)
    out = []
    for ev in dated:
        for s in ev["sessions"]:
            if session_until(s) <= now:
                continue
            node = {
                "@type": "Event",
                "name": ev["title"],
                "description": ev["description"],
                "startDate": s["start"],
                "endDate": session_end(s).isoformat(),
                "eventStatus": "https://schema.org/EventScheduled",
                "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
                "location": event_place(ev, site),
                "organizer": church,
                "url": site_url(site, entry_href(ev)),
            }
            if (ROOT / PHOTO_DIR / ("event-%s-960.webp" % ev["id"])).exists():
                node["image"] = site_url(site, "/%s/event-%s-960.webp" % (PHOTO_DIR, ev["id"]))
            out.append(node)
    out.sort(key=lambda n: n["startDate"])
    return out


PAGE_PATHS = {rel: "/" + rel[:-len("index.html")] for rel in PAGES if rel.endswith("index.html")}


def page_label(site, rel):
    for item in site["nav"]:
        if item["href"] == PAGE_PATHS[rel]:
            return item["label"]
    for item in site["footer"]["takeAction"]:
        if item["href"] == PAGE_PATHS[rel]:
            return item["label"]
    raise SystemExit("%s: no navigation or footer label for its breadcrumb" % rel)


def render_schema(site, rel, events, events_doc, now):
    if rel == "index.html":
        graph = [church_schema(site),
                 {"@type": "WebSite", "@id": site_url(site, "/#website"), "url": site_url(site),
                  "name": site["parish"]["name"], "alternateName": site["parish"]["shortName"],
                  "publisher": {"@id": site_url(site, "/#church")}}]
    else:
        graph = [breadcrumb_schema(site, page_label(site, rel), PAGE_PATHS[rel])]
        if rel == "events/index.html":
            graph += events_schema(events, events_doc, site, now)
    return jsonld({"@context": "https://schema.org", "@graph": graph})


# ---------------------------------------------------------------- main

def replace_region(text, name, content, path):
    pattern = re.compile(r"(<!-- build:%s -->)(.*?)(<!-- /build:%s -->)" % (re.escape(name), re.escape(name)), re.S)
    if not pattern.search(text):
        raise SystemExit("%s: missing <!-- build:%s --> region" % (path, name))
    return pattern.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), text, count=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--today", help="YYYY-MM-DD (defaults to now)")
    args = ap.parse_args()

    now = datetime.now(timezone.utc)
    if args.today:
        now = datetime.fromisoformat(args.today + "T00:00:00-08:00")
    year = now.astimezone(timezone(timedelta(hours=-8))).year

    site, events_doc, giving = load("site.json"), load("events.json"), load("giving.json")
    ALT.update(load("image-alt.json")["alt"])
    events = upcoming(events_doc["events"], now)

    dated, recurring = home_entries(events, events_doc, now)
    shared = {
        "footer": render_footer(site, year),
    }
    regions_by_page = {
        "index.html": {
            "home-hero": render_stage(dated, year, now, site, render_massbar(site, events, events_doc, now)),
            "home-rail": render_rail(dated, recurring, year, now),
            "home-announcements": render_home_announcements(events_doc, events, year, now),
            "home-simbang": render_home_simbang(events_doc.get("simbangGabi"), now),
            "home-giving": render_home_giving(giving),
        },
        "events/index.html": {
            "events-hero": render_events_hero(events, events_doc, now, site["parish"]),
            "events-list": render_events_page(events, events_doc, year, site["parish"], now),
        },
        "support-us/index.html": {
            "support-jump": render_support_jump(giving),
            "support-options": render_support_options(giving, site["parish"]),
        },
        "about-us/index.html": {"legal": render_legal(site)},
    }

    stale = []
    for rel, current in PAGES.items():
        path = ROOT / rel
        if not path.exists():
            raise SystemExit("missing page: %s" % rel)
        original = path.read_text(encoding="utf-8")
        text = replace_region(original, "header", render_header(site, giving, current), rel)
        if rel in PAGE_PATHS:
            text = replace_region(text, "schema", render_schema(site, rel, events, events_doc, now), rel)
        for name, content in shared.items():
            text = replace_region(text, name, content, rel)
        for name, content in regions_by_page.get(rel, {}).items():
            text = replace_region(text, name, content, rel)
        if text != original:
            stale.append(rel)
            if not args.check:
                path.write_text(text, encoding="utf-8")

    if args.check:
        if stale:
            print("Out of date: " + ", ".join(stale))
            return 1
        print("All pages are up to date.")
        return 0
    print("Updated: " + (", ".join(stale) if stale else "nothing (already current)"))
    if MISSING_PHOTOS:
        print("No photo yet (showing the weekend Mass photo): " + ", ".join(MISSING_PHOTOS)
              + ". Add %s/event-<id>-960.webp for each." % PHOTO_DIR)
    print("Published events: %d (hero carousel %d). Active giving options: %d."
          % (len(events), min(len(dated), STAGE_LIMIT), len(active_giving(giving))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

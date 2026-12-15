// Keeps the event listings honest between builds. A past event stays up until midnight at the
// end of its day (Pacific), then comes off the page; what is left is put in order of its next
// date, and the homepage hero shows the closest five. It runs once before season.js and
// motion.js, then again at each of those midnights (and when a session ends, to refresh the
// "Happening now" chips), so a page left open updates on its own and the next event moves up
// into the hero. Event content itself lives in data/events.json and is rendered by
// scripts/build.py, which writes the times: data-expires="<midnight>" and
// data-sessions="start/end/until start/end/until".
(function () {
  "use strict";

  var HERO_LIMIT = 5;           // events in the homepage hero carousel
  var MAX_WAIT = 60 * 1000;     // re-check at least this often (laptop sleep, clock changes)

  // Add ?preview-date=2026-12-13T09:50:00-08:00 to any page to see it as it will look then.
  var shift = 0;
  try {
    var match = /[?&]preview-date=([^&#]+)/.exec(window.location.search);
    var preview = match ? Date.parse(decodeURIComponent(match[1])) : NaN;
    if (!isNaN(preview)) shift = preview - Date.now();
  } catch (err) { shift = 0; }
  function now() { return Date.now() + shift; }

  function sessions(el) {
    var raw = el && el.getAttribute("data-sessions");
    if (!raw) return [];
    return raw.split(/\s+/).map(function (pair) {
      var bits = pair.split("/");
      var end = Date.parse(bits[1] || bits[0]);
      return { start: Date.parse(bits[0]), end: end, until: bits[2] ? Date.parse(bits[2]) : end };
    }).filter(function (s) { return !isNaN(s.start) && !isNaN(s.end) && !isNaN(s.until); });
  }

  // The first session still on the site: one that ended earlier today counts until midnight.
  function nextSession(el) {
    var t = now(), list = sessions(el);
    for (var i = 0; i < list.length; i++) if (list[i].until > t) return list[i];
    return null;
  }

  function all(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function remove(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }
  function byNext(a, b) {
    var x = nextSession(a), y = nextSession(b);
    return (x ? x.start : Infinity) - (y ? y.start : Infinity);
  }
  function setHidden(el, hide) {
    if (el.hidden === hide) return false;
    el.hidden = hide;
    return true;
  }
  // Put `items` in this order just before `before`, touching the page only if the order
  // changed (moving an element restarts its animations and drops focus inside it).
  function arrange(parent, items, before) {
    var current = all(":scope > *", parent).filter(function (el) { return items.indexOf(el) !== -1; });
    if (current.length === items.length && current.every(function (el, i) { return el === items[i]; })) return false;
    items.forEach(function (el) { parent.insertBefore(el, before || null); });
    return true;
  }

  // One pass over the page. Returns true if anything visible changed.
  function sweep(first) {
    var t = now(), changed = false;

    all("[data-expires]").forEach(function (el) {
      var until = Date.parse(el.getAttribute("data-expires"));
      if (!isNaN(until) && until <= t) { remove(el); changed = true; }
    });

    // Homepage hero: the five closest events, soonest first, or the Mass-times slide if none.
    // The rest stay in the page, hidden, ready to move up when one of the five ends.
    var staged = {};
    var slidesBox = document.querySelector("[data-stage-slides]");
    if (slidesBox) {
      var fallback = slidesBox.querySelector("[data-slide-fallback]");
      var slides = all("[data-slide]", slidesBox).sort(byNext);
      if (arrange(slidesBox, slides, fallback)) changed = true;
      slides.forEach(function (slide, i) {
        var show = i < HERO_LIMIT;
        if (setHidden(slide, !show)) changed = true;
        if (show) staged[slide.getAttribute("data-id")] = true;
        if (first) {
          slide.classList.toggle("is-active", i === 0);
          slide.setAttribute("aria-hidden", String(i !== 0));
        }
      });
      if (fallback) {
        if (setHidden(fallback, slides.length > 0)) changed = true;
        fallback.classList.toggle("is-active", !slides.length);
      }
    }

    // Homepage rail: everything the hero is not already showing, in date order.
    all("[data-sort-upcoming]").forEach(function (track) {
      var more = track.querySelector(".rail-more:not(.rail-clone)");
      var dated = [], standing = [], inHero = [];
      all(".rail-card:not(.rail-more):not(.rail-clone)", track).forEach(function (card) {
        if (staged[card.getAttribute("data-id")]) inHero.push(card);
        else (card.hasAttribute("data-sessions") ? dated : standing).push(card);
      });
      dated.sort(byNext);
      var shown = dated.concat(standing);
      if (arrange(track, shown.concat(inHero), more)) changed = true;
      inHero.forEach(function (card) { if (setHidden(card, true)) changed = true; });
      var month = null;
      shown.forEach(function (card) {
        if (setHidden(card, false)) changed = true;
        var label = card.getAttribute("data-month");
        card.classList.toggle("is-month-start", label !== month);
        month = label;
      });
      var rail = track.closest("[data-rail]");
      if (rail && setHidden(rail, !shown.length)) changed = true;
    });

    // Homepage announcements: the first three are shown; when one ends the next moves up, and
    // the "more on the Events page" line counts whatever is still waiting.
    all("[data-announce-limit]").forEach(function (list) {
      var limit = parseInt(list.getAttribute("data-announce-limit"), 10) || 3;
      var cards = all(":scope > li", list);
      cards.forEach(function (card, i) { if (setHidden(card, i >= limit)) changed = true; });
      var extra = Math.max(0, cards.length - limit);
      var section = list.closest("section");
      var more = section && section.querySelector("[data-announce-more]");
      if (more) {
        if (setHidden(more, !extra)) changed = true;
        var label = more.querySelector("[data-announce-count]");
        if (label) label.textContent = extra + (extra === 1 ? " more announcement" : " more announcements");
      }
    });

    // Events page timeline: drop a week's heading once nothing is left under it.
    all("[data-timeline]").forEach(function (timeline) {
      all(".tl-group", timeline).forEach(function (heading) {
        var next = heading.nextElementSibling;
        if (!next || !next.classList.contains("tl-item")) { remove(heading); changed = true; }
      });
    });
    all("[data-dayribbon]").forEach(function (ribbon) {
      if (!ribbon.querySelector("li")) { remove(ribbon); changed = true; }
    });

    // Drop any dated section (the season's timeline, Simbang Gabi, Looking ahead) whose dates
    // have all passed, along with its jump link. "Looking ahead" stays as the home of the empty
    // message once nothing dated is left anywhere.
    var sections = all("[data-event-section]");
    if (sections.length) {
      var count = function (section) {
        var list = section.querySelector("[data-section-list]");
        if (!list) return 0;
        return Array.prototype.filter.call(list.children, function (child) {
          return !child.hasAttribute("data-tl-group");
        }).length;
      };
      var anyLeft = sections.some(function (s) { return count(s) > 0; });
      sections.forEach(function (section) {
        if (count(section)) { section.hidden = false; return; }
        if (!anyLeft && section.hasAttribute("data-events-fallback")) {
          if (setHidden(section, false)) changed = true;
          var none = section.querySelector("[data-events-empty]");
          if (none && setHidden(none, false)) changed = true;
          return;
        }
        if (section.id) {
          all('a[href="#' + section.id + '"], a[href="/events/#' + section.id + '"]').forEach(function (link) {
            if (link.closest("[data-jump]")) remove(link);
          });
        }
        remove(section);
        changed = true;
      });
      all("[data-jump]").forEach(function (jump) { if (!jump.querySelector("a")) remove(jump); });
    }

    return changed;
  }

  // The next moment something on the page changes: a session ends ("Happening now" goes away)
  // or a midnight passes (an event, or one date of a multi-date event, comes off).
  function nextBoundary(t) {
    var soonest = Infinity;
    function consider(x) { if (x > t && x < soonest) soonest = x; }
    all("[data-expires]").forEach(function (el) { consider(Date.parse(el.getAttribute("data-expires"))); });
    all("[data-sessions]").forEach(function (el) {
      sessions(el).forEach(function (s) { consider(s.end); consider(s.until); });
    });
    return soonest;
  }

  var timer = 0;
  function schedule() {
    window.clearTimeout(timer);
    var t = now(), at = nextBoundary(t);
    if (at === Infinity) return;
    timer = window.setTimeout(run, Math.max(250, Math.min(at - t + 250, MAX_WAIT)));
  }

  // season.js listens for "sm:events" to rebuild the carousel tabs, re-measure the rail,
  // and refresh the "Tomorrow" and "Happening now" chips.
  function run() {
    var changed = sweep(false);
    var evt;
    try { evt = new CustomEvent("sm:events", { detail: { changed: changed } }); }
    catch (err) { evt = document.createEvent("CustomEvent"); evt.initCustomEvent("sm:events", false, false, { changed: changed }); }
    document.dispatchEvent(evt);
    schedule();
  }

  window.SM = { now: now, nextSession: nextSession };

  sweep(true);
  schedule();
  // Timers sleep in background tabs and closed laptops: check again when the page comes back.
  document.addEventListener("visibilitychange", function () { if (!document.hidden) run(); });
  window.addEventListener("pageshow", function (e) { if (e.persisted) run(); });
})();

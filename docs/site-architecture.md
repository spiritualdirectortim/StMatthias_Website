# St. Matthias Parish Website: Architecture and Maintenance

Updated: 2026-11-04
Status: live at https://www.stmatthiasparish.org/ (Vercel). https://stmatthiaswebsite.vercel.app/ serves the same files and is marked noindex in `vercel.json`.
Replaces the September 2026 homepage concept notes (see git history for `docs/homepage-redesign.md`).
Open questions and unconfirmed facts: `docs/needs-parish-confirmation.md`.

---

## 1. Site map

| Route | Purpose | Sections (anchor ids) |
|---|---|---|
| `/` | Homepage | Next Mass bar + hero carousel (the five closest events) · `#upcoming` (every other event, in date order) · `#announcements` (the first three announcements from the current bulletin) · `#simbang-gabi` (St. Charles and St. Matthias nights only) · `#mission` · `#join-us` · `#support` |
| `/about-us/` | Who we are | `#mission` Our Parish & Mission · `#staff-leadership` Staff & Leadership (clergy, staff, Pastoral and Finance Councils) · `#faq` New Here? FAQ · `#contact` Contact & Nonprofit Information |
| `/sacraments/` | All seven sacraments on one page | `#baptism` · `#reconciliation` · `#first-communion` · `#confirmation` · `#marriage` · `#anointing-of-the-sick` · `#holy-orders` |
| `/faith-formation/` | Learning at every age | `#children-families` (GIFT, Promise, safe environment) · `#youth` · `#adults` · `#becoming-catholic` |
| `/ministries/` | Ways to serve | `#worship` · `#service` · `#welcome` · `#care` · `#parish-support` |
| `/events/` | The bulletin's announcements, then Advent, Christmas, and Simbang Gabi; then everything else that is current | Advent hero (wreath, countdown to Christmas, jump links) · `#announcements` (every current announcement from the bulletin, full text, each linking down to its place in the timeline) · one timeline per season with events left (`#advent-christmas`: grouped by week of Advent, with a sticky day ribbon; one `<li id="event-id">` per event) · `#simbang-gabi` (the deanery's nine nights; St. Matthias and St. Charles emphasized) · `#looking-ahead` (one `<article id="event-id">` per other dated event) · `#regular-gatherings` |
| `/support-us/` | Giving | Hero with jump links · `#start` (featured gifts as large cards) · `#ways` (every other active option, grouped: `#give-parish`, `#give-worship`, `#give-neighbors`) · `#questions` (trust facts, FAQ, office contact) · closing "Give your time, too" band. Every option card has its own anchor (`#regular-collection`, `#flower-offering`, …) and is highlighted when targeted. |
| `/privacy/` | Privacy Policy | Linked from the footer |
| Preschool | External only | https://stmatthiaspreschool.org/ (no parish-hosted page) |

Every sacrament section answers the same five questions: what it is, who it is for, how preparation works, the next step, and the contact. Sections are always expanded (no accordion), so all content is in the HTML and works without JavaScript.

Not migrated: Shaping Our Future, parish history, bulletin archive, St. Charles information, old schedules and handouts, past events, and the separate ministry category pages.

## 2. Navigation

Desktop (1200 px and wider): logo (Home) · About Us ▾ · Sacraments ▾ · Faith Formation ▾ · Ministries ▾ · Events · Support Us ▾ (a plain link like the others) · **Preschool** (last; the only boxed item, an outline-only button).

- Each dropdown is a disclosure: the label is a normal link to the page, and the chevron is a `<button aria-expanded aria-controls>`. Clicking or tapping the chevron toggles the menu; mouse hover opens it on devices with a fine pointer; ArrowDown opens it and focuses the first link; ArrowUp and ArrowDown move through links; Escape closes it and returns focus to the chevron; moving focus away closes it. Without JavaScript, menus open on hover and focus via CSS.
- Below 1200 px a full-screen drawer replaces the bar. It has the same items in the same order, and each dropdown becomes an expandable sub-list (`aria-expanded`). Focus is trapped while it is open, and Escape, the close button, or the scrim closes it.
- The header and drawer are both generated from `data/site.json → nav`, so they cannot drift apart. The Support Us sub-items list every active entry in `data/giving.json` and link to that gift's card on `/support-us/`, so visitors stay on the parish site. Give buttons open Vanco in the same tab (Back returns to the site); no giving link opens a new tab. Links carry no decorative arrows.
- The breakpoint moved from 1024 px to 1200 px because the seven labels plus the logo do not fit at 1024 px.

## 3. Homepage (reordered 2026-12-06 at the parish's request)

1. **Next Mass bar**, directly under the logo. `js/season.js` works out the next Mass in Pacific time from `data/site.json → massTimes` plus every event marked `"mass": true` and the Simbang Gabi night marked `"home": true`, and counts down to it. During the livestreamed Sunday 9:45 a.m. Mass it reads "Live now" and the button becomes "Watch live". The button otherwise says "Watch the latest Mass". Both open a video player on the page (a `<dialog>`); nothing is requested from YouTube until the visitor clicks. Without JavaScript the bar shows the weekend times and the button opens YouTube.
2. **Hero carousel ("stage")** shows the five closest events, soonest first, whether or not they have a photo. Each slide has a "Tomorrow / In 5 days / Happening now" chip, category, title, date, time, place, one sentence, and an "Event details" button to `/events/#id`. The tabs under it are the timer: the active tab's bar fills in eight seconds, then the next slide comes up. Reading pauses it (pointer over the words, keyboard focus, the pause button, or the tab being off screen), and it never advances under reduced motion.
3. **Everything ahead, in order** (`#upcoming`, the "rail") lists every event the hero is not showing, in date order, then the weekly and monthly gatherings, then a link to the full calendar. On screens 1024 px and wider the section pins and vertical scrolling carries the cards sideways; on smaller screens, and under reduced motion, it is an ordinary swipeable row with previous and next buttons.
3b. **Parish announcements** (`#announcements`, added 2026-12-15 at Tim Valderrama's request) mirrors the notices in the current weekend bulletin, without Melanie's Music Corner or the weekend's second collection. It shows the first three entries of `data/events.json → announcements`, in the bulletin's order; if there are more, a button says how many and links to `/events/#announcements`. Announcements never go in the hero or the rail. On `/events/` all of them are shown together in their own `#announcements` section at the top of the page (added 2026-12-15 at Tim's request, with an "Announcements" jump link in the header), and every announcement is also in the season's timeline (a drive already under way sits at the top of the current week and reads "Happening now"; dates after the Christmas season come under "In the New Year"), or under "Looking ahead" when no season timeline is showing. The section disappears when no announcement is current.
4. **Simbang Gabi, close to home** (`#simbang-gabi`) shows only the St. Charles and St. Matthias nights and links to all nine on `/events/`. It disappears after the last of the two.
5. **Join us this Sunday** shows Saturday 5:00 p.m. and Sunday 9:45 a.m., the address with directions, Watch Mass Online, Register with the Parish, and a "New here?" link to `/about-us/#faq`. On screens 768 px and wider the five mission photos fly down from the mission section and land in a row above the heading (`.sunday-photos`). Its row of five photos lifts off as you scroll and flies into the side margins of the mission section below (reordered 2026-12-07).
6. **A life shared in Christ** shows the parish mission statement (word-by-word light-up kept; photos stay in the side margins), supporting copy, and links to About Us, Sacraments, and Faith Formation.
7. **Support St. Matthias** ("Help our parish worship, form, serve, and welcome.") is the giving carousel from `data/giving.json`, unchanged.
8. **Footer** has four groups: Contact, Mass, Explore, and Take Action. The Contact group shows the logo beside "St. Matthias" over "Catholic Church", with the bottom of the logo's steps on the line of "Catholic Church" (the same on every page). Below the groups: copyright and an empty legal-identity slot (filled from `data/site.json → legal`). No social links (Facebook, YouTube, and the youth ministry Instagram were removed 2026-12-07); `data/site.json → social` is empty, and adding entries there brings the row back.

Removed in this reorder: the Support St. Matthias card that sat in the old hero, and the five-card "Upcoming at St. Matthias" grid (the rail replaces it).

Files: `css/season.css` and `js/season.js` (loaded on `/` and `/events/` only) hold the Mass bar, stage, rail, Simbang Gabi, Advent hero, timeline, and video player. `js/events.js` removes past events at midnight after their date, sorts what is left, and picks the hero's five, on page load and again at each of those midnights while the page is open. `js/motion.js` keeps the mission word light-up, the photo flight, and the giving carousel. `scripts/art.py` draws the small ornaments only (the Advent wreath badge, the string of parol lanterns, the faint parol behind the Simbang Gabi schedule). It never stands in for a photo.

To see any page as it will look on another day, add `?preview-date=2026-12-13T09:50:00-08:00` to its address.

## 4. One source for each kind of content

| Content | Edit here | Rendered into |
|---|---|---|
| Parish facts, Mass times, navigation, footer, legal identity | `data/site.json` | Header and drawer (all pages), footer (all pages), About Us legal rows |
| Events | `data/events.json` | Homepage Next Mass bar, hero carousel, event rail, and Simbang Gabi; `/events/` |
| Giving options | `data/giving.json` | Homepage giving carousel, `/support-us/`, Support Us menu |

`scripts/build.py` (Python 3, standard library only) replaces the regions between `<!-- build:NAME -->` and `<!-- /build:NAME -->` in each page. Never hand-edit inside those markers.

```bash
python3 scripts/build.py           # regenerate pages
python3 scripts/build.py --check   # fail if any page is out of date
```

Build rules:
- Only events with `"status": "verified"` are published. The build stops if any other status is present, so placeholder events can never go live.
- A past event stays on the site until midnight (Pacific) at the end of the day it was on, then comes off; an event that runs past midnight comes off when it ends (parish decision, 2026-12-07). The build drops events whose midnight has passed, and `js/events.js` also removes them in the browser and promotes the next event, so a past event never shows the next day even if nobody has rebuilt.
  - It checks again at each of those midnights (and whenever a background tab comes back to the front), so a page left open updates on its own: the event leaves the hero, the rail, and `/events/`, and the next event moves up into the hero. Between the end of an event and midnight it keeps its place but loses its "Happening now" chip.
  - The build writes the times into the page: `data-expires` (the midnight) on each card, and `data-sessions="start/end/until"` for each remaining date. `stays_until()` in `scripts/build.py` is the one place the rule is defined.
  - The build gives the hero a slide for every upcoming event; only the first five are shown and the rest wait hidden. So the hero stays full between builds, and the rail hides (rather than deletes) the cards of the five events on stage.
- The same applies on `/events/` to each remaining date of a multi-date event (`listDates`), to each Simbang Gabi night, and to whole sections: a season's schedule, Simbang Gabi, and their jump links disappear at midnight after their last date. When nothing dated is left, "Looking ahead" shows the empty message.
- Every published event appears on the homepage, and every event needs its own photo: `images/GeminiGeneratedImages/web/event-<id>-960.webp` (960×540). Drawings and icons are not used in place of photos (parish decision, 2026-12-06). If the file is missing, the event borrows the weekend Mass photo and `scripts/build.py` names it in a "No photo yet" line when it finishes. The Simbang Gabi nights use `event-simbang-gabi-st-charles` and `event-simbang-gabi-st-matthias`, which also make the photo pair in the homepage Simbang Gabi section. The Events page Advent header uses `events-advent-christmas-hero-1200.webp` (1200×900), with `-week3`, `-week4` and `-christmas` versions so the candles in the photo match the wreath. The wreath, its caption and the photo move to the next week every Saturday at 5 p.m. Pacific (the vigil Mass), and to Christmas at 4 p.m. on Christmas Eve; `js/season.js` swaps them on the day, so no rebuild is needed. Card colour follows the season automatically (violet in Advent, rose on Gaudete Sunday, gold from Christmas Eve, night blue for Simbang Gabi); `"tone"` overrides it.
- `"mass": true` on an event puts its sessions in the Next Mass countdown. A named Mass at a regular weekend time replaces the plain weekend entry.
- Only giving options with `"active": true` and an `https://` URL are published, and the Regular Collection must be the active primary option.
- Legal name, EIN, nonprofit status, and office hours stay hidden until they are set (null means not shown).

### Common updates

- **Add an event:** copy an entry in `data/events.json`, give it a unique `id`, set `sessions` with Pacific offsets (`-08:00` in winter, `-07:00` in summer), add `"mass": true` if it is a Mass, add its photo as `event-<id>-960.webp`, then rebuild. The hero always takes the five closest events; there is nothing to mark.
- **Add a season's schedule (Lent, next Advent):** add an entry to `seasons` (id, overline, title, intro, optional photo) and set `season` to that id on each event. `dateLabel`, `timeLabel`, `dateBadge`, and `listDates` adjust how an event reads when the flyer's wording differs from the generated text (see the `_readme` in `data/events.json`).
- **Update the announcements for a new bulletin:** replace the entries in `announcements` in `data/events.json` (written like events; `summary` is the short text for the homepage card, `description` the full text on `/events/`), add each photo as `event-<id>-960.webp` with its alt text in `data/image-alt.json`, then rebuild. A drive or collection that runs for days gets one session from its first day to its last.
- **Simbang Gabi next year:** replace `simbangGabi.nights` (start, church, city, optional note, and `highlight` with a short tag for the nights to emphasize) and update its overline. The highlighted nights are the ones the homepage shows; put `"home": true` on the St. Matthias night so it joins the Next Mass countdown.
- **Mass times or the livestream:** edit `massTimes` in `data/site.json` (`weekday` 0 is Sunday; `"livestream": true` marks the Mass that is streamed), `massLengthMinutes`, and `youtubeChannelId`.
- **Activate the Annual Appeal:** set `"active": true` in `data/giving.json` after confirming the wording, then rebuild. The homepage, Support Us page, and menu all update.
- **Publish the legal name and EIN:** fill `legal` in `data/site.json`, then rebuild.

## 5. Placeholders

Every non-logo image slot carries the `media-ph` class and a `data-image-slot="…"` name. An empty slot is a `<div>` in a token color (terracotta, sage, slate, sand, taupe, navy, moss, clay) with `aria-hidden="true"`. A filled slot is a decorative `<img alt="">` with the same classes, so it keeps the box's size and shows the color while loading (`img.media-ph` uses `object-fit: cover`). The slots and the photos they need are listed in `docs/needs-parish-confirmation.md`, section F.

The homepage is filled with AI-generated stand-in photos (2026-11-05) from `images/GeminiGeneratedImages/web/`; that folder's README maps each file to its slot. `scripts/build.py` fills the generated regions automatically through `photo()`. The hero carousel, the rail, and the Events timeline all use `event-<event id>-960.webp`, a giving poster uses `<imageSlot>-800.webp`, and a slot with no matching file falls back to its placeholder. The mission tiles, flight tiles, and the Sunday photo row are fixed `<img>` tags in `index.html`. The logo lives in `images/logo/` (128, 256, and 512 px WebP, a 512 px PNG for sharing, and the favicons), all exported from `images/StMatthiasNewLogo.png`.

The inner pages use the same set. `photo()` also fills the Events-page event rows and the Support Us giving cards. Page heroes (`<slot>-960.webp`, 4:5) and section photos (`<slot>-1200.webp`, 4:3) are fixed `<img>` tags in each page. Staff portraits are real headshots in `images/staff/staff-<name>.jpg` (256 px squares, shown as circles). The About Us mission photo and the Ministries worship, care and parish-support photos are in `images/generated/`. Still placeholders: `staff-deacon-david-rolandelli` and `staff-carmen-perlas`.

## 6. Preview locally

```bash
node .claude/serve.js 8787
```

If Node is not installed, from the project folder:

```bash
python3 -m http.server 8787
```

Then open http://localhost:8787/. Every route is a folder with an `index.html`, so both servers resolve `/about-us/` and the other routes.

## 7. Accessibility and technical notes

- One `<h1>` per page (visually hidden on the homepage, because the hero is now an events carousel), landmarks, a skip link, and `aria-labelledby` on sections.
- Dropdowns and drawer: see section 2. The hero carousel has labelled tabs, previous, next, and pause controls; inactive slides are `aria-hidden` and `inert`; Left and Right arrows move between slides; changes made by the visitor are announced.
- The video player is a native `<dialog>`: focus is trapped, Escape closes it, focus returns to the button, and closing it stops the video.
- External links open in a new tab with `rel="noopener"` and a visually hidden "(opens in a new tab)".
- `prefers-reduced-motion` keeps the existing static fallbacks. Under it the carousel does not advance, the rail does not pin, the stars and candles hold still, and nothing is hidden waiting for a scroll. Nothing is hidden without JavaScript either: reveal styles apply only after `js/season.js` adds `fx-on` to `<html>`.
- No framework and no new dependencies. Fonts are served from the site itself (`fonts/`, declared in `css/tokens.css`). No analytics, cookies, ads, or affiliate links. The Mass video loads from `youtube-nocookie.com` only when a visitor opens the player.
- `[hidden]` is forced to `display: none` so data-driven cards held in reserve stay hidden.

## 8. Content decisions

- **No St. Charles information anywhere:** shared-pastor notes, St. Charles Mass and confession times, the St. Charles link, and youth-meeting locations at St. Charles were all removed. Staff bios mention only St. Matthias.
  - Exception (2026-12-06, at Tim Valderrama's request): `/events/` lists the parish's own Advent and Christmas flyer as printed, including its events at St. Charles (Advent Evening of Reflection; Leave the Light On), and the Simbang Gabi section emphasizes the St. Charles night alongside St. Matthias.
- **No bulletins,** bulletin archive, or "coming soon" links. Exception (2026-12-15, at Tim Valderrama's request): the homepage carries the current bulletin's announcements, and `/events/` lists them all. Second collections are not announcements and stay off the site (Tim, 2026-12-15). The old coming-soon interception script is gone, because every route now exists.
- **Plain-language labels:** "Becoming Catholic" (Order of Christian Initiation of Adults, formerly RCIA), "First Communion & Eucharist," and "Support Us." GIFT (Generations in Faith Together) and other acronyms are spelled out on first use.
- **Dated content removed:** pandemic language, anniversaries, past Bible-study archives and handouts, past book clubs, and old program start dates.
- **Fees and amounts** from the old pages are not published, pending confirmation.

## 9. Google for Nonprofits website policy review (2026-11-04)

Reviewed against https://support.google.com/nonprofits/answer/1657899.

| Requirement | Status |
|---|---|
| Domain ownership; no redirects | **Pending.** Must use the parish-owned domain (A3). The Vercel URL is a preview only. No redirects are configured. |
| Substantial, unique content | Met in draft. About Us, Sacraments, Faith Formation, and Ministries are full HTML pages with original, edited text. No PDFs are relied on and no page is "under construction." |
| Clear mission and activities | Met on the homepage (mission is the second section) and About Us. Physical address is in the footer and About Us. **EIN or tax ID still pending** (A1, A2). |
| Navigation and working links | Met. An automated audit found 0 broken internal links or anchors; all 11 external destinations, including both donation links, returned working pages. No empty pages or placeholder social icons. |
| Fast loading | Likely met (static HTML, small CSS and JS, no images yet). **Re-test with PageSpeed Insights after real photos are added.** |
| Mobile-friendly | Met. Tested at 375, 1024, 1200, and 1440 px wide with no horizontal scrolling. |
| HTTPS | Every link and asset uses HTTPS; Vercel serves HTTPS. Confirm on the custom domain. |
| Commercial activity, ads, affiliates | Met. No ads, AdSense, affiliate links, or store. Donation links go to the parish's dedicated secure Vanco pages. |
| Placeholder content | **Pending.** Colored image placeholders must be replaced before review (A4). |

## 10. Files

- Pages: `index.html`, `about-us/`, `sacraments/`, `faith-formation/`, `ministries/`, `events/`, `support-us/`, `privacy/` (each an `index.html`)
- Styles: `css/tokens.css` (unchanged) and `css/site.css` (navigation, placeholders, Support card, and secondary-page styles added)
- Scripts: `js/nav.js` (header, dropdowns, drawer), `js/motion.js` (existing motion, adapted), `js/events.js` (expiry of past events)
- Data and tooling: `data/*.json`, `scripts/build.py`
- Deployment: `.vercelignore` keeps `docs/`, `data/`, `scripts/`, `.claude/`, and `videos/` off the public site

---

## Search engines (added 2026-12-08)

| Piece | Where | Notes |
|---|---|---|
| Redirects from the old WordPress addresses, trailing-slash rule, caching, noindex on the `vercel.app` address | `vercel.json` | Old sections (`/our-parish/…`, `/calendar/…`, old sub-pages of `/sacraments/` and so on) go to the page that now covers them. Old weekly posts and bulletins have no equivalent and return the 404 page. |
| `robots.txt`, `sitemap.xml` | site root | Add a `<url>` line to the sitemap when a page is added. |
| Canonical address, sharing (Open Graph) tags, title, description | each page's `<head>`, written by hand | Titles stay under 60 characters and descriptions under 155. Sharing images are `images/share/<page>-1200x630.jpg`. The Events title and sharing image are seasonal: change them when Advent and Christmas end. |
| Structured data (schema.org) | `<!-- build:schema -->` in each page's `<head>`, written by `scripts/build.py` | Homepage: the parish (from `data/site.json`, `parish` and `seo`). Events page: one Event per upcoming date (from `data/events.json`). Other pages: breadcrumb. |
| Alt text | `data/image-alt.json` for photos the build places; the `alt` attribute for photos written in the page | See that file's `_readme`. Background copies of a photo keep `alt=""` on purpose. |
| Fonts | `fonts/`, declared at the top of `css/tokens.css` | The same files Google Fonts served, so nothing loads from Google. |
| Not-found page | `404.html` | Built like the other pages (header and footer), `noindex`. |


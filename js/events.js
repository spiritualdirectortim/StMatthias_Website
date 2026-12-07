// Keeps the event listings honest between builds: removes anything that has already ended,
// puts what is left in order of its next date, and fills the homepage hero with the closest
// five. Runs before season.js and motion.js. Event content itself lives in data/events.json
// and is rendered by scripts/build.py.
(function () {
  "use strict";

  // Add ?preview-date=2026-12-13T09:50:00-08:00 to any page to see it as it will look then.
  var shift = 0;
  try {
    var match = /[?&]preview-date=([^&#]+)/.exec(window.location.search);
    var preview = match ? Date.parse(decodeURIComponent(match[1])) : NaN;
    if (!isNaN(preview)) shift = preview - Date.now();
  } catch (err) { shift = 0; }
  function now() { return Date.now() + shift; }

  // data-sessions="start/end start/end": the first one that has not finished yet.
  function nextSession(el) {
    var raw = el && el.getAttribute("data-sessions");
    if (!raw) return null;
    var t = now(), found = null;
    raw.split(/\s+/).forEach(function (pair) {
      if (found) return;
      var bits = pair.split("/");
      var start = Date.parse(bits[0]), end = Date.parse(bits[1] || bits[0]);
      if (!isNaN(start) && !isNaN(end) && end > t) found = { start: start, end: end };
    });
    return found;
  }
  window.SM = { now: now, nextSession: nextSession };

  function all(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function remove(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }
  function byNext(a, b) {
    var x = nextSession(a), y = nextSession(b);
    return (x ? x.start : Infinity) - (y ? y.start : Infinity);
  }

  var current = now();
  all("[data-event-end]").forEach(function (el) {
    var end = Date.parse(el.getAttribute("data-event-end"));
    if (!isNaN(end) && end < current) remove(el);
  });

  // Homepage hero: the five closest events, soonest first, or the Mass-times slide if none.
  var staged = {};
  var slidesBox = document.querySelector("[data-stage-slides]");
  if (slidesBox) {
    var limit = 5;
    var fallback = slidesBox.querySelector("[data-slide-fallback]");
    var slides = all("[data-slide]", slidesBox).sort(byNext);
    slides.forEach(function (slide, i) {
      if (i >= limit) { remove(slide); return; }
      slidesBox.insertBefore(slide, fallback);
      slide.hidden = false;
      slide.classList.toggle("is-active", i === 0);
      slide.setAttribute("aria-hidden", String(i !== 0));
      staged[slide.getAttribute("data-id")] = true;
    });
    if (!slides.length && fallback) {
      fallback.hidden = false;
      fallback.classList.add("is-active");
    } else {
      remove(fallback);
    }
  }

  // Homepage rail: everything the hero is not already showing, in date order.
  all("[data-sort-upcoming]").forEach(function (track) {
    var cards = all(".rail-card", track);
    var more = track.querySelector(".rail-more");
    var dated = [], standing = [];
    cards.forEach(function (card) {
      if (card === more) return;
      if (staged[card.getAttribute("data-id")]) { remove(card); return; }
      (card.hasAttribute("data-sessions") ? dated : standing).push(card);
    });
    dated.sort(byNext);
    var month = null;
    dated.concat(standing).forEach(function (card) {
      track.insertBefore(card, more);
      var label = card.getAttribute("data-month");
      card.classList.toggle("is-month-start", label !== month);
      month = label;
    });
    if (!dated.length && !standing.length) remove(track.closest("[data-rail]"));
  });

  // Events page timeline: drop a week's heading once nothing is left under it.
  all("[data-timeline]").forEach(function (timeline) {
    all(".tl-group", timeline).forEach(function (heading) {
      var next = heading.nextElementSibling;
      if (!next || !next.classList.contains("tl-item")) remove(heading);
    });
  });
  all("[data-dayribbon]").forEach(function (ribbon) {
    if (!ribbon.querySelector("li")) remove(ribbon);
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
    var jumps = all("[data-jump]");
    sections.forEach(function (section) {
      if (count(section)) { section.hidden = false; return; }
      if (!anyLeft && section.hasAttribute("data-events-fallback")) {
        section.hidden = false;
        var none = section.querySelector("[data-events-empty]");
        if (none) none.hidden = false;
        return;
      }
      if (section.id) {
        all('a[href="#' + section.id + '"], a[href="/events/#' + section.id + '"]').forEach(function (link) {
          if (link.closest("[data-jump]")) remove(link);
        });
      }
      remove(section);
    });
    jumps.forEach(function (jump) { if (!jump.querySelector("a")) remove(jump); });
  }
})();

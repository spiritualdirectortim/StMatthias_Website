// Homepage stage, Next Mass bar, event rail, Simbang Gabi, and the Advent events page.
// No dependencies. Runs after js/events.js (which removes past events and shares the clock).
// Every piece has a static fallback in the HTML and holds still under prefers-reduced-motion.
(function () {
  "use strict";

  var root = document.documentElement;
  var SM = window.SM || {};
  var nowFn = SM.now || function () { return Date.now(); };
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)");
  var wide = window.matchMedia("(min-width: 1024px)");

  function $(sel, el) { return (el || document).querySelector(sel); }
  function $$(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }

  // ---------------------------------------------------------------- Pacific time
  // The parish keeps Pacific time, whatever the visitor's own clock says.
  var DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var WD = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
  var partsFmt = null;
  try {
    partsFmt = new Intl.DateTimeFormat("en-US", {
      timeZone: "America/Los_Angeles", hourCycle: "h23", weekday: "short",
      year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric"
    });
  } catch (err) { partsFmt = null; }

  function pacific(ms) {
    var d = new Date(ms);
    if (!partsFmt) {
      return { y: d.getFullYear(), mo: d.getMonth() + 1, d: d.getDate(), h: d.getHours(), mi: d.getMinutes(), s: d.getSeconds(), wd: d.getDay() };
    }
    var o = {};
    partsFmt.formatToParts(d).forEach(function (p) { o[p.type] = p.value; });
    return { y: +o.year, mo: +o.month, d: +o.day, h: +o.hour % 24, mi: +o.minute, s: +o.second, wd: WD[o.weekday] };
  }
  function dayNumber(ms) { var p = pacific(ms); return Math.round(Date.UTC(p.y, p.mo - 1, p.d) / 864e5); }
  function clock(ms) {
    var p = pacific(ms);
    if (p.h === 12 && p.mi === 0) return "noon";
    return (p.h % 12 || 12) + ":" + pad(p.mi) + (p.h < 12 ? " a.m." : " p.m.");
  }

  // ---------------------------------------------------------------- one scroll loop
  var tasks = [];
  var ticking = false;
  function frame() {
    ticking = false;
    var vh = window.innerHeight;
    for (var i = 0; i < tasks.length; i++) tasks[i](vh);
  }
  function requestFrame() {
    if (!ticking) { ticking = true; window.requestAnimationFrame(frame); }
  }

  // ---------------------------------------------------------------- reveals
  function initReveals() {
    var targets = $$("[data-fx], [data-fx-stagger], .rail-card, .tl-item");
    if (!targets.length) return;
    $$("[data-fx-stagger]").forEach(function (group) {
      Array.prototype.forEach.call(group.children, function (child, i) { child.style.setProperty("--i", i); });
    });
    if (!("IntersectionObserver" in window) || reduce.matches) return;
    root.classList.add("fx-on");
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-in");
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: .08 });
    targets.forEach(function (t) { io.observe(t); });
    // Never leave content hidden if the observer is throttled (background tab, print).
    window.addEventListener("beforeprint", function () { targets.forEach(function (t) { t.classList.add("is-in"); }); });
  }

  // ---------------------------------------------------------------- starfield
  function initSky(canvas) {
    var ctx = canvas.getContext && canvas.getContext("2d");
    var host = canvas.parentNode;
    if (!ctx || !host) return;
    var stars = [], w = 0, h = 0, visible = false, raf = 0, last = 0, shoot = null, nextShoot = 0;

    function resize() {
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      w = host.clientWidth; h = host.clientHeight;
      if (!w || !h) return;
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var count = Math.round(clamp(w * h / 8500, 36, 190));
      stars = [];
      for (var i = 0; i < count; i++) {
        stars.push({
          x: Math.random() * w, y: Math.random() * h, r: Math.random() * 1.15 + .3,
          a: Math.random() * .55 + .2, sp: Math.random() * 1.3 + .35, ph: Math.random() * 6.283, warm: Math.random() < .3
        });
      }
      draw(0);
    }
    function draw(t) {
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        var tw = reduce.matches ? 1 : .6 + .4 * Math.sin(t / 1000 * s.sp + s.ph);
        // Fade toward the bottom so stars thin out behind the content below.
        ctx.globalAlpha = s.a * tw * (1 - .75 * s.y / h);
        ctx.fillStyle = s.warm ? "#F6D79A" : "#FFFFFF";
        ctx.beginPath();
        ctx.arc(s.x, s.y, s.r, 0, 6.2832);
        ctx.fill();
      }
      if (shoot) {
        var p = (t - shoot.t0) / shoot.dur;
        if (p >= 1) shoot = null;
        else {
          var x = shoot.x + shoot.dx * p, y = shoot.y + shoot.dy * p;
          var grad = ctx.createLinearGradient(x, y, x - shoot.dx * .16, y - shoot.dy * .16);
          grad.addColorStop(0, "rgba(255,244,214," + (.85 * Math.sin(Math.PI * p)).toFixed(3) + ")");
          grad.addColorStop(1, "rgba(255,244,214,0)");
          ctx.globalAlpha = 1; ctx.strokeStyle = grad; ctx.lineWidth = 1.4; ctx.lineCap = "round";
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - shoot.dx * .16, y - shoot.dy * .16); ctx.stroke();
        }
      }
      ctx.globalAlpha = 1;
    }
    function loop(t) {
      raf = 0;
      if (!visible || reduce.matches) return;
      if (t - last > 32) {           // about 30 frames a second is plenty for twinkling
        last = t;
        if (!shoot && t > nextShoot) {
          if (nextShoot) shoot = { t0: t, dur: 900, x: w * (.25 + Math.random() * .6), y: h * Math.random() * .3, dx: -w * .22, dy: h * .2 };
          nextShoot = t + 7000 + Math.random() * 9000;
        }
        draw(t);
      }
      raf = window.requestAnimationFrame(loop);
    }
    function start() { if (!raf && visible && !reduce.matches) raf = window.requestAnimationFrame(loop); }

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; start(); }).observe(host);
    } else { visible = true; }
    if ("ResizeObserver" in window) new ResizeObserver(resize).observe(host);
    else window.addEventListener("resize", resize);
    resize();
    start();
  }

  // ---------------------------------------------------------------- "Today", "Tomorrow", "In 5 days"
  function relative(start, end) {
    var t = nowFn();
    if (t >= start && t < end) return { text: "Happening now", cls: "is-now" };
    var diff = dayNumber(start) - dayNumber(t);
    if (diff === 0 && t < start) return { text: "Today", cls: "is-today" };
    if (diff === 1) return { text: "Tomorrow", cls: "is-soon" };
    if (diff > 1 && diff <= 21) return { text: "In " + diff + " days", cls: "" };
    return null;
  }
  function paintRelative() {
    if (!SM.nextSession) return;
    $$("[data-rel]").forEach(function (chip) {
      var host = chip.closest("[data-sessions]");
      var session = host && SM.nextSession(host);
      var rel = session && relative(session.start, session.end);
      if (!rel) { chip.hidden = true; return; }
      chip.textContent = rel.text;
      chip.className = "chip-rel" + (rel.cls ? " " + rel.cls : "");
      chip.hidden = false;
    });
  }

  function setDigit(el, text) {
    if (!el || el.textContent === text) return;
    el.textContent = text;
    if (reduce.matches) return;
    el.classList.remove("is-flip");
    void el.offsetWidth;
    el.classList.add("is-flip");
  }

  // ---------------------------------------------------------------- Next Mass bar
  function initMassbar() {
    var bar = $("[data-massbar]");
    if (!bar) return;
    var weekly, special;
    try {
      weekly = JSON.parse(bar.getAttribute("data-weekly") || "[]");
      special = JSON.parse(bar.getAttribute("data-special") || "[]");
    } catch (err) { return; }
    var length = (+bar.getAttribute("data-length") || 60) * 6e4;
    var label = $("[data-mass-label]", bar), whenEl = $("[data-mass-when]", bar), nameEl = $("[data-mass-name]", bar);
    var count = $("[data-mass-count]", bar), watch = $("[data-watch]", bar), watchLabel = $("[data-watch-label]", bar);
    var units = {};
    $$("[data-u]", bar).forEach(function (u) { units[u.getAttribute("data-u")] = u; });

    function upcoming(t) {
      var p = pacific(t);
      var wall = Date.UTC(p.y, p.mo - 1, p.d, p.h, p.mi, p.s);
      var offset = wall - Math.floor(t / 1000) * 1000;      // Pacific wall clock minus real time
      var list = weekly.map(function (m) {
        var start = Date.UTC(p.y, p.mo - 1, p.d + (m.d - p.wd + 7) % 7, m.h, m.m);
        if (start + length < wall) start += 7 * 864e5;
        return { start: start - offset, end: start - offset + length, name: "", live: !!m.live };
      });
      special.forEach(function (s) {
        var a = Date.parse(s.s), b = Date.parse(s.e);
        if (isNaN(a) || isNaN(b) || b < t) return;
        // A named Mass at a regular weekend time replaces the plain entry.
        list = list.filter(function (m) { return Math.abs(m.start - a) > 30 * 6e4; });
        list.push({ start: a, end: b, name: s.n, live: false });
      });
      list.sort(function (a, b) { return a.start - b.start; });
      return list;
    }

    function tick() {
      var t = nowFn();
      var next = upcoming(t)[0];
      if (!next) return;
      var on = t >= next.start - 5 * 6e4 && t < next.end;
      var live = on && next.live;
      var p = pacific(next.start);
      var away = dayNumber(next.start) - dayNumber(t);
      var day = away === 0 ? "Today" : away === 1 ? "Tomorrow" : DAYS[p.wd] + (away > 6 ? ", " + MONTHS[p.mo - 1] + " " + p.d : "");
      var whenText = day + " · " + clock(next.start);
      if (whenEl.textContent !== whenText) whenEl.textContent = whenText;
      var labelText = live ? "Live now" : on ? "Mass is under way" : "Next Mass";
      if (label.textContent !== labelText) label.textContent = labelText;
      var nameText = next.name || (next.live ? "Streamed live on YouTube" : "");
      if (nameEl) { nameEl.textContent = nameText; nameEl.hidden = !nameText; }
      bar.classList.toggle("is-live", live);
      bar.classList.toggle("is-now", on);
      if (count) {
        count.hidden = on;
        if (!on) {
          var left = Math.max(0, next.start - t);
          setDigit(units.d, String(Math.floor(left / 864e5)));
          setDigit(units.h, pad(Math.floor(left % 864e5 / 36e5)));
          setDigit(units.m, pad(Math.floor(left % 36e5 / 6e4)));
          setDigit(units.s, pad(Math.floor(left % 6e4 / 1000)));
        }
      }
      if (watch && watchLabel) {
        var mode = live ? "live" : "latest";
        if (watch.getAttribute("data-watch") !== mode) {
          watch.setAttribute("data-watch", mode);
          watch.href = bar.getAttribute(live ? "data-live-url" : "data-latest-url");
          watchLabel.textContent = live ? "Watch live" : "Watch the latest Mass";
        }
      }
    }
    tick();
    window.setInterval(tick, 1000);
  }

  // ---------------------------------------------------------------- Mass video player
  // Links marked data-watch open YouTube in a new tab without JavaScript. With it, they open a
  // player on the page. Nothing is requested from YouTube until the visitor asks to watch.
  function initWatch() {
    var triggers = $$("[data-watch]");
    var holder = $("[data-channel]");
    var channel = holder && holder.getAttribute("data-channel");
    if (!triggers.length || !channel || !window.HTMLDialogElement) return;
    var dialog = null, frame, tabs, out, opener = null;

    function sources(mode) {
      return mode === "live"
        ? { src: "https://www.youtube-nocookie.com/embed/live_stream?channel=" + channel + "&autoplay=1&rel=0", page: "https://www.youtube.com/channel/" + channel + "/live" }
        : { src: "https://www.youtube-nocookie.com/embed/videoseries?list=UULV" + channel.slice(2) + "&autoplay=1&rel=0", page: "https://www.youtube.com/channel/" + channel + "/streams" };
    }
    function play(mode) {
      var s = sources(mode);
      frame.innerHTML = "";
      var iframe = document.createElement("iframe");
      iframe.src = s.src;
      iframe.title = mode === "live" ? "St. Matthias Mass, live stream" : "The most recent St. Matthias Mass";
      iframe.allow = "accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen";
      iframe.allowFullscreen = true;
      iframe.referrerPolicy = "strict-origin-when-cross-origin";
      frame.appendChild(iframe);
      out.href = s.page;
      tabs.forEach(function (tab) { tab.setAttribute("aria-pressed", String(tab.getAttribute("data-mode") === mode)); });
    }
    function build() {
      dialog = document.createElement("dialog");
      dialog.className = "watch";
      dialog.setAttribute("aria-labelledby", "watch-title");
      dialog.innerHTML =
        '<div class="watch-head"><p class="watch-title" id="watch-title">Mass at St. Matthias</p>' +
        '<button class="watch-close" type="button" aria-label="Close the video"><svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>' +
        '<div class="watch-frame"></div>' +
        '<div class="watch-foot"><div class="watch-tabs" role="group" aria-label="Choose a video">' +
        '<button type="button" data-mode="latest">Latest Mass</button><button type="button" data-mode="live">Live stream</button></div>' +
        '<a href="#" target="_blank" rel="noopener">Open on YouTube<span class="visually-hidden"> (opens in a new tab)</span></a></div>' +
        '<p class="watch-note">The live stream plays only while a Mass is being streamed. Video is provided by YouTube.</p>';
      document.body.appendChild(dialog);
      frame = $(".watch-frame", dialog);
      out = $(".watch-foot a", dialog);
      tabs = $$(".watch-tabs button", dialog);
      tabs.forEach(function (tab) { tab.addEventListener("click", function () { play(tab.getAttribute("data-mode")); }); });
      $(".watch-close", dialog).addEventListener("click", function () { dialog.close(); });
      dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });
      dialog.addEventListener("close", function () {
        frame.innerHTML = "";                                // stops playback
        if (opener && opener.focus) opener.focus();
      });
    }
    triggers.forEach(function (trigger) {
      var note = $("[data-watch-newtab]", trigger);
      if (note) note.textContent = " (opens a video player)";
      trigger.addEventListener("click", function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
        e.preventDefault();
        if (!dialog) build();
        opener = trigger;
        play(trigger.getAttribute("data-watch") === "live" ? "live" : "latest");
        dialog.showModal();
      });
    });
  }

  // ---------------------------------------------------------------- hero stage
  function initStage() {
    var stage = $("[data-stage]");
    if (!stage) return;
    var slides = [], tabs = [];
    var chrome = $("[data-stage-chrome]", stage), tabsBox = $("[data-stage-tabs]", stage);
    var status = $("[data-stage-status]", stage), pauseBtn = $("[data-stage-pause]", stage);
    var index = 0, userPaused = false, hovering = false, focused = false, onScreen = true, leaveTimer = 0;

    tasks.push(function () {
      var rect = stage.getBoundingClientRect();
      stage.style.setProperty("--sy", clamp(-rect.top / Math.max(1, rect.height), 0, 1).toFixed(3));
    });

    // The card leans toward the pointer.
    if (fine.matches && !reduce.matches) {
      var tiltFrame = 0, tx = 0, ty = 0;
      stage.addEventListener("pointermove", function (e) {
        var rect = stage.getBoundingClientRect();
        tx = (e.clientX - rect.left) / rect.width - .5;
        ty = (e.clientY - rect.top) / rect.height - .5;
        if (tiltFrame) return;
        tiltFrame = window.requestAnimationFrame(function () {
          tiltFrame = 0;
          stage.classList.add("is-tilting");
          stage.style.setProperty("--ry", (tx * 9).toFixed(2) + "deg");
          stage.style.setProperty("--rx", (-ty * 7).toFixed(2) + "deg");
        });
      });
      stage.addEventListener("pointerleave", function () {
        stage.classList.remove("is-tilting");
        stage.style.setProperty("--ry", "0deg");
        stage.style.setProperty("--rx", "0deg");
      });
    }

    if (!chrome || !tabsBox) return;

    function makeTab(slide, i) {
      var title = $(".stage-title", slide);
      var name = title ? title.textContent : "Event";
      var b = document.createElement("button");
      b.type = "button";
      b.className = "stage-tab";
      b.setAttribute("aria-label", name + ", " + slide.getAttribute("data-tab") + " (" + (i + 1) + " of " + slides.length + ")");
      b.innerHTML = '<span class="stage-tab-bar"><i></i></span><span class="stage-tab-date"></span><span class="stage-tab-title"></span>';
      b.children[1].textContent = slide.getAttribute("data-tab") || "";
      b.children[2].textContent = name;
      b.addEventListener("click", function () { go(i, true); });
      tabsBox.appendChild(b);
      return b;
    }

    // js/events.js decides which five events are on stage. When one ends while the page is
    // open, it is gone and the next event has moved up: rebuild the tabs to match.
    function rebuild() {
      var next = $$("[data-slide]", stage).filter(function (s) { return !s.hidden; });
      if (next.length === slides.length && next.every(function (s, i) { return s === slides[i]; })) return false;
      var showing = slides[index], keep = showing ? next.indexOf(showing) : -1;
      slides = next;
      tabsBox.textContent = "";
      tabs = slides.map(makeTab);
      chrome.hidden = slides.length < 2;
      if (!slides.length) return true;
      // Stay on the event being read; if it just ended, show the one that took its place.
      index = keep >= 0 ? keep : Math.min(index, slides.length - 1);
      return true;
    }

    function syncPause() {
      var paused = userPaused || hovering || focused || !onScreen || document.hidden || reduce.matches;
      stage.classList.toggle("is-paused", paused);
    }

    function go(to, byUser) {
      if (!slides.length) return;
      var prev = index;
      index = (to + slides.length) % slides.length;
      var forward = byUser ? (to >= prev) : true;
      stage.setAttribute("data-dir", forward ? "next" : "prev");
      window.clearTimeout(leaveTimer);
      slides.forEach(function (slide, i) {
        var active = i === index;
        slide.classList.toggle("is-leaving", i === prev && !active);
        slide.classList.toggle("is-active", active);
        slide.setAttribute("aria-hidden", String(!active));
        if ("inert" in slide) slide.inert = !active;
      });
      leaveTimer = window.setTimeout(function () {
        slides.forEach(function (slide) { slide.classList.remove("is-leaving"); });
      }, 900);
      tabs.forEach(function (tab, i) {
        tab.classList.remove("is-active");
        tab.classList.toggle("is-done", i < index);
        if (i === index) tab.setAttribute("aria-current", "true"); else tab.removeAttribute("aria-current");
      });
      void tabsBox.offsetWidth;                              // restart the progress bar
      tabs[index].classList.add("is-active");
      if (byUser && status) {
        var title = $(".stage-title", slides[index]);
        status.textContent = (title ? title.textContent : "Event") + ", " + (index + 1) + " of " + slides.length;
      }
    }

    // The active tab's bar is the timer: when it finishes filling, the next slide comes up.
    tabsBox.addEventListener("animationend", function (e) {
      if (e.animationName === "tabfill") go(index + 1, false);
    });

    var prevBtn = $("[data-stage-prev]", stage), nextBtn = $("[data-stage-next]", stage);
    if (prevBtn) prevBtn.addEventListener("click", function () { go(index - 1, true); });
    if (nextBtn) nextBtn.addEventListener("click", function () { go(index + 1, true); });
    if (pauseBtn) {
      if (reduce.matches) pauseBtn.hidden = true;
      pauseBtn.addEventListener("click", function () {
        userPaused = !userPaused;
        pauseBtn.setAttribute("aria-pressed", String(userPaused));
        pauseBtn.setAttribute("aria-label", userPaused ? "Play the slideshow" : "Pause the slideshow");
        syncPause();
      });
    }
    chrome.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); go(index + 1, true); tabs[index].focus(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(index - 1, true); tabs[index].focus(); }
    });

    // Reading pauses the timer: pointer over the words or the tabs, or keyboard focus anywhere inside.
    $$(".stage-copy, .stage-chrome", stage).forEach(function (zone) {
      zone.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") { hovering = true; syncPause(); } });
      zone.addEventListener("pointerleave", function () { hovering = false; syncPause(); });
    });
    // Keyboard focus pauses it; a mouse click on a tab does not hold it paused afterwards.
    function keyboardFocus() {
      try { return !!stage.querySelector(":focus-visible"); }
      catch (err) { return stage.contains(document.activeElement); }
    }
    stage.addEventListener("focusin", function () { focused = keyboardFocus(); syncPause(); });
    stage.addEventListener("focusout", function () {
      window.setTimeout(function () { focused = keyboardFocus(); syncPause(); }, 0);
    });
    document.addEventListener("visibilitychange", syncPause);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) { onScreen = entries[0].isIntersecting; syncPause(); }, { threshold: .35 }).observe(stage);
    }

    // Swipe between events on touch screens.
    var touch = null;
    var slidesBox = $("[data-stage-slides]", stage);
    slidesBox.addEventListener("touchstart", function (e) { var p = e.changedTouches[0]; touch = { x: p.clientX, y: p.clientY }; }, { passive: true });
    slidesBox.addEventListener("touchend", function (e) {
      if (!touch) return;
      var p = e.changedTouches[0], dx = p.clientX - touch.x, dy = p.clientY - touch.y;
      touch = null;
      if (Math.abs(dx) < 44 || Math.abs(dx) <= Math.abs(dy)) return;
      go(index + (dx < 0 ? 1 : -1), true);
    }, { passive: true });

    stage.setAttribute("data-dir", "next");
    rebuild();
    go(0, false);
    syncPause();
    document.addEventListener("sm:events", function (e) {
      if (e.detail && e.detail.changed && rebuild()) go(index, false);
    });
  }

  // ---------------------------------------------------------------- event rail
  // The cards drift sideways on their own in a seamless loop (a second, hidden copy of the
  // cards follows the first). It never takes over the page: vertical wheel and swipe pass
  // straight through. It pauses on hover, focus, touch, drag and the pause button, while off
  // screen or in a background tab, and holds still under prefers-reduced-motion.
  function initRail() {
    var sec = $("[data-rail]");
    if (!sec) return;
    var viewport = $("[data-rail-viewport]", sec), track = $("[data-rail-track]", sec), bar = $("[data-rail-progress]", sec);
    var prev = $("[data-rail-prev]", sec), next = $("[data-rail-next]", sec), pauseBtn = $("[data-rail-pause]", sec);
    if (!viewport || !track) return;
    var SPEED = 36;      // px per second
    var IDLE = 4000;     // ms to wait after someone moves the rail themselves
    var originals = [], loopW = 0, extra = 0, pos = 0, looping = false;
    var hovering = false, focused = false, held = false, userPaused = false, onScreen = true;
    var idleUntil = 0, last = 0, raf = 0;

    function now() { return window.performance ? performance.now() : Date.now(); }
    function wrap(x) { return looping && loopW ? ((x % loopW) + loopW) % loopW : clamp(x, 0, extra); }
    function apply() { viewport.scrollLeft = pos; }
    function paint() {
      var p = looping ? pos / loopW : (extra ? pos / extra : 0);
      p = clamp(p, 0, 1);
      if (bar) bar.style.transform = "scaleX(" + Math.max(.08, p).toFixed(4) + ")";
      if (prev) prev.disabled = !looping && p <= .001;
      if (next) next.disabled = !looping && p >= .999;
    }
    function rest() { idleUntil = now() + IDLE; }

    function addCopy() {
      originals.forEach(function (card) {
        var c = card.cloneNode(true);
        c.classList.add("rail-clone", "is-in");
        c.setAttribute("aria-hidden", "true");
        $$("[id]", c).forEach(function (el) { el.removeAttribute("id"); });
        $$("a, button", c).forEach(function (el) { el.setAttribute("tabindex", "-1"); });
        track.appendChild(c);
      });
    }
    function measure() {
      var ratio = looping && loopW ? pos / loopW : 0;
      $$(".rail-clone", track).forEach(function (c) { track.removeChild(c); });
      // Cards for events the hero is showing are hidden by js/events.js; leave them out.
      originals = $$(".rail-card", track).filter(function (c) { return !c.hidden; });
      extra = Math.max(0, track.scrollWidth - viewport.clientWidth);
      looping = originals.length > 1 && extra > 40;
      if (looping) {
        addCopy();
        loopW = $(".rail-clone", track).offsetLeft - originals[0].offsetLeft;
        // Short rails need more copies so the loop never runs out of cards on screen.
        for (var guard = 0; guard < 6 && track.scrollWidth - viewport.clientWidth < loopW + viewport.clientWidth; guard++) addCopy();
        pos = wrap(ratio * loopW);
      } else {
        pos = clamp(viewport.scrollLeft, 0, extra);
      }
      sec.classList.toggle("is-looping", looping);
      apply();
      paint();
      kick();
    }

    function running() {
      return looping && !userPaused && !reduce.matches && onScreen && !hovering && !focused && !held && !document.hidden;
    }
    function tick(t) {
      raf = 0;
      if (!running()) { last = 0; return; }
      if (last && t > idleUntil) {
        pos = wrap(pos + SPEED * Math.min(t - last, 64) / 1000);
        apply();
        paint();
      }
      last = t;
      raf = window.requestAnimationFrame(tick);
    }
    function kick() { if (!raf && running()) raf = window.requestAnimationFrame(tick); }

    // Someone scrolled the rail (swipe, trackpad, keyboard focus, the arrow buttons).
    viewport.addEventListener("scroll", function () {
      if (Math.abs(viewport.scrollLeft - pos) <= 1.5) return;
      pos = viewport.scrollLeft;
      if (looping && pos >= loopW) { pos -= loopW; apply(); }
      rest();
      paint();
    }, { passive: true });

    function step(dir) {
      var card = $(".rail-card:not([hidden])", track);
      var size = (card ? card.getBoundingClientRect().width + 20 : 300) * (wide.matches ? 2 : 1);
      var target = pos + dir * size;
      if (looping && target < 0) { pos += loopW; apply(); target += loopW; }
      if (!looping) target = clamp(target, 0, extra);
      rest();
      viewport.scrollTo({ left: target, behavior: reduce.matches ? "instant" : "smooth" });
    }
    if (prev) prev.addEventListener("click", function () { step(-1); });
    if (next) next.addEventListener("click", function () { step(1); });
    if (pauseBtn) pauseBtn.addEventListener("click", function () {
      userPaused = !userPaused;
      pauseBtn.setAttribute("aria-pressed", userPaused ? "true" : "false");
      kick();
    });

    // Hold still while someone is pointing at, touching or tabbing through the cards.
    viewport.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") { hovering = true; } });
    viewport.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") { hovering = false; kick(); } });
    viewport.addEventListener("touchstart", function () { held = true; }, { passive: true });
    function letGo() { if (held) { held = false; rest(); kick(); } }
    viewport.addEventListener("touchend", letGo, { passive: true });
    viewport.addEventListener("touchcancel", letGo, { passive: true });
    sec.addEventListener("focusin", function () { focused = true; });
    sec.addEventListener("focusout", function (e) {
      if (!sec.contains(e.relatedTarget)) { focused = false; kick(); }
    });

    // Drag with a mouse.
    var drag = null;
    viewport.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0) return;
      drag = { x: e.clientX, from: pos, moved: false };
    });
    window.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x;
      if (!drag.moved && Math.abs(dx) < 6) return;
      drag.moved = true;
      viewport.classList.add("is-dragging");
      pos = wrap(drag.from - dx);
      apply();
      paint();
    });
    function endDrag() {
      if (!drag) return;
      var moved = drag.moved;
      drag = null;
      rest();
      if (moved) window.setTimeout(function () { viewport.classList.remove("is-dragging"); }, 0);
    }
    window.addEventListener("pointerup", endDrag);
    window.addEventListener("pointercancel", endDrag);
    viewport.addEventListener("dragstart", function (e) { e.preventDefault(); });
    viewport.addEventListener("click", function (e) {
      if (viewport.classList.contains("is-dragging")) { e.preventDefault(); e.stopPropagation(); }
    }, true);

    // Only move while the section is on screen and the tab is in front.
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        onScreen = entries[entries.length - 1].isIntersecting;
        kick();
      }).observe(sec);
    }
    document.addEventListener("visibilitychange", kick);
    if (reduce.addEventListener) reduce.addEventListener("change", kick);

    var pending = false;
    function remeasure() {
      if (pending) return;
      pending = true;
      window.requestAnimationFrame(function () { pending = false; measure(); });
    }
    window.addEventListener("resize", remeasure);
    window.addEventListener("load", remeasure);
    document.addEventListener("sm:events", function (e) { if (e.detail && e.detail.changed) remeasure(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(remeasure);
    measure();
  }

  // ---------------------------------------------------------------- countdown ("18 days until Christmas")
  function initCountdowns() {
    $$("[data-countdown]").forEach(function (el) {
      var target = Date.parse(el.getAttribute("data-countdown"));
      if (isNaN(target)) return;
      var units = null;
      function tick() {
        var left = target - nowFn();
        if (left <= 0) {
          if (units !== false) { el.innerHTML = '<span class="adv-count-static">Merry Christmas!</span>'; units = false; }
          return;
        }
        if (!units) {
          el.innerHTML = "";
          units = {};
          [["d", "days"], ["h", "hrs"], ["m", "min"], ["s", "sec"]].forEach(function (pair) {
            var box = document.createElement("span");
            box.className = "cd-unit";
            var b = document.createElement("b"), i = document.createElement("i");
            i.textContent = pair[1];
            box.appendChild(b); box.appendChild(i);
            el.appendChild(box);
            units[pair[0]] = b;
          });
          var tail = document.createElement("span");
          tail.className = "cd-tail";
          tail.textContent = "until Christmas";
          el.appendChild(tail);
          el.setAttribute("role", "timer");
          el.setAttribute("aria-label", "Countdown to Christmas Day");
        }
        setDigit(units.d, String(Math.floor(left / 864e5)));
        setDigit(units.h, pad(Math.floor(left % 864e5 / 36e5)));
        setDigit(units.m, pad(Math.floor(left % 36e5 / 6e4)));
        setDigit(units.s, pad(Math.floor(left % 6e4 / 1000)));
      }
      tick();
      window.setInterval(tick, 1000);
    });
  }

  // ---------------------------------------------------------------- Advent wreath
  function initWreath() {
    var wreath = $("[data-wreath]");
    if (!wreath) return;
    var sundays = (wreath.getAttribute("data-sundays") || "").split(",");
    var christmas = Date.parse(wreath.getAttribute("data-christmas"));
    var t = nowFn();
    // Each Sunday's candle is lit at the Saturday 5 p.m. vigil Mass, so the week turns over then:
    // seven hours after Saturday 5 p.m. Pacific is Sunday midnight.
    var p = pacific(t + 7 * 36e5);
    var today = p.y + "-" + pad(p.mo) + "-" + pad(p.d);
    var lit = t >= christmas ? 5 : sundays.filter(function (s) { return s && s <= today; }).length;
    var caption = $("[data-wreath-caption]", wreath), sub = $("[data-wreath-sub]", wreath);
    if (caption) caption.textContent = lit >= 5 ? "The Christmas Season" : lit ? ["First", "Second", "Third", "Fourth"][lit - 1] + " Week of Advent" : "Advent is coming";
    if (sub) sub.textContent = lit >= 5 ? "Every candle is lit." : lit ? ["One candle", "Two candles", "Three candles", "Four candles"][lit - 1] + " lit. The light grows each Sunday until Christmas." : "The first candle is lit on the First Sunday of Advent.";
    // The header photo follows the wreath: each stage shows the latest photo made for it.
    var photo = $("[data-wreath-photos]");
    if (photo) {
      var photos = null;
      try { photos = JSON.parse(photo.getAttribute("data-wreath-photos")); } catch (err) { photos = null; }
      if (photos) {
        var stages = Object.keys(photos).map(Number).sort(function (a, b) { return a - b; });
        var pick = stages[0];
        stages.forEach(function (s) { if (s <= lit) pick = s; });
        var chosen = photos[pick];
        if (chosen && photo.getAttribute("src") !== chosen.src) {
          photo.setAttribute("src", chosen.src);
          photo.setAttribute("alt", chosen.alt || "");
        }
      }
    }
    var candles = $$("[data-candle]", wreath);
    var animate = !reduce.matches;
    candles.forEach(function (c) {
      var order = +c.getAttribute("data-candle");
      var on = lit >= order;
      if (!animate) { c.classList.toggle("is-lit", on); return; }
      // Light them one at a time, in order.
      c.classList.remove("is-lit");
      if (on) window.setTimeout(function () { c.classList.add("is-lit"); }, 500 + order * 420);
    });
  }

  // ---------------------------------------------------------------- timeline + day ribbon
  function initTimeline() {
    var tl = $("[data-timeline]");
    if (!tl) return;
    var fill = $("[data-tl-fill]", tl), items = $$(".tl-item", tl);
    var ribbon = $("[data-dayribbon]"), list = ribbon && $("ol", ribbon);
    var chips = ribbon ? $$("li[data-day]", ribbon) : [];
    var activeDay = null;
    // An event that ends while the page is open is taken out by js/events.js.
    document.addEventListener("sm:events", function (e) {
      if (!e.detail || !e.detail.changed) return;
      items = $$(".tl-item", tl);
      chips = ribbon ? $$("li[data-day]", ribbon) : [];
      activeDay = null;
      requestFrame();
    });

    function mark(day) {
      if (day === activeDay) return;
      activeDay = day;
      chips.forEach(function (chip) {
        var on = chip.getAttribute("data-day") === day;
        chip.classList.toggle("is-active", on);
        if (on && list) {
          var target = chip.offsetLeft - (list.clientWidth - chip.offsetWidth) / 2;
          list.scrollTo({ left: target, behavior: reduce.matches ? "auto" : "smooth" });
        }
      });
    }
    tasks.push(function (vh) {
      if (!tl.isConnected) return;
      var rect = tl.getBoundingClientRect();
      if (rect.bottom < -200 || rect.top > vh + 200) return;
      var line = vh * .55;
      if (fill) fill.style.transform = "scaleY(" + clamp((line - rect.top) / rect.height, 0, 1).toFixed(4) + ")";
      var current = null;
      items.forEach(function (item) {
        var node = $(".tl-node", item) || item;
        var r = node.getBoundingClientRect();
        var passed = r.top + r.height / 2 < line;
        item.classList.toggle("is-passed", passed);
        if (passed) current = item;
      });
      mark(current ? current.getAttribute("data-day") : (rect.top < line && items[0] ? items[0].getAttribute("data-day") : null));
    });
  }

  // ---------------------------------------------------------------- gentle parallax
  function initParallax() {
    var els = $$("[data-parallax]");
    if (!els.length || reduce.matches) return;
    tasks.push(function (vh) {
      els.forEach(function (el) {
        var host = el.parentNode.getBoundingClientRect();
        if (host.bottom < 0 || host.top > vh) return;
        var rate = +el.getAttribute("data-parallax") || 0;
        el.style.transform = "translate3d(0," + ((host.top + host.height / 2 - vh / 2) * rate).toFixed(1) + "px,0)";
      });
    });
  }

  initReveals();
  $$("[data-sky]").forEach(initSky);
  paintRelative();
  window.setInterval(paintRelative, 60000);
  document.addEventListener("sm:events", paintRelative);
  initMassbar();
  initWatch();
  initStage();
  initRail();
  initCountdowns();
  initWreath();
  initTimeline();
  initParallax();

  window.addEventListener("scroll", requestFrame, { passive: true });
  window.addEventListener("resize", requestFrame);
  window.addEventListener("load", requestFrame);
  frame();
})();

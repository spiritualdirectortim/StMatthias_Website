// Progressive motion for the St. Matthias narrative homepage.
// Every section has a static fallback and respects reduced-motion preferences.
(function () {
  var doc = document.documentElement;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var desktop = window.matchMedia("(min-width: 768px)");
  doc.classList.add("js");

  function splitWords(el, className) {
    var n = 0;
    function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (child) {
        if (child.nodeType === 3) {
          var frag = document.createDocumentFragment();
          child.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) {
              frag.appendChild(document.createTextNode(" "));
              return;
            }
            var outer = document.createElement("span");
            outer.className = className;
            var inner = document.createElement("span");
            inner.textContent = part;
            inner.style.setProperty("--i", n++);
            outer.appendChild(inner);
            frag.appendChild(outer);
          });
          node.replaceChild(frag, child);
        } else if (child.nodeType === 1) {
          walk(child);
        }
      });
    }
    walk(el);
    return n;
  }

  document.querySelectorAll("[data-split]").forEach(function (el) {
    splitWords(el, "w");
    el.classList.add("split");
  });

  var missionWords = [];
  document.querySelectorAll("[data-word-light] h2").forEach(function (el) {
    splitWords(el, "lit-word");
    missionWords = missionWords.concat(Array.prototype.slice.call(el.querySelectorAll(".lit-word")));
  });

  var ready = false;
  function markReady() {
    if (ready) return;
    ready = true;
    doc.classList.add("is-ready");
  }
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(function () { window.setTimeout(markReady, 40); });
  }
  window.setTimeout(markReady, 800);

  document.querySelectorAll("[data-reveal-stagger]").forEach(function (group) {
    Array.prototype.forEach.call(group.children, function (child, i) {
      child.style.setProperty("--i", i);
    });
  });
  var revealTargets = document.querySelectorAll("[data-reveal], [data-reveal-stagger]");
  if ("IntersectionObserver" in window && !reduce.matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: .07 });
    revealTargets.forEach(function (target) { io.observe(target); });
  } else {
    revealTargets.forEach(function (target) { target.classList.add("is-in"); });
  }

  var scrubs = Array.prototype.slice.call(document.querySelectorAll("[data-scrub]"));
  var missionSection = document.querySelector(".mission-scroll");
  var missionImages = missionSection ? Array.prototype.slice.call(missionSection.querySelectorAll(".mission-image")) : [];
  var sundaySection = document.querySelector(".sunday");
  var flightLayer = document.querySelector("[data-ministry-flight]");
  var flightImages = flightLayer ? Array.prototype.slice.call(flightLayer.querySelectorAll("[data-flight-image]")) : [];
  // The photo row above "Join us this Sunday" (see .sunday-photos in css/season.css) lifts off and
  // flies down into the side margins of the mission section that follows.
  var flightTargets = Array.prototype.slice.call(document.querySelectorAll("[data-flight-targets] img"));
  var flightTilts = [-4, 2.5, -1, 3, -3];
  var ticking = false;

  function progressFor(el, viewportHeight) {
    var rect = el.getBoundingClientRect();
    var travel = rect.height - viewportHeight;
    if (travel <= 0) return 1;
    return Math.min(1, Math.max(0, -rect.top / travel));
  }

  function clamp01(value) {
    return Math.min(1, Math.max(0, value));
  }

  function lerp(from, to, amount) {
    return from + (to - from) * amount;
  }

  function ease(amount) {
    amount = clamp01(amount);
    return amount * amount * (3 - 2 * amount);
  }

  function missionPhotoRects(viewportWidth, viewportHeight) {
    // Mirrors the .mi-* positions in css/site.css (photos in the side margins).
    var width = Math.min(240, Math.max(120, viewportWidth * .14));
    var height = width * .75;
    // CSS `right:` is measured from the content edge, which excludes a classic scrollbar.
    var rightEdge = document.documentElement.clientWidth || viewportWidth;
    return [
      { x: viewportWidth * .04, y: viewportHeight * .13, w: width, h: height, r: -5 },
      { x: viewportWidth * .055, y: viewportHeight * .43, w: width, h: height, r: 3 },
      { x: rightEdge - width - viewportWidth * .06, y: viewportHeight * .58, w: width, h: height, r: -4 },
      { x: viewportWidth * .03, y: viewportHeight * .73, w: width, h: height, r: -3 },
      { x: rightEdge - width - viewportWidth * .04, y: viewportHeight * .22, w: width, h: height, r: 4 }
    ];
  }

  function updateMinistryFlight(viewportWidth, viewportHeight) {
    if (!flightLayer || !missionSection || !sundaySection || !flightTargets.length) {
      if (flightLayer) flightLayer.style.visibility = "hidden";
      return;
    }

    var scrollY = window.scrollY || window.pageYOffset;
    var missionTop = scrollY + missionSection.getBoundingClientRect().top;
    var rowTop = scrollY + flightTargets[0].parentNode.getBoundingClientRect().top;
    // The flight starts as the Sunday photo row rises past a third of the way up the screen
    // and ends as the mission section reaches the top, where its photos sit in the margins.
    var motionEnd = missionTop;
    var motionStart = Math.min(rowTop - viewportHeight * .3, motionEnd - viewportHeight * .4);
    var raw = clamp01((scrollY - motionStart) / (motionEnd - motionStart));
    var isInJourney = scrollY >= motionStart && scrollY < motionEnd;
    var ends = missionPhotoRects(viewportWidth, viewportHeight);

    flightLayer.style.visibility = isInJourney ? "visible" : "hidden";
    // The mission photos appear only once the flying copies have landed on their spots.
    missionImages.forEach(function (image) {
      image.style.visibility = isInJourney ? "hidden" : "visible";
    });

    flightImages.forEach(function (image, index) {
      var rowEl = flightTargets[index];
      if (!rowEl) {
        image.style.display = "none";
        return;
      }
      image.style.display = "";
      // The row photo is tilted, so take its size from layout and its centre from the box.
      // Each photo lifts off where the row sat on screen when the flight began, then glides,
      // rather than being dragged up off the screen with the row as the page scrolls.
      var box = rowEl.getBoundingClientRect();
      var width = rowEl.offsetWidth;
      var height = rowEl.offsetHeight;
      var from = {
        x: box.left + box.width / 2 - width / 2,
        y: box.top + box.height / 2 - height / 2 + Math.max(0, scrollY - motionStart),
        w: width,
        h: height,
        r: flightTilts[index] || 0
      };
      var to = ends[index];
      // Photos leave one after another and swell a little mid-flight, as if lifted off the page.
      var amount = ease((raw - index * .035) / (1 - 4 * .035));
      var lift = 1 + .1 * Math.sin(Math.PI * amount);
      var w = lerp(from.w, to.w, amount) * lift;
      var h = lerp(from.h, to.h, amount) * lift;
      var x = lerp(from.x + from.w / 2, to.x + to.w / 2, amount) - w / 2;
      var y = lerp(from.y + from.h / 2, to.y + to.h / 2, amount) - h / 2;

      image.style.left = x + "px";
      image.style.top = y + "px";
      image.style.width = w + "px";
      image.style.height = h + "px";
      image.style.opacity = "1";
      image.style.filter = "none";
      image.style.transform = "rotate(" + lerp(from.r, to.r, amount) + "deg)";
      image.style.borderRadius = lerp(20, 24, raw) + "px";
      // The row shows its own photos until they lift off, and stays empty once they have flown.
      rowEl.style.opacity = scrollY < motionStart ? "1" : "0";
    });
  }

  function animateEvents(el, p) {
    if (el.querySelector("[data-support-carousel]")) return;
    // The fan adapts to however many giving options are published (see scripts/build.py fan()).
    var posters = el.querySelectorAll(".event-poster");
    var count = posters.length;
    Array.prototype.forEach.call(posters, function (poster, index) {
      var offset = index - (count - 1) / 2;
      var s = {
        delay: index * .05,
        x: -offset * 14,
        startRotation: offset ? offset * 7.5 : 2,
        endRotation: offset * 4
      };
      var ep = ease((p - s.delay) / .58);
      var q = 1 - ep;
      var rotation = lerp(s.startRotation, s.endRotation, ep);
      poster.style.opacity = String(clamp01((p - s.delay) * 7));
      poster.style.transform = "translate3d(" + (s.x * q) + "vw," + (q * 62) + "vh,0) rotate(" + rotation + "deg) scale(" + (.78 + .22 * ep) + ")";
    });
  }

  function initGivingCarousel() {
    var carousel = document.querySelector("[data-support-carousel]");
    if (!carousel) return;
    var cards = Array.prototype.slice.call(carousel.querySelectorAll("[data-carousel-card]"));
    var previous = carousel.querySelector("[data-support-prev]");
    var next = carousel.querySelector("[data-support-next]");
    var dots = Array.prototype.slice.call(carousel.querySelectorAll("[data-support-dot]"));
    var status = carousel.querySelector("[data-support-status]");
    var current = 0;
    var touchStart = null;

    function shortestOffset(index) {
      var offset = index - current;
      var halfway = cards.length / 2;
      if (offset > halfway) offset -= cards.length;
      if (offset < -halfway) offset += cards.length;
      return offset;
    }

    function renderGivingCarousel() {
      cards.forEach(function (card, index) {
        var offset = shortestOffset(index);
        var distance = Math.abs(offset);
        var visible = distance <= 2;
        var selected = index === current;
        var heading = card.querySelector("h3");
        var title = heading ? heading.textContent.trim() : "Giving option";

        card.hidden = false;
        card.classList.toggle("is-carousel-visible", visible);
        card.classList.toggle("is-carousel-current", selected);
        card.setAttribute("aria-hidden", String(!selected));
        card.setAttribute("aria-roledescription", "slide");
        card.setAttribute("aria-label", title + ", " + (index + 1) + " of " + cards.length);
        card.style.setProperty("--slot-x", (offset * 82) + "%");
        card.style.setProperty("--slot-x-mobile", (offset * 72) + "%");
        card.style.setProperty("--slot-y", (distance === 2 ? 2.4 : distance * .8) + "rem");
        card.style.setProperty("--slot-tilt", (offset * 4) + "deg");
        card.style.setProperty("--slot-scale", String(1 - distance * .055));
        card.style.setProperty("--slot-z", String(10 - distance));
        Array.prototype.forEach.call(card.querySelectorAll("a, button"), function (control) {
          control.tabIndex = selected ? 0 : -1;
        });
      });

      dots.forEach(function (dot, index) {
        if (index === current) dot.setAttribute("aria-current", "true");
        else dot.removeAttribute("aria-current");
      });
      var currentHeading = cards[current].querySelector("h3");
      if (status) status.textContent = (currentHeading ? currentHeading.textContent.trim() : "Giving option") + ", " + (current + 1) + " of " + cards.length;
    }

    function goToGiving(index) {
      current = (index + cards.length) % cards.length;
      renderGivingCarousel();
    }

    function moveGiving(direction) {
      goToGiving(current + direction);
    }

    if (previous) previous.addEventListener("click", function () { moveGiving(-1); });
    if (next) next.addEventListener("click", function () { moveGiving(1); });
    dots.forEach(function (dot) {
      dot.addEventListener("click", function () { goToGiving(Number(dot.getAttribute("data-index"))); });
    });
    carousel.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        moveGiving(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        moveGiving(1);
      } else if (event.key === "Home") {
        event.preventDefault();
        goToGiving(0);
      } else if (event.key === "End") {
        event.preventDefault();
        goToGiving(cards.length - 1);
      }
    });
    carousel.addEventListener("touchstart", function (event) {
      var touch = event.changedTouches[0];
      touchStart = { x: touch.clientX, y: touch.clientY };
    }, { passive: true });
    carousel.addEventListener("touchend", function (event) {
      if (!touchStart) return;
      var touch = event.changedTouches[0];
      var dx = touch.clientX - touchStart.x;
      var dy = touch.clientY - touchStart.y;
      touchStart = null;
      if (Math.abs(dx) < 42 || Math.abs(dx) <= Math.abs(dy)) return;
      moveGiving(dx < 0 ? 1 : -1);
    }, { passive: true });

    carousel.setAttribute("aria-roledescription", "carousel");
    renderGivingCarousel();
  }

  function entryProgress(el, viewportHeight) {
    var rect = el.getBoundingClientRect();
    return clamp01((viewportHeight - rect.top) / (viewportHeight * .78));
  }

  function wordLightProgress(el, viewportHeight) {
    var heading = el.querySelector("h2");
    if (!heading) return 1;
    var rect = heading.getBoundingClientRect();
    var finishOffset = 100;
    return clamp01((viewportHeight - rect.top) / (rect.height + finishOffset));
  }

  function eventTriggerProgress(el, viewportHeight) {
    var intro = el.querySelector(".events-intro");
    var button = el.querySelector(".events-intro .btn");
    if (!intro || !button) return entryProgress(el, viewportHeight);
    var sectionTop = el.getBoundingClientRect().top;
    var buttonTop = button.getBoundingClientRect().top;
    var sectionEntry = clamp01((viewportHeight - sectionTop) / (viewportHeight * .72)) * .78;
    var buttonEntry = clamp01((viewportHeight - 150 - buttonTop) / (viewportHeight * .34));
    return Math.max(sectionEntry, buttonEntry);
  }

  function update() {
    ticking = false;
    var viewportHeight = window.innerHeight;

    if (!desktop.matches || reduce.matches) {
      scrubs.forEach(function (el) { el.style.setProperty("--p", 1); });
      missionWords.forEach(function (word) {
        word.style.removeProperty("--word-light");
        word.classList.add("is-lit");
      });
      if (flightLayer) flightLayer.style.visibility = "hidden";
      missionImages.forEach(function (image) { image.style.visibility = "visible"; });
      document.querySelectorAll(".mission-image, .flight-image, .sunday-photo, .event-poster").forEach(function (el) {
        el.style.opacity = "";
        el.style.transform = "";
      });
      return;
    }

    scrubs.forEach(function (el) {
      var p = progressFor(el, viewportHeight);
      if (el.hasAttribute("data-word-light")) {
        p = wordLightProgress(el, viewportHeight);
        el.style.setProperty("--p", p.toFixed(4));
        var wordPosition = p * missionWords.length;
        missionWords.forEach(function (word, index) {
          var wordProgress = clamp01(wordPosition - index);
          word.style.setProperty("--word-light", (.18 + .82 * wordProgress).toFixed(3));
          word.classList.toggle("is-lit", wordProgress >= 1);
        });
      }
      if (el.classList.contains("events-scroll")) {
        p = eventTriggerProgress(el, viewportHeight);
        el.style.setProperty("--p", p.toFixed(4));
        animateEvents(el, p);
      }
    });

    updateMinistryFlight(window.innerWidth, viewportHeight);
  }

  function requestUpdate() {
    if (!ticking) {
      ticking = true;
      window.requestAnimationFrame(update);
    }
  }

  window.addEventListener("scroll", requestUpdate, { passive: true });
  window.addEventListener("resize", requestUpdate);
  window.addEventListener("load", requestUpdate);
  window.addEventListener("pageshow", requestUpdate);
  if (desktop.addEventListener) desktop.addEventListener("change", requestUpdate);
  if (reduce.addEventListener) reduce.addEventListener("change", requestUpdate);
  initGivingCarousel();
  update();
  window.setTimeout(requestUpdate, 160);
})();

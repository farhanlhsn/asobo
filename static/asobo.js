/* Asobō — gerak dan interaksi progresif.
   Tanpa file ini (atau tanpa GSAP) semua fitur tetap jalan lewat tautan dan formulir biasa.
   Dengan prefers-reduced-motion: tidak ada animasi, tetapi pertukaran "Sedang dipakai" tetap tanpa muat ulang. */
(function () {
  "use strict";

  var root = document.documentElement;
  var gsap = window.gsap;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var motion = !!gsap && !reduce;
  var live = document.getElementById("pengumuman");

  if (!motion) root.classList.remove("deal");

  function focusable(el) {
    if (!el.hasAttribute("tabindex") && !/^(A|BUTTON|INPUT|SELECT|TEXTAREA)$/.test(el.tagName)) {
      el.setAttribute("tabindex", "-1");
    }
    return el;
  }

  function goTo(target) {
    focusable(target);
    /* Lompat langsung, tanpa gulir halus. Jarak atas diatur scroll-margin-top di CSS. */
    target.scrollIntoView({ block: "start" });
    target.focus({ preventScroll: true });
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented) return;
    var id = a.getAttribute("href").slice(1);
    var target = id && document.getElementById(id);
    if (!target) return;
    e.preventDefault();
    goTo(target);
  });

  function announce(msg) {
    if (!live) return;
    live.textContent = "";
    setTimeout(function () { live.textContent = msg; }, 60);
  }

  /* ---------- Dial angka: tombol −/+ di samping isian ---------- */
  function initDials(scope) {
    scope.querySelectorAll(".dial").forEach(function (dial) {
      var input = dial.querySelector("input");
      var min = Number(dial.dataset.min);
      var max = Number(dial.dataset.max);
      var step = Number(dial.dataset.step) || 1;
      var start = Number(dial.dataset.start);
      var label = dial.closest(".field").querySelector("label").firstChild.textContent.trim();

      dial.querySelectorAll(".dial-btn").forEach(function (btn) {
        btn.hidden = false;
        btn.addEventListener("click", function () {
          var dir = Number(btn.dataset.dir);
          var raw = input.value.trim();
          var v;
          if (!/^\d+$/.test(raw)) {
            v = start;
          } else {
            v = parseInt(raw, 10);
            v = dir > 0 ? Math.floor(v / step) * step + step : Math.ceil(v / step) * step - step;
          }
          v = Math.min(max, Math.max(min, v));
          input.value = String(v);
          input.dispatchEvent(new Event("input", { bubbles: true }));
          announce(label + " " + v);
          if (motion) {
            gsap.fromTo(input, { y: dir > 0 ? 6 : -6, opacity: 0.4 },
              { y: 0, opacity: 1, duration: 0.28, ease: "power3.out", clearProps: "transform,opacity" });
          }
        });
      });
    });
  }
  initDials(document);

  /* ---------- Membagikan kartu dan memberi cap ---------- */
  function inView(el) {
    var r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < window.innerHeight;
  }

  var DEAL_FROM = {
    opacity: 0, x: 36, y: -64,
    rotation: function (i) { return 8 - (i % 3) * 4; }
  };
  var DEAL_TO = {
    opacity: 1, x: 0, y: 0, rotation: 0,
    duration: 0.6, ease: "power3.out", stagger: 0.07,
    clearProps: "opacity,transform"
  };

  function stampWhenSeen(stamps) {
    if (!stamps.length) return;
    var first = true;
    var io = new IntersectionObserver(function (entries) {
      var hit = entries.filter(function (en) { return en.isIntersecting; }).map(function (en) { return en.target; });
      if (!hit.length) return;
      hit.forEach(function (el) { io.unobserve(el); });
      gsap.to(hit, {
        opacity: 1, scale: 1, rotation: 0,
        duration: 0.42, ease: "back.out(2.4)", stagger: 0.13,
        delay: first ? 0.3 : 0,
        clearProps: "opacity,transform"
      });
      first = false;
    }, { rootMargin: "0px 0px -10% 0px" });
    stamps.forEach(function (s) { io.observe(s); });
  }

  if (motion && root.classList.contains("deal")) {
    var cards = Array.prototype.filter.call(document.querySelectorAll(".cards > .card"), inView);
    var stamps = Array.prototype.slice.call(document.querySelectorAll(".stamp"));
    var dealt = Array.prototype.slice.call(document.querySelectorAll(".dealt > li"));

    /* Opacity, bukan visibility: isi tetap terbaca pembaca layar selama animasi. */
    gsap.set(cards, DEAL_FROM);
    gsap.set(stamps, { opacity: 0, scale: 1.7, rotation: -14 });
    gsap.set(dealt, { opacity: 0, x: -28 });
    root.classList.remove("deal");

    gsap.to(cards, Object.assign({ delay: 0.05 }, DEAL_TO));
    gsap.to(dealt, { opacity: 1, x: 0, duration: 0.45, ease: "power3.out", stagger: 0.08, delay: 0.15, clearProps: "opacity,transform" });
    stampWhenSeen(stamps);
  }

  /* ---------- "Sedang dipakai" / Batalkan / Tampilkan semua tanpa muat ulang ---------- */
  var busy = false;
  var pushed = false;

  function tiltOf(el) {
    var v = parseFloat(getComputedStyle(el).rotate);
    return isNaN(v) ? 0 : v;
  }

  function cardsIn(scope) {
    return Array.prototype.slice.call(scope.querySelectorAll(".cards > .card"));
  }

  function swap(link) {
    var kind = link.dataset.swap;
    var title = link.dataset.title || "";
    var url = link.href;
    var layout = document.querySelector(".search-layout");
    if (!layout) { location.href = url; return; }

    busy = true;
    var oldCards = cardsIn(layout);
    var before = {};
    oldCards.forEach(function (c) {
      before[c.dataset.id] = { rect: c.getBoundingClientRect(), tilt: tiltOf(c) };
    });
    var hadBar = !!layout.querySelector(".used-bar");
    var leaving = kind === "pakai" ? link.closest(".card") : null;
    var leavingIndex = leaving ? oldCards.indexOf(leaving) : -1;

    var request = fetch(url, { headers: { Accept: "text/html" }, credentials: "same-origin" })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.text();
      });

    var exit = leaving && motion
      ? gsap.to(leaving, { x: "115%", y: -10, rotation: 16, opacity: 0, duration: 0.34, ease: "power2.in" }).then(function () {})
      : Promise.resolve();

    Promise.all([request, exit]).then(function (res) {
      var doc = new DOMParser().parseFromString(res[0], "text/html");
      var next = doc.querySelector(".search-layout");
      if (!next) throw new Error("tanpa .search-layout");
      next = document.importNode(next, true);
      layout.replaceWith(next);
      document.title = doc.title;
      history.pushState({ asobo: 1 }, "", url);
      pushed = true;
      initDials(next);

      var newCards = cardsIn(next);
      var fresh = [];
      if (motion) {
        newCards.forEach(function (c) {
          var old = before[c.dataset.id];
          if (!old) { fresh.push(c); return; }
          var now = c.getBoundingClientRect();
          var dx = old.rect.left - now.left;
          var dy = old.rect.top - now.top;
          var dr = old.tilt - tiltOf(c);
          if (dx || dy || dr) {
            gsap.fromTo(c, { x: dx, y: dy, rotation: dr },
              { x: 0, y: 0, rotation: 0, duration: 0.55, ease: "power3.out", clearProps: "transform" });
          }
        });
        fresh = fresh.filter(inView);
        if (fresh.length) gsap.fromTo(fresh, DEAL_FROM, Object.assign({ delay: 0.12 }, DEAL_TO));
        var bar = next.querySelector(".used-bar");
        if (bar && !hadBar) gsap.from(bar, { opacity: 0, y: -10, duration: 0.35, ease: "power2.out", clearProps: "opacity,transform" });
      }

      var heading = next.querySelector("#judul-hasil");
      var count = heading ? heading.textContent.trim() + "." : "";
      var focusTarget = heading;
      var msg;
      if (kind === "pakai") {
        msg = title + " disembunyikan karena sedang dipakai. Batalkan ada di atas daftar. " + count;
        if (newCards.length) {
          var pick = newCards[Math.min(Math.max(leavingIndex, 0), newCards.length - 1)];
          focusTarget = pick.querySelector(".card-title a") || heading;
        }
      } else if (kind === "batal") {
        msg = title + " ditampilkan lagi. " + count;
      } else {
        msg = "Semua permainan ditampilkan lagi. " + count;
      }
      if (focusTarget) focusTarget.focus({ preventScroll: true });
      announce(msg);
    }).catch(function () {
      location.href = url;
    }).then(function () {
      busy = false;
    });
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[data-swap]");
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (!busy) swap(a);
  });

  window.addEventListener("popstate", function (e) {
    if (pushed || (e.state && e.state.asobo)) location.reload();
  });
})();

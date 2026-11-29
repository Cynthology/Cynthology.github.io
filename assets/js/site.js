// Cynthology website: mobile menu, screenshot tabs, copy button, reveal on scroll. No dependencies.
(function () {
  var btn = document.querySelector(".menu-btn"), nav = document.getElementById("nav");
  if (btn && nav) {
    btn.addEventListener("click", function () { var o = nav.classList.toggle("open"); btn.setAttribute("aria-expanded", o); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); } });
  }
  var img = document.getElementById("tour-img"), cap = document.getElementById("tour-cap");
  var tabs = document.querySelectorAll(".tab[data-shot]");
  tabs.forEach(function (t) {
    var pre = new Image(); pre.src = "/assets/img/" + t.dataset.shot + "-960.webp";   // (warm the cache)
    t.addEventListener("click", function () {
      tabs.forEach(function (x) { x.setAttribute("aria-selected", x === t ? "true" : "false"); });
      var s = t.dataset.shot;
      img.srcset = "/assets/img/" + s + "-960.webp 960w, /assets/img/" + s + "-1600.webp 1600w";
      img.src = "/assets/img/" + s + "-1600.webp";
      img.alt = t.textContent + " in Cynthology";
      cap.textContent = t.dataset.cap;
    });
  });
  document.querySelectorAll(".copy[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var label = b.querySelector("span");
      var done = function () { label.textContent = "Copied"; setTimeout(function () { label.textContent = "Copy"; }, 1600); };
      if (navigator.clipboard) navigator.clipboard.writeText(b.dataset.copy).then(done, done); else done();
    });
  });
  var els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else els.forEach(function (el) { el.classList.add("in"); });
})();

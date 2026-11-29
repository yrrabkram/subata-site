// A starry sky behind the page: it drifts at a quarter of the scroll speed (a CSS scroll-driven animation,
// see .stars in style.css), and a few of its stars twinkle. This only sets it up and resizes it.
(function () {
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var SPEED = 0.25, PER_SCREEN = 14;
  var sky = document.createElement("div"), stars = document.createElement("div");
  sky.className = "sky"; stars.className = "stars";
  sky.appendChild(stars);
  document.body.prepend(sky);
  document.documentElement.classList.add("has-sky");

  var lastW = 0, lastH = 0;
  function layout() {
    var w = innerWidth, page = document.documentElement.scrollHeight, h = innerHeight;
    var drift = Math.round(Math.max(0, page - h) * SPEED);
    stars.style.setProperty("--drift", drift + "px");
    // twinkles only need placing again when the size changes a lot (not when Safari's toolbar slides)
    if (Math.abs(w - lastW) < 2 && Math.abs(page - lastH) < 200) return;
    lastW = w; lastH = page;
    stars.textContent = "";
    var tall = h * 1.2 + drift;
    var n = Math.round(PER_SCREEN * tall / h * Math.min(1.6, w / 900 + 0.4));
    for (var i = 0; i < n; i++) {
      var s = document.createElement("i"), size = 1.6 + Math.random() * 1.6;
      s.style.cssText = "left:" + (Math.random() * w).toFixed(0) + "px;top:" + (Math.random() * tall).toFixed(0) + "px;" +
        "width:" + size.toFixed(1) + "px;height:" + size.toFixed(1) + "px;" +
        "animation-duration:" + (0.05 + Math.random() * 0.3).toFixed(2) + "s;animation-delay:-" + (Math.random() * 0.35).toFixed(2) + "s";
      stars.appendChild(s);
    }
  }
  var timer;
  addEventListener("resize", function () { clearTimeout(timer); timer = setTimeout(layout, 200); });
  addEventListener("load", layout);
  layout();
})();

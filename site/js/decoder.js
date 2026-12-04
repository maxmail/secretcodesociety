// Secret Code Society on-page decoder.
// A wheel the Code Keeper turns and reads (it never decodes for them), in a
// panel that slides up from a floating "Decoder" button. On phones the video
// player shrinks to the top of the screen while the panel is open, so the
// paused code card stays in view.
(function () {
  var NS = "http://www.w3.org/2000/svg", SEG = 360 / 26, C = 160;

  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }

  function ring(group, items, r, dy) {
    items.forEach(function (t, i) {
      var a = i * SEG, rad = (a - 90) * Math.PI / 180;
      var x = C + r * Math.cos(rad), y = C + r * Math.sin(rad);
      var tx = el("text", { x: x, y: y + dy, transform: "rotate(" + a + " " + x + " " + y + ")" }, group);
      tx.textContent = t;
    });
  }

  function buildWheel(box) {
    var svg = el("svg", { viewBox: "0 0 320 320", role: "img", "aria-label": "Decoder wheel. Outer ring A to Z, inner ring numbers 1 to 26." }, box);
    el("circle", { cx: C, cy: C, r: 156, fill: "#d4a63a" }, svg);
    el("circle", { cx: C, cy: C, r: 148, fill: "#f7eed6", stroke: "#141210", "stroke-width": 1.5 }, svg);
    var letters = el("g", { "font-family": "Montserrat, sans-serif", "font-weight": 800, "font-size": 21, fill: "#141210", "text-anchor": "middle" }, svg);
    el("circle", { cx: C, cy: C, r: 118, fill: "#d4a63a", stroke: "#141210", "stroke-width": 1.5 }, svg);
    var dial = el("g", { "class": "dial" }, svg);
    el("circle", { cx: C, cy: C, r: 114, fill: "#fffaf0" }, dial);
    var nums = el("g", { "font-family": "Montserrat, sans-serif", "font-weight": 800, "font-size": 17, fill: "#141210", "text-anchor": "middle" }, dial);
    el("circle", { cx: C, cy: C, r: 82, fill: "none", stroke: "#141210", "stroke-width": 1 }, dial);
    el("circle", { cx: C, cy: C, r: 60, fill: "#141210" }, svg);
    var t1 = el("text", { x: C, y: 153, "text-anchor": "middle", "font-family": "Anton, Impact, sans-serif", "font-size": 17, fill: "#f2e6c9" }, svg);
    t1.textContent = "SECRET CODE";
    var t2 = el("text", { x: C, y: 175, "text-anchor": "middle", "font-family": "Anton, Impact, sans-serif", "font-size": 17, fill: "#d4a63a" }, svg);
    t2.textContent = "SOCIETY";
    el("path", { d: "M160 2 l-7 0 l7 12 l7 -12 z", fill: "#b3261e" }, svg);
    var L = [], N = [];
    for (var i = 0; i < 26; i++) { L.push(String.fromCharCode(65 + i)); N.push(String(i + 1)); }
    ring(letters, L, 133, 7);
    ring(nums, N, 99, 6);
    return dial;
  }

  var panel = document.getElementById("decoder-panel");
  var toggle = document.getElementById("decoder-toggle");
  if (!panel || !toggle) return;

  var dial = buildWheel(panel.querySelector(".dwheel"));
  var keyval = panel.querySelector(".keyval");
  var key = 1, turns = 0;
  function turn(d) {
    key = ((key - 1 + d) % 26 + 26) % 26 + 1;
    turns += d;
    dial.style.transform = "rotate(" + (-turns * SEG) + "deg)";
    keyval.textContent = "A = " + key;
  }
  panel.querySelector(".minus").addEventListener("click", function () { turn(-1); });
  panel.querySelector(".plus").addEventListener("click", function () { turn(1); });

  var closeBtn = panel.querySelector(".dclose");
  function open() {
    panel.hidden = false;
    document.body.classList.add("decoder-open");
    toggle.setAttribute("aria-expanded", "true");
    closeBtn.focus({ preventScroll: true });
  }
  function close() {
    panel.hidden = true;
    document.body.classList.remove("decoder-open");
    toggle.setAttribute("aria-expanded", "false");
    toggle.focus({ preventScroll: true });
  }
  toggle.addEventListener("click", function () { panel.hidden ? open() : close(); });
  closeBtn.addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) close(); });
})();

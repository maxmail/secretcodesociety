// Secret Code Society mission player.
// Shows a thumbnail first and loads YouTube only when the Code Keeper taps
// play (keeps the page fast on phones). Uses YouTube's privacy-enhanced
// domain, and suggests only this channel's videos at the end.
(function () {
  var player = document.getElementById("player");
  if (!player) return;
  var screen = document.getElementById("screen");
  var now = document.getElementById("nowplaying");
  var openyt = document.getElementById("openyt");
  var next = document.getElementById("nextfile");
  var poster = document.getElementById("poster");
  var list = player.getAttribute("data-playlist");
  var links = Array.prototype.slice.call(document.querySelectorAll(".files a[data-vid]"));
  var selects = document.querySelectorAll("form[data-check] select");
  var current = 0;

  function solvedList() {
    try { return JSON.parse(localStorage.getItem("scs:solved:" + location.pathname.replace(/\/+$/, "/")) || "[]"); }
    catch (e) { return []; }
  }

  function mark(i) {
    links.forEach(function (a, j) {
      a.parentNode.classList.toggle("playing", j === i);
      if (j === i) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    var a = links[i];
    now.textContent = a.getAttribute("data-title");
    openyt.href = "https://www.youtube.com/watch?v=" + a.getAttribute("data-vid") + "&list=" + list;
    next.hidden = i >= links.length - 1;
    selects.forEach(function (sel) { if (sel.options[i]) sel.selectedIndex = i; }); // checkers follow the file being watched
  }

  function cue(i) {
    // show the thumbnail for a file without loading YouTube yet
    current = i;
    var facade = document.getElementById("facade");
    if (facade && poster) {
      poster.src = "https://i.ytimg.com/vi/" + links[i].getAttribute("data-vid") + "/hqdefault.jpg";
      facade.setAttribute("aria-label", "Play " + links[i].getAttribute("data-title"));
    }
    mark(i);
  }

  function play(i) {
    current = i;
    var vid = links[i].getAttribute("data-vid");
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + vid + "?autoplay=1&rel=0&playsinline=1&modestbranding=1";
    f.title = links[i].getAttribute("data-title");
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.setAttribute("allowfullscreen", "");
    f.setAttribute("referrerpolicy", "strict-origin-when-cross-origin");
    screen.innerHTML = "";
    screen.appendChild(f);
    mark(i);
  }

  document.querySelectorAll("a[data-vid]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      play(+a.getAttribute("data-i"));
      var inList = a.closest(".files");
      if (!inList || window.innerWidth < 860) player.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });
  screen.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("#facade")) play(current);
  });
  next.addEventListener("click", function () {
    if (current < links.length - 1) play(current + 1);
  });

  // start on the first file this Code Keeper hasn't solved yet
  var solved = solvedList(), start = 0;
  for (var i = 0; i < links.length; i++) {
    if (solved.indexOf(links[i].closest("[data-h]").getAttribute("data-h")) === -1) { start = i; break; }
    if (i === links.length - 1) start = 0;
  }
  cue(start);
})();

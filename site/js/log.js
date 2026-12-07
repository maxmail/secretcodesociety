// My Code Keeper Log: reads the progress each mission page saved on this device.
(function () {
  var data = JSON.parse(document.getElementById("logdata").textContent);
  function read(key, dflt) {
    try { return JSON.parse(localStorage.getItem(key) || dflt); } catch (e) { return JSON.parse(dflt); }
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  // name (kept on this device, printed on the log)
  var nameIn = document.getElementById("kname");
  try { nameIn.value = localStorage.getItem("scs:name") || ""; } catch (e) {}
  nameIn.addEventListener("input", function () { try { localStorage.setItem("scs:name", nameIn.value); } catch (e) {} });
  document.getElementById("pdate").textContent = new Date().toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" });
  document.getElementById("printlog").addEventListener("click", function () { window.print(); });

  // oath
  var k = data.keepers;
  var ks = read("scs:solved:" + k.path, "[]");
  var kdone = k.files.filter(function (x) { return ks.indexOf(x) !== -1; }).length;
  var sworn = ks.indexOf(k.final) !== -1;
  document.getElementById("log-oath").innerHTML =
    '<span class="n">The Code Keeper\'s Oath</span>' +
    (sworn
      ? '<h3>&#10003; Oath affirmed</h3><p class="oath">&ldquo;I will look closely, think carefully, and never let the world forget.&rdquo;</p>' +
        '<a class="btn btn-ghost dark" href="/downloads/code-keeper-id-cards.pdf" download>Print your Code Keeper ID card</a>'
      : '<h3>Not taken yet</h3><p>' + kdone + ' of 3 oath words decoded. <a href="/keepers/#oath">Watch the Keeper Files and take the oath</a>.</p>');
  document.getElementById("log-oath").classList.toggle("done", sworn);

  // missions
  var box = document.getElementById("log-missions");
  var closedCount = 0;
  box.innerHTML = data.missions.map(function (m) {
    var solved = read("scs:solved:" + m.path, "[]");
    var words = read("scs:words:" + m.path, "{}");
    var done = m.files.filter(function (x) { return solved.indexOf(x) !== -1; }).length;
    var closed = solved.indexOf(m.final) !== -1;
    if (closed) closedCount++;
    var status = closed ? "&#10003; Case closed" : done === 0 ? "Not started" : done + " of " + m.files.length + " clues decoded";
    var rows = m.files.map(function (x, i) {
      var ok = solved.indexOf(x) !== -1;
      return '<li class="' + (ok ? "ok" : "") + '"><span>' + m.label + " " + String(i + 1).padStart(2, "0") + ": " + esc(m.titles[i]) + "</span>" +
        "<b>" + (ok ? esc(words[x] || "Decoded") : "&mdash;") + "</b></li>";
    }).join("");
    return '<article class="logcard' + (closed ? " done" : "") + '">' +
      '<span class="n">Mission ' + m.no + " &middot; " + esc(m.series) + "</span>" +
      "<h3>" + esc(m.name) + "</h3>" +
      '<p class="mstatus">' + status + "</p>" +
      '<ol class="loglist">' + rows + "</ol>" +
      '<div class="logactions">' +
      (closed ? '<a class="btn btn-primary" href="' + m.cert + '" download>Print certificate</a>' : "") +
      '<a class="btn btn-ghost dark" href="' + m.path + '">' + (done ? "Keep going" : "Start mission") + "</a></div>" +
      "</article>";
  }).join("");
  if (closedCount) {
    box.insertAdjacentHTML("afterbegin", '<p class="logsum">Missions completed: <b>' + closedCount + " of " + data.missions.length + "</b></p>");
  }
})();

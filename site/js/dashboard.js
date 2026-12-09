(function () {
  "use strict";
  var h = DS.h, D = window.DATA, M = D.meta;

  document.getElementById("warn").textContent =
    "most contacts are unverified (" + M.personal + " of " + M.contacts + " are Gmail or Yahoo addresses). Check each one on the college website or by phone first.";

  function stat(num, lbl) { return h("div", { class: "card stat" }, h("div", { class: "num", text: String(num) }), h("div", { class: "lbl", text: lbl })); }
  var calls = loadCalls();
  var called = Object.keys(calls).filter(function (k) { return calls[k].status && calls[k].status !== "Not called"; }).length;
  var stats = document.getElementById("stats");
  [[M.contacts, "email addresses"], [M.institutions, "institutions with email"], [M.drafts, "tailored email drafts"],
   [M.calls, "colleges on the call sheet"], [M.callsWithPhone, "call-sheet colleges with a phone"], [called, "calls logged"]]
    .forEach(function (s) { stats.appendChild(stat(s[0], s[1])); });

  function loadCalls() {
    try { return JSON.parse(localStorage.getItem("ds-calls") || "{}") || {}; } catch (e) { return {}; }
  }

  function bars(id, counts) {
    var box = document.getElementById(id);
    var entries = Object.keys(counts).map(function (k) { return [k, counts[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
    var max = Math.max.apply(null, entries.map(function (e) { return e[1]; }).concat([1]));
    entries.forEach(function (e) {
      var fill = h("span", { class: "fill" });
      fill.style.setProperty("--pct", String(Math.round((e[1] / max) * 100)));
      box.appendChild(h("div", { class: "bar" }, h("span", { text: e[0] }), h("span", { class: "track" }, fill), h("span", { class: "val", text: String(e[1]) })));
    });
  }
  function tally(list, fn) { var o = {}; list.forEach(function (x) { var k = fn(x); o[k] = (o[k] || 0) + 1; }); return o; }

  bars("by-city", tally(D.contacts, function (c) { return c.city; }));
  bars("by-seg", tally(D.contacts, function (c) { return c.segment; }));
  bars("by-conf", tally(D.contacts, function (c) { return c.confidence; }));
  var cc = tally(D.calls, function (c) { var s = calls[c.id]; return s && s.status ? s.status : "Not called"; });
  bars("by-call", cc);
})();

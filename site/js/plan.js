(function () {
  "use strict";
  var h = DS.h, P = window.PLAN;
  var $ = function (id) { return document.getElementById(id); };
  var KEY = "ds-send";
  var store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { store = {}; }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { DS.toast("Could not save in this browser"); } }
  function rec(id) { return store[id] || { status: "Not sent", sent: "", notes: "" }; }
  function today() { return new Date().toISOString().slice(0, 10); }
  function status(id) { return rec(id).status; }
  function sentOrBeyond(id) { return status(id) !== "Not sent"; }
  function dayName(iso) {
    return new Date(iso + "T00:00:00").toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
  }
  function badge(id) {
    var s = status(id), cls = "badge" + (s === "Not sent" ? " unverified" : s === "Bounced" || s === "Not interested" || s === "Replied NO" ? " low" : " high");
    return h("span", { class: cls, text: s });
  }

  function markDay(day) {
    var pending = day.colleges.filter(function (c) { return c.id && status(c.id) === "Not sent"; });
    if (!pending.length) return DS.toast("All of day " + day.n + " is already marked");
    if (!window.confirm("Mark " + pending.length + " colleges as Sent today? Do this only after you have pressed Send on them.")) return;
    pending.forEach(function (c) { var r = rec(c.id); r.status = "Sent"; r.sent = today(); store[c.id] = r; });
    persist(); render(); DS.toast("Day " + day.n + " marked as sent");
  }

  function dayCard(day, current) {
    var done = day.colleges.filter(function (c) { return sentOrBeyond(c.id); }).length;
    var mark = h("button", { class: "btn small", type: "button", text: "Mark day as sent" });
    mark.addEventListener("click", function () { markDay(day); });
    var ol = h("ol", { class: "plan-list" });
    day.colleges.forEach(function (c) {
      ol.appendChild(h("li", {}, h("span", { text: c.name }), " ",
        h("span", { class: "meta", text: c.city + ", " + c.type }), " ", badge(c.id)));
    });
    var box = h("details", { class: "card mb" },
      h("summary", {}, "Day " + day.n + ": " + dayName(day.date) + " (" + done + " of " + day.colleges.length + " sent)" + (current ? " (next up)" : "")),
      h("div", { class: "actions" }, mark),
      ol);
    if (current) box.open = true;
    return box;
  }

  function render() {
    var days = P.days, total = 0, done = 0, current = null;
    days.forEach(function (d) {
      total += d.colleges.length;
      var n = d.colleges.filter(function (c) { return sentOrBeyond(c.id); }).length;
      done += n;
      if (!current && n < d.colleges.length) current = d;
    });
    var list = $("list");
    list.textContent = "";
    days.forEach(function (d) { list.appendChild(dayCard(d, d === current)); });
    $("count").textContent = done + " of " + total + " sent, " + days.length + " days";

    var f = P.followup, fu = $("followup");
    fu.textContent = "";
    var waiting = f.colleges.filter(function (c) { return status(c.id) === "Sent"; });
    var fol = h("ol", { class: "plan-list" });
    f.colleges.forEach(function (c) { fol.appendChild(h("li", {}, h("span", { text: c.name }), " ", badge(c.id))); });
    fu.appendChild(h("details", { class: "card mb" },
      h("summary", {}, "Follow-up on " + dayName(f.date) + ": the " + f.colleges.length + " Kanpur colleges mailed on 14 Dec"),
      h("p", { class: "meta", text: "Mark a reply in the Tracker. Only colleges with no reply get the follow-up. Send the proposal to those who replied." }),
      fol));
  }

  $("export").addEventListener("click", function () {
    var rows = [["Day", "Date", "No", "College", "City", "College type", "Status", "Date sent"]];
    P.days.forEach(function (d) {
      d.colleges.forEach(function (c, i) {
        var r = rec(c.id);
        rows.push([d.n, d.date, i + 1, c.name, c.city, c.type, r.status, r.sent]);
      });
    });
    DS.downloadCSV("deepsetu-send-plan.csv", rows);
  });
  $("backup").addEventListener("click", DS.backup);
  $("restore").addEventListener("click", DS.restore);
  render();
})();

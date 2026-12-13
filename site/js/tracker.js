(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var KEY = "ds-send";
  var STATUSES = ["Not sent", "Sent", "Followed up", "Replied", "Meeting set", "Not interested", "Replied NO", "Bounced"];
  var q = $("q"), fCity = $("f-city"), fStatus = $("f-status"), fSeg = $("f-seg"), fTop = $("f-top"), fDue = $("f-due"), list = $("list");

  var store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { store = {}; }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { DS.toast("Could not save in this browser"); } }
  function rec(id) { return store[id] || { status: "Not sent", sent: "", notes: "" }; }
  function set(id, key, value) { var r = rec(id); r[key] = value; store[id] = r; persist(); }

  function today() { return new Date().toISOString().slice(0, 10); }
  function due(r) {
    if (r.status !== "Sent" || !r.sent) return false;
    return (Date.parse(today()) - Date.parse(r.sent)) >= 7 * 864e5;
  }

  DS.fillSelect(fCity, DS.uniq(D.drafts.map(function (d) { return d.city; })), "All cities");
  DS.fillSelect(fStatus, STATUSES, "All statuses");
  DS.fillSelect(fSeg, DS.uniq(D.drafts.map(function (d) { return d.segment; })), "All types");
  var ordered = D.drafts.slice().sort(function (a, b) { return a.city.localeCompare(b.city) || a.rank - b.rank; });

  function card(d) {
    var r = rec(d.id);
    var sel = h("select", {});
    STATUSES.forEach(function (s) { sel.appendChild(h("option", { value: s, text: s })); });
    sel.value = r.status;
    var date = h("input", { type: "date" });
    date.value = r.sent;
    var notes = h("input", { type: "text", autocomplete: "off" });
    notes.value = r.notes;
    sel.addEventListener("change", function () {
      set(d.id, "status", sel.value);
      if (sel.value === "Sent" && !date.value) { date.value = today(); set(d.id, "sent", date.value); }
    });
    date.addEventListener("change", function () { set(d.id, "sent", date.value); });
    notes.addEventListener("input", function () { set(d.id, "notes", notes.value); });

    function button(text, value, done) {
      var b = h("button", { class: "btn small", type: "button", text: text });
      b.addEventListener("click", function () { DS.copy(value, b, done); });
      return b;
    }
    return h("article", { class: "card call" },
      h("div", { class: "call-top" },
        h("h2", { text: d.city + " #" + d.rank + ": " + d.institution }),
        h("div", { class: "actions" },
          due(r) ? h("span", { class: "badge personal", text: "Follow-up due" }) : null,
          button("Copy emails", d.to.join(", "), "Copied recipients"),
          button("Copy email", "Subject: " + d.subject + "\n\n" + d.body, "Copied email"),
          button("Copy follow-up", DS.fill(D.templates.followup, d.name), "Copied follow-up"))),
      h("p", { class: "meta", text: d.why + " | " + d.to.join(", ") }),
      h("div", { class: "call-form" },
        h("label", { class: "field" }, "Status", sel),
        h("label", { class: "field" }, "Date sent", date),
        h("label", { class: "field wide" }, "Notes", notes)));
  }

  function match(d) {
    var r = rec(d.id), t = q.value.trim().toLowerCase();
    if (t && d.institution.toLowerCase().indexOf(t) === -1) return false;
    if (fCity.value && d.city !== fCity.value) return false;
    if (fStatus.value && r.status !== fStatus.value) return false;
    if (fSeg.value && d.segment !== fSeg.value) return false;
    // Picking a type shows all of its colleges, not only those in a city's top 20.
    if (fTop.checked && d.rank > 20 && !t && !fSeg.value) return false;
    if (fDue.checked && !due(r)) return false;
    return true;
  }

  // Long lists render in chunks so the page stays responsive.
  var shown = [], pos = 0, CHUNK = 30, more = h("button", { class: "btn", type: "button", text: "Show more" });
  function chunk() {
    if (more.parentNode) list.removeChild(more);
    var end = Math.min(pos + CHUNK, shown.length);
    for (; pos < end; pos++) list.appendChild(card(shown[pos]));
    if (pos < shown.length) list.appendChild(more);
  }
  more.addEventListener("click", chunk);
  function render() {
    shown = ordered.filter(match);
    list.textContent = "";
    pos = 0;
    if (!shown.length) list.appendChild(h("div", { class: "card empty", text: "No colleges match these filters." }));
    else chunk();
    $("count").textContent = shown.length + " of " + D.drafts.length + " colleges";
  }

  [fCity, fSeg, fStatus, fTop, fDue].forEach(function (c) { c.addEventListener("change", render); });
  q.addEventListener("input", DS.debounce(render, 150));
  // Each row carries the email marks and whatever the call sheet holds for the same college.
  function exportRows(rows, name) {
    var head = ["City", "Rank", "College", "College type", "Emails", "Phone", "Email status", "Date sent", "Days since sent",
      "Follow-up date", "Follow-up due", "Notes", "Call status", "Call date", "Spoke to", "Designation",
      "Official email given", "Call follow-up date", "Call notes", "Email subject", "Email message", "Why in this order", "Exported on"];
    var calls = {}, saved = {};
    D.calls.forEach(function (c) { calls[c.college] = c; });
    try { saved = JSON.parse(localStorage.getItem("ds-calls") || "{}") || {}; } catch (e) { saved = {}; }
    DS.downloadCSV(name, [head].concat(rows.map(function (d) {
      var r = rec(d.id), c = calls[d.name] || calls[d.institution] || {}, k = saved[c.id] || {};
      return [d.city, d.rank, d.name, d.segment, d.to.join(", "), c.phone || "", r.status, r.sent,
        DS.daysSince(r.sent), DS.addDays(r.sent, 7), due(r) ? "Yes" : "", r.notes,
        k.status || "Not called", k.date || "", k.spoke || "", k.role || "", k.email || "", k.follow || "", k.notes || "",
        d.subject, d.body, d.why, today()];
    })));
  }
  $("export").addEventListener("click", function () {
    if (!shown.length) return DS.toast("Nothing to export");
    exportRows(shown, DS.fileName("deepsetu-send-tracker", [q.value, fCity.value, fSeg.value, fStatus.value, fDue.checked ? "due" : ""]));
  });
  $("export-all").addEventListener("click", function () { exportRows(ordered, "deepsetu-send-tracker.csv"); });
  $("backup").addEventListener("click", DS.backup);
  $("restore").addEventListener("click", DS.restore);
  $("clear").addEventListener("click", function () {
    if (!window.confirm("Delete all saved send marks in this browser? Export first if you want a copy.")) return;
    store = {}; persist(); render(); DS.toast("Marks cleared");
  });
  render();
})();

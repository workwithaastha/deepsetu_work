(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var KEY = "ds-calls";
  var STATUSES = ["Not called", "No answer", "Call back later", "Spoke: interested", "Spoke: not interested", "Wrong number", "Email received"];
  var q = $("q"), fSeg = $("f-seg"), fDist = $("f-dist"), fStatus = $("f-status"), fPhone = $("f-phone"), fDue = $("f-due");
  var list = $("list");

  var store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { store = {}; }
  function persist() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { DS.toast("Could not save notes in this browser"); } }
  function rec(id) { return store[id] || (store[id] = { status: "Not called", date: "", spoke: "", role: "", email: "", next: "", follow: "", notes: "" }); }

  DS.fillSelect(fSeg, DS.uniq(D.calls.map(function (c) { return c.segment; })), "All types");
  DS.fillSelect(fDist, DS.uniq(D.calls.map(function (c) { return c.district; })), "All districts");
  DS.fillSelect(fStatus, STATUSES, "All statuses");

  // Script depends on college type; show the first one for the selected type, else a generic one.
  var scripts = {};
  D.calls.forEach(function (c) { if (!scripts[c.segment]) scripts[c.segment] = c.script; });
  function currentScript() { return (fSeg.value && scripts[fSeg.value]) || scripts["General / arts-science-commerce"] || D.calls[0].script; }
  function showScript() { $("script-box").textContent = currentScript(); }

  function field(label, input) { return h("label", { class: "field" }, label, input); }
  function bind(el, id, key) {
    el.addEventListener("input", function () { rec(id)[key] = el.value; persist(); });
    el.addEventListener("change", function () { rec(id)[key] = el.value; persist(); });
    return el;
  }

  function card(c) {
    var r = rec(c.id);
    var sel = h("select", {});
    STATUSES.forEach(function (s) { sel.appendChild(h("option", { value: s, text: s })); });
    sel.value = r.status;
    bind(sel, c.id, "status");
    var phoneBtn = c.phone ? h("button", { class: "btn small", type: "button", text: "Copy phone" }) : null;
    if (phoneBtn) phoneBtn.addEventListener("click", function () { DS.copy(c.phone, phoneBtn, "Copied " + c.phone); });
    var notes = h("textarea", { rows: "2" });
    notes.value = r.notes;
    var scriptBtn = h("button", { class: "btn small", type: "button", text: "Copy script" });
    scriptBtn.addEventListener("click", function () { DS.copy(c.script, scriptBtn, "Copied script"); });
    var nameBtn = h("button", { class: "btn small", type: "button", text: "Copy name" });
    nameBtn.addEventListener("click", function () { DS.copy(c.college, nameBtn, "Copied college name"); });

    return h("article", { class: "card call" },
      h("div", { class: "call-top" },
        h("h2", { text: c.priority + ". " + c.college }),
        h("div", { class: "actions" }, h("span", { class: "badge", text: c.segment }), nameBtn, phoneBtn, scriptBtn)),
      h("p", { class: "meta" }, c.district + (c.locality ? " | " + c.locality : "") + " | ",
        c.phone ? h("span", { class: "phone", text: c.phone }) : h("span", { text: "phone not found yet" }),
        c.phoneNote ? " (" + c.phoneNote + ")" : ""),
      h("div", { class: "call-form" },
        field("Status", sel),
        field("Call date", bind(h("input", { type: "date", value: r.date }), c.id, "date")),
        field("Spoke to", bind(h("input", { type: "text", value: r.spoke, autocomplete: "off" }), c.id, "spoke")),
        field("Designation", bind(h("input", { type: "text", value: r.role, autocomplete: "off" }), c.id, "role")),
        field("Official email given", bind(h("input", { type: "text", value: r.email, autocomplete: "off" }), c.id, "email")),
        field("Follow-up date", bind(h("input", { type: "date", value: r.follow }), c.id, "follow")),
        h("label", { class: "field wide" }, "Next step and notes", bind(notes, c.id, "notes"))));
  }

  function today() { return new Date().toISOString().slice(0, 10); }
  function match(c) {
    var r = store[c.id] || {};
    var t = q.value.trim().toLowerCase();
    if (t && (c.college + " " + c.locality).toLowerCase().indexOf(t) === -1) return false;
    if (fSeg.value && c.segment !== fSeg.value) return false;
    if (fDist.value && c.district !== fDist.value) return false;
    if (fStatus.value && (r.status || "Not called") !== fStatus.value) return false;
    if (fPhone.checked && !c.phone) return false;
    if (fDue.checked && !(r.follow && r.follow <= today())) return false;
    return true;
  }

  // Large list: render in chunks so typing in the filters stays responsive.
  var shown = [], pos = 0, CHUNK = 25, more = h("button", { class: "btn", type: "button", text: "Show more" });
  function renderChunk() {
    var end = Math.min(pos + CHUNK, shown.length);
    for (; pos < end; pos++) list.insertBefore(card(shown[pos]), more.parentNode === list ? more : null);
    if (pos >= shown.length && more.parentNode) list.removeChild(more);
    if (pos < shown.length && !more.parentNode) list.appendChild(more);
  }
  more.addEventListener("click", renderChunk);
  function render() {
    shown = D.calls.filter(match);
    list.textContent = "";
    pos = 0;
    if (!shown.length) list.appendChild(h("div", { class: "card empty", text: "No colleges match these filters." }));
    else renderChunk();
    $("count").textContent = shown.length + " of " + D.calls.length + " colleges";
    showScript();
  }

  [fSeg, fDist, fStatus, fPhone, fDue].forEach(function (c) { c.addEventListener("change", render); });
  q.addEventListener("input", DS.debounce(render, 150));
  $("copy-script").addEventListener("click", function (e) { DS.copy(currentScript(), e.currentTarget, "Copied script"); });
  // Each row carries the call notes and the email marks for the same college.
  function exportRows(rows, name) {
    var head = ["Priority", "College", "District", "Type", "Locality", "Phone", "Phone note", "Call status", "Call date",
      "Spoke to", "Designation", "Official email given", "Call follow-up date", "Call notes",
      "Emails", "Email status", "Date sent", "Days since sent", "Email follow-up date", "Email notes", "Exported on"];
    var drafts = {}, sent = {};
    D.drafts.forEach(function (d) { drafts[d.name] = d; drafts[d.institution] = d; });
    try { sent = JSON.parse(localStorage.getItem("ds-send") || "{}") || {}; } catch (e) { sent = {}; }
    DS.downloadCSV(name, [head].concat(rows.map(function (c) {
      var r = store[c.id] || {}, d = drafts[c.college], m = (d && sent[d.id]) || {};
      return [c.priority, c.college, c.district, c.segment, c.locality, c.phone, c.phoneNote, r.status || "Not called",
        r.date || "", r.spoke || "", r.role || "", r.email || "", r.follow || "", r.notes || "",
        d ? d.to.join(", ") : "", d ? m.status || "Not sent" : "No email on file", m.sent || "",
        DS.daysSince(m.sent), DS.addDays(m.sent, 7), m.notes || "", today()];
    })));
  }
  $("export").addEventListener("click", function () {
    if (!shown.length) return DS.toast("Nothing to export");
    exportRows(shown, DS.fileName("deepsetu-call-sheet", [q.value, fDist.value, fSeg.value, fStatus.value, fDue.checked ? "due" : ""]));
  });
  $("export-all").addEventListener("click", function () { exportRows(D.calls, "deepsetu-call-sheet.csv"); });
  $("backup").addEventListener("click", DS.backup);
  $("restore").addEventListener("click", DS.restore);
  $("clear").addEventListener("click", function () {
    if (!window.confirm("Delete all saved call notes in this browser? Export first if you want a copy.")) return;
    store = {}; persist(); render(); DS.toast("Notes cleared");
  });

  render();
})();

(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var q = $("q"), fCity = $("f-city"), fSeg = $("f-seg"), fRole = $("f-role"), fConf = $("f-conf"), fKind = $("f-kind");
  var rows = $("rows"), selAll = $("sel-all");
  var sortKey = "institution", sortDir = 1, visible = [];
  var CONF_ORDER = { high: 0, medium: 1, low: 2, unverified: 3 };

  DS.fillSelect(fCity, DS.uniq(D.contacts.map(function (c) { return c.city; })), "All cities");
  DS.fillSelect(fSeg, DS.uniq(D.contacts.map(function (c) { return c.segment; })), "All types");
  DS.fillSelect(fRole, DS.uniq(D.contacts.map(function (c) { return c.role; })), "All roles");
  DS.fillSelect(fConf, ["high", "medium", "low", "unverified"], "All");

  // Remember filters across pages in this browser tab.
  var KEY = "ds-contact-filters";
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify([q.value, fCity.value, fSeg.value, fRole.value, fConf.value, fKind.value])); } catch (e) { /* ignore */ } }
  try {
    var s = JSON.parse(sessionStorage.getItem(KEY) || "null");
    if (s) { q.value = s[0]; fCity.value = s[1]; fSeg.value = s[2]; fRole.value = s[3]; fConf.value = s[4]; fKind.value = s[5]; }
  } catch (e) { /* ignore */ }

  function match(c) {
    var t = q.value.trim().toLowerCase();
    if (t && (c.institution + " " + c.email + " " + c.role + " " + c.note).toLowerCase().indexOf(t) === -1) return false;
    if (fCity.value && c.city !== fCity.value) return false;
    if (fSeg.value && c.segment !== fSeg.value) return false;
    if (fRole.value && c.role !== fRole.value) return false;
    if (fConf.value && c.confidence !== fConf.value) return false;
    if (fKind.value === "official" && c.personal) return false;
    if (fKind.value === "personal" && !c.personal) return false;
    return true;
  }
  function cmp(a, b) {
    var x = a[sortKey], y = b[sortKey];
    if (sortKey === "confidence") { x = CONF_ORDER[x]; y = CONF_ORDER[y]; }
    else { x = String(x).toLowerCase(); y = String(y).toLowerCase(); }
    return (x < y ? -1 : x > y ? 1 : 0) * sortDir;
  }

  function render() {
    visible = D.contacts.filter(match).sort(cmp);
    rows.textContent = "";
    visible.forEach(function (c) {
      var cb = h("input", { type: "checkbox", "aria-label": "Select " + c.email, dataset: { email: c.email } });
      var src = h("div", {}, c.sourceUrl ? h("a", { href: c.sourceUrl, target: "_blank", rel: "noopener noreferrer", text: c.source }) : c.source,
                  h("div", { class: "meta", text: c.note }));
      var cbtn = h("button", { class: "btn small", type: "button", "aria-label": "Copy " + c.email, text: "Copy" });
      cbtn.addEventListener("click", function () { DS.copy(c.email, cbtn, "Copied " + c.email); });
      rows.appendChild(h("tr", {},
        h("td", { "data-label": "Select" }, cb),
        h("td", { "data-label": "Institution" }, c.institution, h("div", { class: "meta", text: c.segment })),
        h("td", { "data-label": "City", text: c.city }),
        h("td", { class: "email", "data-label": "Email" }, c.email, c.personal ? h("div", {}, h("span", { class: "badge personal", text: "Gmail/Yahoo" })) : null),
        h("td", { "data-label": "Role", text: c.role }),
        h("td", { "data-label": "Confidence" }, h("span", { class: "badge " + c.confidence, text: c.confidence })),
        h("td", { "data-label": "Source" }, src),
        h("td", { "data-label": "Copy" }, cbtn)));
    });
    $("empty").hidden = visible.length > 0;
    $("count").textContent = visible.length + " of " + D.contacts.length + " emails shown";
    selAll.checked = false;
    save();
  }

  function selected() {
    return Array.prototype.map.call(rows.querySelectorAll("input[type=checkbox]:checked"), function (c) { return c.dataset.email; });
  }
  function emails(list) { return list.map(function (c) { return c.email; }); }

  $("copy-visible").addEventListener("click", function (e) {
    if (!visible.length) return DS.toast("Nothing to copy");
    DS.copy(emails(visible).join(", "), e.currentTarget, "Copied " + visible.length + " emails");
  });
  $("copy-lines").addEventListener("click", function (e) {
    if (!visible.length) return DS.toast("Nothing to copy");
    DS.copy(emails(visible).join("\n"), e.currentTarget, "Copied " + visible.length + " emails");
  });
  $("copy-selected").addEventListener("click", function (e) {
    var s = selected();
    if (!s.length) return DS.toast("Tick some rows first");
    DS.copy(s.join(", "), e.currentTarget, "Copied " + s.length + " emails");
  });
  function exportRows(list, name) {
    var head = ["Institution", "City", "College type", "Email", "Role", "Confidence", "Address type", "Source", "Source URL", "Note"];
    DS.downloadCSV(name, [head].concat(list.map(function (c) {
      return [c.institution, c.city, c.segment, c.email, c.role, c.confidence, c.personal ? "Gmail/Yahoo" : "Official domain", c.source, c.sourceUrl, c.note];
    })));
  }
  $("export").addEventListener("click", function () {
    if (!visible.length) return DS.toast("Nothing to export");
    exportRows(visible, DS.fileName("deepsetu-contacts", [q.value, fCity.value, fSeg.value, fRole.value, fConf.value, fKind.value]));
  });
  $("export-all").addEventListener("click", function () { exportRows(D.contacts, "deepsetu-contacts.csv"); });
  $("reset").addEventListener("click", function () {
    q.value = ""; [fCity, fSeg, fRole, fConf, fKind].forEach(function (s) { s.value = ""; }); render();
  });
  selAll.addEventListener("change", function () {
    Array.prototype.forEach.call(rows.querySelectorAll("input[type=checkbox]"), function (c) { c.checked = selAll.checked; });
  });
  [fCity, fSeg, fRole, fConf, fKind].forEach(function (s) { s.addEventListener("change", render); });
  q.addEventListener("input", DS.debounce(render, 120));
  Array.prototype.forEach.call(document.querySelectorAll("th button[data-sort]"), function (b) {
    b.addEventListener("click", function () {
      var k = b.dataset.sort;
      if (sortKey === k) sortDir = -sortDir; else { sortKey = k; sortDir = 1; }
      render();
    });
  });

  var ul = $("noemail");
  if (!D.noEmail.length) $("noemail-box").hidden = true;
  D.noEmail.forEach(function (n) {
    ul.appendChild(h("li", {}, h("strong", { text: n.institution }), " (" + n.city + "): " + n.note + " ",
      n.sourceUrl ? h("a", { href: n.sourceUrl, target: "_blank", rel: "noopener noreferrer", text: "source" }) : null));
  });

  render();
})();

(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var q = $("q"), fCity = $("f-city"), fSeg = $("f-seg"), fOff = $("f-official");
  DS.fillSelect(fCity, DS.uniq(D.drafts.map(function (d) { return d.city; })), "All cities");
  DS.fillSelect(fSeg, DS.uniq(D.drafts.map(function (d) { return d.segment; })), "All types");

  function card(d) {
    var toText = d.to.join(", ");
    var full = "To: " + toText + "\nSubject: " + d.subject + "\n\n" + d.body;
    var copyTo = h("button", { class: "btn small", type: "button", text: "Copy To" });
    var copySub = h("button", { class: "btn small", type: "button", text: "Copy subject" });
    var copyBody = h("button", { class: "btn small", type: "button", text: "Copy body" });
    var copyAll = h("button", { class: "btn primary small", type: "button", text: "Copy everything" });
    copyTo.addEventListener("click", function () { DS.copy(toText, copyTo, "Copied recipients"); });
    copySub.addEventListener("click", function () { DS.copy(d.subject, copySub, "Copied subject"); });
    copyBody.addEventListener("click", function () { DS.copy(d.body, copyBody, "Copied body"); });
    copyAll.addEventListener("click", function () { DS.copy(full, copyAll, "Copied full email"); });
    var chips = h("div", { class: "to-list", "aria-label": "Recipients" });
    d.to.forEach(function (e) { chips.appendChild(h("span", { class: "chip", text: e })); });
    var extras = h("div", { class: "actions" });
    [["followup", "Copy follow-up email"], ["whatsapp", "Copy WhatsApp text"], ["hindi", "Copy Hindi email"]].forEach(function (x) {
      var b = h("button", { class: "btn small", type: "button", text: x[1] });
      b.addEventListener("click", function () { DS.copy(DS.fill(D.templates[x[0]], d.name), b, x[1].replace("Copy ", "Copied ")); });
      extras.appendChild(b);
    });
    return h("details", { class: "card draft" },
      h("summary", {}, d.institution + " (" + d.city + ")"),
      h("p", { class: "meta" }, d.segment + " college. ", d.hasPersonal ? h("span", { class: "badge personal", text: "includes Gmail/Yahoo" }) : null),
      chips,
      h("p", {}, h("strong", { text: "Subject: " }), d.subject),
      h("pre", { class: "body", text: d.body }),
      h("div", { class: "actions" }, copyTo, copySub, copyBody, copyAll),
      extras);
  }

  var list = $("list");
  function render() {
    var t = q.value.trim().toLowerCase();
    var out = D.drafts.filter(function (d) {
      if (t && (d.institution + " " + d.to.join(" ")).toLowerCase().indexOf(t) === -1) return false;
      if (fCity.value && d.city !== fCity.value) return false;
      if (fSeg.value && d.segment !== fSeg.value) return false;
      if (fOff.checked && d.hasPersonal) return false;
      return true;
    });
    list.textContent = "";
    out.forEach(function (d) { list.appendChild(card(d)); });
    if (!out.length) list.appendChild(h("div", { class: "card empty", text: "No drafts match these filters." }));
    $("count").textContent = out.length + " of " + D.drafts.length + " drafts shown";
  }
  [fCity, fSeg, fOff].forEach(function (c) { c.addEventListener("change", render); });
  q.addEventListener("input", DS.debounce(render, 120));
  $("expand").addEventListener("click", function () { Array.prototype.forEach.call(list.querySelectorAll("details"), function (x) { x.open = true; }); });
  $("collapse").addEventListener("click", function () { Array.prototype.forEach.call(list.querySelectorAll("details"), function (x) { x.open = false; }); });
  render();
})();

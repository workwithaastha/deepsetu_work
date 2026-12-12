(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var q = $("q"), fCity = $("f-city"), fSeg = $("f-seg"), fOff = $("f-official");
  DS.fillSelect(fCity, DS.uniq(D.drafts.map(function (d) { return d.city; })), "All cities");
  DS.fillSelect(fSeg, DS.uniq(D.drafts.map(function (d) { return d.segment; })), "All types");

  // What to bold: the college name where the offer starts, each bullet heading and the one action asked for.
  // Returns one list per line of [text, isBold] pieces, used for both the preview and the clipboard.
  function boldParts(body, name) {
    return body.split("\n").map(function (line) {
      var marks = [];
      if (line.indexOf("- ") === 0 && line.indexOf(":") > 2) marks.push(line.slice(2, line.indexOf(":") + 1));
      if (line.indexOf("For " + name + ",") === 0) marks.push(name);
      marks.push("free first discussion");
      var parts = [], rest = line;
      marks.forEach(function (m) {
        var i = rest.indexOf(m);
        if (i === -1) return;
        parts.push([rest.slice(0, i), false], [m, true]);
        rest = rest.slice(i + m.length);
      });
      parts.push([rest, false]);
      return parts;
    });
  }

  function preview(lines) {
    var pre = h("pre", { class: "body" });
    lines.forEach(function (parts, i) {
      if (i) pre.appendChild(document.createTextNode("\n"));
      parts.forEach(function (p) {
        if (p[0]) pre.appendChild(p[1] ? h("strong", { text: p[0] }) : document.createTextNode(p[0]));
      });
    });
    return pre;
  }

  function esc(t) { return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }

  // Puts formatted and plain versions on the clipboard, so mail editors keep the bold.
  function copyBold(lines, plain, btn) {
    var html = "<div>" + lines.map(function (parts) {
      return parts.map(function (p) { return p[1] ? "<b>" + esc(p[0]) + "</b>" : esc(p[0]); }).join("");
    }).join("<br>") + "</div>";
    function failed() { DS.toast("This browser cannot copy bold text. Use Copy body."); }
    if (!(navigator.clipboard && navigator.clipboard.write && window.ClipboardItem)) return failed();
    navigator.clipboard.write([new window.ClipboardItem({
      "text/html": new Blob([html], { type: "text/html" }),
      "text/plain": new Blob([plain], { type: "text/plain" })
    })]).then(function () {
      DS.toast("Copied with bold. Paste into your mail.");
      btn.classList.add("copied");
      setTimeout(function () { btn.classList.remove("copied"); }, 1200);
    }, failed);
  }

  function card(d) {
    var toText = d.to.join(", ");
    var full = "To: " + toText + "\nSubject: " + d.subject + "\n\n" + d.body;
    var copyTo = h("button", { class: "btn small", type: "button", text: "Copy To" });
    var copySub = h("button", { class: "btn small", type: "button", text: "Copy subject" });
    var copyBody = h("button", { class: "btn small", type: "button", text: "Copy body" });
    var copyAll = h("button", { class: "btn small", type: "button", text: "Copy everything" });
    var lines = boldParts(d.body, d.name);
    var copyRich = h("button", { class: "btn primary small", type: "button", text: "Copy with bold" });
    copyRich.addEventListener("click", function () { copyBold(lines, d.body, copyRich); });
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
      preview(lines),
      h("div", { class: "actions" }, copyTo, copySub, copyRich, copyBody, copyAll),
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

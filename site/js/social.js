(function () {
  "use strict";
  var h = DS.h, D = window.DATA;
  var $ = function (id) { return document.getElementById(id); };
  var q = $("q"), fCity = $("f-city"), fPlat = $("f-platform"), rows = $("rows"), visible = [];
  var NAMES = { linkedin: "LinkedIn", instagram: "Instagram", facebook: "Facebook", x: "X", youtube: "YouTube" };

  DS.fillSelect(fCity, DS.uniq(D.social.map(function (s) { return s.city; })), "All cities");
  fPlat.appendChild(h("option", { value: "", text: "All platforms" }));
  Object.keys(NAMES).forEach(function (k) { fPlat.appendChild(h("option", { value: k, text: NAMES[k] })); });

  function linksOf(s) {
    return s.links.filter(function (l) { return !fPlat.value || l.platform === fPlat.value; });
  }

  function render() {
    var t = q.value.trim().toLowerCase();
    visible = D.social.filter(function (s) {
      if (t && s.institution.toLowerCase().indexOf(t) === -1) return false;
      if (fCity.value && s.city !== fCity.value) return false;
      return linksOf(s).length > 0;
    });
    rows.textContent = "";
    visible.forEach(function (s) {
      var box = h("div", { class: "actions" });
      linksOf(s).forEach(function (l) {
        var name = NAMES[l.platform] || l.platform;
        box.appendChild(h("a", { class: "btn small", href: l.url, target: "_blank", rel: "noopener noreferrer",
          "aria-label": name + " page of " + s.institution + (l.check ? ", needs checking" : ""),
          text: name + (l.check ? " (check)" : "") }));
      });
      rows.appendChild(h("tr", {},
        h("td", { "data-label": "Institution", text: s.institution }),
        h("td", { "data-label": "City", text: s.city }),
        h("td", { "data-label": "Pages" }, box)));
    });
    $("empty").hidden = visible.length > 0;
    $("count").textContent = visible.length + " of " + D.social.length + " institutions";
  }

  function flat() {
    var out = [];
    visible.forEach(function (s) {
      linksOf(s).forEach(function (l) { out.push([s.institution, s.city, NAMES[l.platform] || l.platform, l.url, l.check ? "check" : "official"]); });
    });
    return out;
  }

  $("copy-visible").addEventListener("click", function (e) {
    var list = flat();
    if (!list.length) return DS.toast("Nothing to copy");
    DS.copy(list.map(function (r) { return r[3]; }).join("\n"), e.currentTarget, "Copied " + list.length + " links");
  });
  $("export").addEventListener("click", function () {
    DS.downloadCSV("deepsetu-social-pages.csv", [["Institution", "City", "Platform", "URL", "Status"]].concat(flat()));
  });
  fCity.addEventListener("change", render);
  fPlat.addEventListener("change", render);
  q.addEventListener("input", DS.debounce(render, 120));
  render();
})();

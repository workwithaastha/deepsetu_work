/* Shared helpers. All dynamic text is set with textContent, never innerHTML, so data cannot inject markup. */
(function () {
  "use strict";

  // Element helper: h("div", {class: "x"}, "text", childNode)
  function h(tag, attrs) {
    var el = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v === false || v == null) return;
        if (k === "class") el.className = v;
        else if (k === "text") el.textContent = v;
        else if (k.indexOf("on") === 0 && typeof v === "function") el.addEventListener(k.slice(2), v);
        else if (k === "dataset") Object.keys(v).forEach(function (d) { el.dataset[d] = v[d]; });
        else el.setAttribute(k, v === true ? "" : v);
      });
    }
    for (var i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c == null || c === false) continue;
      el.appendChild(typeof c === "string" || typeof c === "number" ? document.createTextNode(String(c)) : c);
    }
    return el;
  }

  // Theme: saved choice, else system preference.
  var KEY = "ds-theme";
  function applyTheme(t) { document.documentElement.setAttribute("data-theme", t); }
  function initialTheme() {
    try { var s = localStorage.getItem(KEY); if (s === "light" || s === "dark") return s; } catch (e) { /* ignore */ }
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  applyTheme(initialTheme());

  function toast(msg) {
    var t = document.getElementById("toast");
    if (!t) return;
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { t.classList.remove("show"); }, 1800);
  }

  function fallbackCopy(text) {
    var ta = h("textarea", { "aria-hidden": "true", tabindex: "-1" });
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  // Copy text; flash the button; show a toast.
  function copy(text, btn, label) {
    function done(ok) {
      toast(ok ? (label || "Copied") : "Copy failed. Select the text and press Ctrl+C.");
      if (ok && btn) {
        var old = btn.textContent;
        btn.classList.add("copied");
        btn.textContent = "Copied";
        setTimeout(function () { btn.classList.remove("copied"); btn.textContent = old; }, 1200);
      }
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
    } else {
      done(fallbackCopy(text));
    }
  }

  function csvCell(v) {
    var s = v == null ? "" : String(v);
    // Neutralise spreadsheet formulas.
    if (/^[=+\-@\t\r]/.test(s)) s = "'" + s;
    return '"' + s.replace(/"/g, '""') + '"';
  }
  function downloadCSV(filename, rows) {
    var text = "﻿" + rows.map(function (r) { return r.map(csvCell).join(","); }).join("\r\n");
    var url = URL.createObjectURL(new Blob([text], { type: "text/csv;charset=utf-8" }));
    var a = h("a", { href: url, download: filename });
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 500);
  }

  function uniq(arr) { return Array.from(new Set(arr)).sort(); }
  function fillSelect(sel, values, allLabel) {
    sel.appendChild(h("option", { value: "", text: allLabel }));
    values.forEach(function (v) { sel.appendChild(h("option", { value: v, text: v })); });
  }
  function debounce(fn, ms) { var t; return function () { var a = arguments, s = this; clearTimeout(t); t = setTimeout(function () { fn.apply(s, a); }, ms); }; }

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("theme-btn");
    function label() { btn.textContent = document.documentElement.getAttribute("data-theme") === "dark" ? "Light mode" : "Dark mode"; }
    if (btn) {
      label();
      btn.addEventListener("click", function () {
        var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        try { localStorage.setItem(KEY, next); } catch (e) { /* ignore */ }
        label();
      });
    }
  });

  // Fill a message template. split/join avoids "$" being treated specially in names.
  function fill(template, college) { return template.split("{college}").join(college); }

  window.DS = { fill: fill, h: h, copy: copy, toast: toast, downloadCSV: downloadCSV, uniq: uniq, fillSelect: fillSelect, debounce: debounce };
})();

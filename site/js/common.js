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

  // "deepsetu-x.csv" for everything, "deepsetu-x-kanpur-technical.csv" for a filtered export.
  function fileName(base, filters) {
    var tail = filters.filter(Boolean).join(" ").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
    return base + (tail ? "-" + tail : "") + ".csv";
  }

  // Dates are "YYYY-MM-DD" from the date inputs; empty stays empty.
  function addDays(date, n) {
    var t = Date.parse(date || "");
    return isNaN(t) ? "" : new Date(t + n * 864e5).toISOString().slice(0, 10);
  }
  function daysSince(date) {
    var t = Date.parse(date || "");
    return isNaN(t) ? "" : Math.floor((Date.parse(new Date().toISOString().slice(0, 10)) - t) / 864e5);
  }

  // Backup and restore of the marks and notes kept in this browser.
  var SECTIONS = {
    "ds-send": { list: "drafts", blank: "Not sent", fields: ["status", "sent", "notes"] },
    "ds-calls": { list: "calls", blank: "Not called", fields: ["status", "date", "spoke", "role", "email", "next", "follow", "notes"] }
  };

  function load(key) {
    try { return JSON.parse(localStorage.getItem(key) || "{}") || {}; } catch (e) { return {}; }
  }

  // Keeps only known colleges and known text fields, and drops records nobody filled in.
  function clean(key, saved) {
    var spec = SECTIONS[key], out = {};
    if (!saved || typeof saved !== "object") return out;
    window.DATA[spec.list].forEach(function (item) {
      if (!Object.prototype.hasOwnProperty.call(saved, item.id)) return;
      var from = saved[item.id], rec = {}, used = false;
      if (!from || typeof from !== "object") return;
      spec.fields.forEach(function (f) {
        rec[f] = typeof from[f] === "string" ? from[f].slice(0, 2000) : "";
        if (rec[f] && rec[f] !== spec.blank) used = true;
      });
      rec.status = rec.status || spec.blank;
      if (used) out[item.id] = rec;
    });
    return out;
  }

  function backup() {
    var data = { app: "deepsetu-hub", version: 1, saved: new Date().toISOString() };
    Object.keys(SECTIONS).forEach(function (key) { data[key] = clean(key, load(key)); });
    var url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 1)], { type: "application/json" }));
    var a = h("a", { href: url, download: "deepsetu-backup-" + data.saved.slice(0, 10) + ".json" });
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 500);
    toast("Backup downloaded");
  }

  // Returns the number of records written, or -1 if the text is not a backup or the user cancels.
  function applyBackup(text) {
    var data;
    try { data = JSON.parse(text); } catch (e) { data = null; }
    if (!data || data.app !== "deepsetu-hub" || data.version !== 1) { toast("That is not a DeepSetu backup file"); return -1; }
    var found = {}, total = 0;
    Object.keys(SECTIONS).forEach(function (key) {
      found[key] = clean(key, data[key]);
      total += Object.keys(found[key]).length;
    });
    if (!total) { toast("The backup has no marks or notes"); return -1; }
    if (!window.confirm("Restore " + Object.keys(found["ds-send"]).length + " tracker marks and " +
        Object.keys(found["ds-calls"]).length + " call notes? Marks for the same college are replaced. Others are kept.")) return -1;
    try {
      Object.keys(SECTIONS).forEach(function (key) {
        var now = load(key);
        Object.keys(found[key]).forEach(function (id) { now[id] = found[key][id]; });
        localStorage.setItem(key, JSON.stringify(now));
      });
    } catch (e) { toast("Could not save in this browser"); return -1; }
    return total;
  }

  function restore() {
    var input = h("input", { type: "file", accept: ".json,application/json" });
    input.addEventListener("change", function () {
      var file = input.files[0];
      if (!file) return;
      if (file.size > 2e6) return toast("That file is too large to be a backup");
      var reader = new FileReader();
      reader.onload = function () { if (applyBackup(String(reader.result)) > 0) window.location.reload(); };
      reader.readAsText(file);
    });
    input.click();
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

  window.DS = { fill: fill, h: h, copy: copy, toast: toast, downloadCSV: downloadCSV, uniq: uniq, fileName: fileName, addDays: addDays, daysSince: daysSince, backup: backup, restore: restore, applyBackup: applyBackup, fillSelect: fillSelect, debounce: debounce };
})();

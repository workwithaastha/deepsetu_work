"""Build the internal Kanpur team pack: a printer-friendly PDF and an Excel copy.

Usage: uv run --with reportlab --with openpyxl --with pypdf python tools/build_kanpur_pdf.py
Reads site/data/data.js (run build_site_data.py first). Needs Microsoft Edge, which renders the PDF
because it shapes Hindi correctly. Both outputs hold contact data and are gitignored.
"""
import csv
import datetime
import html
import importlib.util
import json
import os
import re
import subprocess
import tempfile
from collections import Counter
from urllib.parse import urlsplit

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CITY = "Kanpur"
PDF = os.path.join(ROOT, "pdf", "DeepSetu_Kanpur_Colleges.pdf")
XLSX = os.path.join(ROOT, "DeepSetu_Kanpur_Colleges.xlsx")
TODAY = datetime.date.today().strftime("%d %B %Y")

spec = importlib.util.spec_from_file_location("build_report", os.path.join(ROOT, "tools", "build_report.py"))
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

with open(os.path.join(ROOT, "site", "data", "data.js"), encoding="utf-8") as f:
    text = f.read()
DATA = json.loads(text[text.index("{"):text.rindex("}") + 1])


def esc(value):
    return html.escape(str(value), quote=True)


def web(url):
    """Only http(s) links are made clickable."""
    return url if urlsplit(url or "").scheme in ("http", "https") else ""


def link(url, label=None):
    shown = esc(label or re.sub(r"^https?://(www\.)?", "", url).rstrip("/"))
    return f'<a href="{esc(url)}">{shown}</a>' if web(url) else shown


def title_case(raw):
    """Turn the university list's capitals into readable names, keeping initials such as D.A.V."""
    small = {"of", "and", "for", "the", "ka"}

    def word(w):
        if re.fullmatch(r"B\.?ED\.?,?", w, re.I):
            return "B.Ed." + ("," if w.endswith(",") else "")
        if re.fullmatch(r"(?:[A-Z]\.){1,}[A-Z]?[.,/]*[A-Z]?|PSIT|HBTU|SAAII|KM|D/C", w.upper()):
            return w.upper()
        low = w.lower()
        return low if low in small else low[:1].upper() + low[1:]

    spaced = re.sub(r",(?=\S)", ", ", " ".join(raw.split()))
    spaced = re.sub(r"\b(DR|PT)\.(?=[A-Z])", r"\1. ", spaced, flags=re.I)
    spaced = re.sub(r"\b([A-Z]\.[A-Z]\.)(?=[A-Z]{2})", r"\1 ", spaced)  # C.B.SINGH
    return " ".join(word(w) for w in spaced.split())


# Entries in the university list that were cut or merged when it was copied.
BROKEN = re.compile(r"^(EDUCATION,|COLLEGE,|ISION )|KANP SHIVLOK|BALAJI SARASWATI|MAHAVIDYALAYA SARASWATI B|HIGHER$|P\.G\.$", re.I)


def site_of(institution, rows, social_sites):
    if social_sites.get(institution):
        return web(social_sites[institution])
    for r in rows:
        if r["source"].startswith("official") and web(r["sourceUrl"]):
            p = urlsplit(r["sourceUrl"])
            return f"{p.scheme}://{p.netloc}/"
    return ""


PHONE_NOTE = {"official": "from the college website", "check": "not read directly, confirm",
              "listing": "from a listing site, confirm", "": ""}


def collect():
    contacts = [c for c in DATA["contacts"] if c["city"] == CITY]
    drafts = {d["institution"]: d for d in DATA["drafts"] if d["city"] == CITY}
    social = {s["institution"]: s["links"] for s in DATA["social"] if s["city"] == CITY}
    sites = {}
    path = os.path.join(ROOT, "social_links.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            sites = {r["institution"]: r["source_site"] for r in csv.DictReader(f) if r["city"] == CITY}

    colleges = []
    for name, d in drafts.items():
        rows = [c for c in contacts if c["institution"] == name]
        shown = d["name"] + (" (name to confirm)" if "name to confirm" in name else "")
        colleges.append({
            "key": name, "name": shown, "type": d["segment"], "emails": rows, "draft": d, "rank": d["rank"], "why": d["why"],
            "phone": br.phone_for(d["name"]), "website": site_of(name, rows, sites), "social": social.get(name, []),
            "note": "",
        })
    for n in DATA["noEmail"]:
        name = n["institution"]
        if n["city"] != CITY or name in drafts:
            continue
        found = re.findall(r"0512-\d{6,8}", n["note"])
        seg = br.classify_csjmu(name.upper())
        colleges.append({
            "key": name, "name": name, "type": br.SEG_LABEL[seg], "emails": [], "draft": None, "rank": None, "why": "",
            "phone": " / ".join(found) or br.phone_for(name), "website": "", "social": social.get(name, []),
            "note": n["note"],
        })
    # Numbers researched separately for colleges that had none: institution, phone, trust, source_url.
    extra = {}
    path = os.path.join(ROOT, "kanpur_phones.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            extra = {r["institution"]: r for r in csv.DictReader(f)}
    for c in colleges:
        found = extra.pop(c["key"], None)
        c["phone_trust"], c["phone_source"] = "", ""
        if found and not c["phone"]:
            c["phone"], c["phone_trust"], c["phone_source"] = found["phone"], found["trust"], found["source_url"]
    assert not extra, f"kanpur_phones.csv names not matched: {list(extra)}"
    colleges.sort(key=lambda c: c["name"].lower())
    for i, c in enumerate(colleges, 1):
        c["id"] = f"c{i}"

    university = []
    for c in DATA["calls"]:
        if not c["district"].startswith(CITY) or c["extra"]:  # extras are not on the university list
            continue
        raw = c["college"]
        name = title_case(re.sub(r"[,.\s]*KANPUR([\s-]*(NAGAR|DEHAT))?\.?\s*$", "", raw, flags=re.I) or raw)
        university.append({
            "name": name + (" *" if BROKEN.search(raw) else ""), "type": c["segment"], "key": c["segmentKey"],
            "district": c["district"], "phone": c["phone"] + (" ?" if c["phoneNote"] else ""),
        })
    university.sort(key=lambda c: c["name"].lower())
    return colleges, university


CSS = """
@page { size: A4; margin: 16mm 14mm 18mm;
  @bottom-left { content: "DeepSetu internal. Do not forward outside the team."; font: 8pt Segoe UI, sans-serif; color: #555; }
  @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8pt Segoe UI, sans-serif; color: #555; } }
@page cover { @bottom-left { content: ""; } @bottom-right { content: ""; } }
@page wide { size: A4 landscape; }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10pt/1.45 "Segoe UI", "Nirmala UI", sans-serif; color: #111; }
a { color: #0b4a8f; text-decoration: none; overflow-wrap: anywhere; }
h1, h2, h3 { line-height: 1.2; break-after: avoid; margin: 0 0 3mm; }
h1 { font-size: 17pt; border-bottom: 2px solid #111; padding-bottom: 2mm; }
h2 { font-size: 13.5pt; }
h3 { font-size: 10.5pt; margin-top: 5mm; }
section { break-before: page; }
.cover { page: cover; break-before: auto; height: 255mm; display: flex; flex-direction: column; justify-content: center; }
.cover h1 { font-size: 34pt; border: 0; }
.cover .rule { width: 40mm; border-top: 4px solid #111; margin: 6mm 0; }
.cover p { font-size: 12pt; margin: 1mm 0; }
.cover .warn { margin-top: 20mm; border: 1px solid #111; padding: 4mm; font-size: 10pt; }
.wide { page: wide; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm; }
th, td { border: 1px solid #999; padding: 1.4mm 2mm; text-align: left; vertical-align: top; }
th { background: #eee; font-weight: 600; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
.num { text-align: right; width: 12mm; white-space: nowrap; }
.write td { height: 9mm; }
.cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin-bottom: 6mm; }
.card { border: 1px solid #111; padding: 3mm; } .card b { display: block; font-size: 22pt; line-height: 1.1; }
.bar { display: grid; grid-template-columns: 62mm 1fr 12mm; gap: 3mm; align-items: center; margin: 1.2mm 0; }
.bar i { display: block; height: 4mm; background: #444; }
.index { columns: 2; column-gap: 8mm; }
.index div { display: flex; gap: 2mm; break-inside: avoid; border-bottom: 1px dotted #aaa; padding: .8mm 0; }
.index span:first-child { flex: 1; }
.meta { color: #333; margin: 0 0 3mm; }
.tag { border: 1px solid #555; border-radius: 2px; padding: 0 1.5mm; font-size: 8.5pt; white-space: nowrap; }
.tag.high { background: #111; color: #fff; border-color: #111; }
.mail { border: 1px solid #999; padding: 4mm 5mm; white-space: pre-wrap; font-size: 9.5pt; line-height: 1.4; }
.mail.tight { font-size: 8.8pt; line-height: 1.28; padding: 3mm 4mm; }
.text { border: 1px solid #999; padding: 4mm 5mm; white-space: pre-wrap; margin-bottom: 4mm; break-inside: avoid; }
.back { float: right; font-size: 8.5pt; font-weight: 400; }
"""


def bars(counter):
    top = max(counter.values())
    return "".join(f'<div class="bar"><span>{esc(k)}</span><span><i style="width:{v / top * 100:.0f}%"></i></span>'
                   f'<span class="num">{v}</span></div>' for k, v in counter.most_common())


def phone_cell(c):
    if not c["phone"]:
        return "Not found"
    note = PHONE_NOTE[c["phone_trust"]]
    if web(c["phone_source"]):
        note = link(c["phone_source"], note)
    return esc(c["phone"]) + (f" ({note})" if note else "")


def profile(c):
    facts = [("Type", esc(c["type"])),
             ("Website", link(c["website"]) if c["website"] else "Not confirmed"),
             ("Phone", phone_cell(c))]
    if c["rank"]:
        facts.append(("Priority", f'{c["rank"]} of {{ranked}} ({esc(c["why"])})'))
    if c["social"]:
        facts.append(("Social", " &nbsp;·&nbsp; ".join(
            link(s["url"], {"x": "X", "linkedin": "LinkedIn", "youtube": "YouTube"}.get(s["platform"], s["platform"].title()))
            + (" (check)" if s["check"] else "") for s in c["social"])))
    out = [f'<section id="{c["id"]}"><h2><a class="back" href="#index">Back to index</a>{esc(c["name"])}</h2><table>']
    out += [f'<tr><th style="width:24mm">{k}</th><td>{v}</td></tr>' for k, v in facts]
    out.append("</table>")
    if c["emails"]:
        out.append("<table><thead><tr><th>Email</th><th>Role</th><th>Confidence</th><th>Source</th></tr></thead>")
        for e in c["emails"]:
            source = link(e["sourceUrl"], e["source"]) if web(e["sourceUrl"]) else esc(e["source"])
            out.append(f'<tr><td><a href="mailto:{esc(e["email"])}">{esc(e["email"])}</a>'
                       f'{" (free mail)" if e["personal"] else ""}</td><td>{esc(e["role"].replace("_", " "))}</td>'
                       f'<td><span class="tag {esc(e["confidence"])}">{esc(e["confidence"])}</span></td><td>{source}</td></tr>')
        out.append("</table>")
        d = c["draft"]
        tight = " tight" if len(c["emails"]) > 4 else ""  # keeps a long address list on one page
        out.append(f'<h3>Email draft</h3><div class="mail{tight}"><b>Subject: {esc(d["subject"])}</b>\n\n{esc(d["body"])}</div>')
    else:
        out.append(f'<h3>No email found</h3><p>{esc(c["note"])}</p><p>Call the office and ask for an official email. '
                   f'Use the <a href="#scripts">call script</a>.</p>'
                   '<table class="write"><tr><th style="width:40mm">Email given on call</th><td></td></tr>'
                   '<tr><th>Spoke to</th><td></td></tr><tr><th>Next step</th><td></td></tr></table>')
    out.append("</section>")
    return "".join(out)


def build_html(colleges, university, pages):
    emails = [e for c in colleges for e in c["emails"]]
    with_mail = [c for c in colleges if c["emails"]]
    ranked = sorted(with_mail, key=lambda c: c["rank"])
    h = [f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>DeepSetu: Kanpur Colleges</title><style>{CSS}</style></head><body>']

    h.append(f'<section class="cover"><p>DeepSetu AI Technologies</p><h1>Kanpur Colleges<br>Outreach Directory</h1>'
             f'<div class="rule"></div><p>{len(colleges)} college profiles · {len(emails)} email addresses · '
             f'{len(university)} university-list colleges</p><p>Prepared {TODAY}</p>'
             f'<p>Contact: {esc(DATA["sender"]["name"])}, {esc(DATA["sender"]["title"])} · '
             f'{esc(DATA["sender"]["email"])} · {esc(DATA["sender"]["phone"])}</p>'
             '<div class="warn"><b>For the DeepSetu team only.</b> This file holds contact details and unsent drafts. '
             'Check each address before sending. Send 20 to 30 a day. Stop if a college asks.</div></section>')

    contents = [("summary", "Summary"), ("top", "First 20 colleges to approach"), ("index", "College index (A to Z)"),
                ("c1", "College profiles and email drafts"), ("scripts", "Call scripts and message texts"),
                ("tracker", "Follow-up sheet"), ("university", "University-list colleges (call sheet)")]
    h.append('<section id="summary"><h1>Summary</h1><div class="cards">')
    for value, label in [(len(colleges), "colleges profiled"), (len(with_mail), "with an email"),
                         (sum(1 for c in colleges if c["phone"]), "with a phone"), (sum(1 for c in colleges if c["social"]), "with social pages")]:
        h.append(f'<div class="card"><b>{value}</b>{label}</div>')
    h.append("</div><h3>Colleges by type</h3>" + bars(Counter(c["type"] for c in colleges)))
    h.append("<h3>Email addresses by confidence</h3>" + bars(Counter(e["confidence"] for e in emails)))
    h.append("<table><tr><th>high</th><td>Seen on the college's own website</td></tr>"
             "<tr><th>medium</th><td>Likely right, but not read directly or not specific to this campus. Compare before use</td></tr>"
             "<tr><th>low</th><td>From a listing website. Confirm by phone first</td></tr>"
             "<tr><th>unverified</th><td>From the DeepSetu directory PDF, not checked</td></tr></table>")
    h.append("<h3>In this document</h3><table>" + "".join(
        f'<tr><td><a href="#{a}">{t}</a></td><td class="num">{pages.get(a, "")}</td></tr>' for a, t in contents) + "</table></section>")

    h.append('<section id="top"><h1>First 20 colleges to approach</h1><p>A rough order based on college type and how good the '
             'contact is. It does not measure interest or budget.</p><table><thead><tr><th class="num">#</th><th>College</th>'
             '<th>Best email</th><th>Why</th><th class="num">Page</th></tr></thead>')
    order = {"high": 0, "medium": 1, "low": 2, "unverified": 3}
    for c in ranked[:20]:
        best = min(c["emails"], key=lambda e: (e["personal"], order.get(e["confidence"], 4),
                                               not re.search("placement|director|principal|dean", e["role"], re.I)))
        h.append(f'<tr><td class="num">{c["rank"]}</td><td><a href="#{c["id"]}">{esc(c["name"])}</a></td>'
                 f'<td>{esc(best["email"])}</td><td>{esc(c["why"])}</td><td class="num">{pages.get(c["id"], "")}</td></tr>')
    h.append("</table></section>")

    h.append('<section id="index"><h1>College index (A to Z)</h1><p>Click a name to open its page. “No email” means call first.</p><div class="index">')
    for c in colleges:
        h.append(f'<div><span><a href="#{c["id"]}">{esc(c["name"])}</a>{"" if c["emails"] else " <span class=tag>No email</span>"}</span>'
                 f'<span>{pages.get(c["id"], "")}</span></div>')
    h.append("</div></section>")

    h += [profile(c).replace("{ranked}", str(len(ranked))) for c in colleges]

    h.append('<section id="scripts"><h1>Call scripts and message texts</h1><h3>Call script, by college type</h3>')
    keys = {c["key"]: c["type"] for c in university}
    for key, label in sorted(keys.items(), key=lambda x: x[1]):
        h.append(f'<div class="text"><b>{esc(label)}</b>\n{esc(br.call_script(key))}</div>')
    for key, label in (("followup", "Follow-up email (send after 7 days)"), ("whatsapp", "WhatsApp message (official numbers only)"),
                       ("hindi", "Hindi email (have a Hindi speaker read it before first use)")):
        h.append(f'<h3>{label}</h3><div class="text">{esc(DATA["templates"][key].replace("{college}", "[College name]"))}</div>')
    h.append("</section>")

    h.append('<section id="tracker" class="wide"><h1>Follow-up sheet</h1><p>Print and fill by hand. Listed in approach order, then colleges without email. ? after a phone number means confirm it.</p>'
             '<table class="write"><thead><tr><th style="width:80mm">College</th><th style="width:30mm">Phone</th><th>Mailed / called on</th>'
             '<th>Spoke to</th><th>Outcome</th><th>Follow up on</th></tr></thead>')
    for c in ranked + [c for c in colleges if not c["emails"]]:
        h.append(f'<tr><td>{esc(c["name"])}</td><td>{esc(c["phone"])}{" ?" if c["phone_trust"] in ("check", "listing") else ""}</td><td></td><td></td><td></td><td></td></tr>')
    h.append("</table></section>")

    h.append('<section id="university" class="wide"><h1>University-list colleges (call sheet)</h1><p>Colleges in Kanpur Nagar and Dehat from the '
             'CSJM University list. Some also have a profile earlier in this file. * means the name was cut or merged in the source list: '
             'confirm it on the call. ? after a phone number means confirm it.</p><table class="write"><thead><tr><th class="num">#</th><th style="width:100mm">College</th>'
             '<th>Type</th><th style="width:32mm">Phone</th><th style="width:26mm">Called on</th><th style="width:45mm">Outcome / email given</th></tr></thead>')
    for i, c in enumerate(university, 1):
        h.append(f'<tr><td class="num">{i}</td><td>{esc(c["name"])}</td><td>{esc(c["type"])}</td><td>{esc(c["phone"])}</td><td></td><td></td></tr>')
    h.append("</table><p>Some numbers are mobiles that colleges publish as office lines.</p></section></body></html>")
    return "".join(h)


def render(markup, folder):
    source = os.path.join(folder, "pack.html")
    with open(source, "w", encoding="utf-8") as f:
        f.write(markup)
    if os.path.exists(PDF):
        os.remove(PDF)  # fails here, loudly, if the file is open in a viewer
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(folder, 'profile')}",
                    "--no-pdf-header-footer", "--generate-pdf-document-outline", f"--print-to-pdf={PDF}",
                    "file:///" + source.replace("\\", "/")], check=True, timeout=180, capture_output=True)
    reader = PdfReader(PDF)
    return {name.lstrip("/"): reader.get_destination_page_number(dest) + 1
            for name, dest in reader.named_destinations.items()}, len(reader.pages)


def sheet(wb, title, header, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(header)
    for row in rows:
        ws.append(row)
    for line in ws.iter_rows():
        for cell in line:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                cell.data_type = "s"  # never let collected text run as a formula
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DDDDDD")
    for i, width in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = width
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def build_xlsx(colleges, university):
    wb = Workbook()
    wb.remove(wb.active)
    sheet(wb, "Colleges", ["College", "Type", "Priority", "Emails", "Phone", "Phone trust", "Website", "Note", "Mailed / called on", "Spoke to", "Outcome", "Follow up on"],
          [[c["name"], c["type"], c["rank"], "\n".join(e["email"] for e in c["emails"]), c["phone"], PHONE_NOTE[c["phone_trust"]], c["website"], c["note"], "", "", "", ""]
           for c in sorted(colleges, key=lambda c: (c["rank"] is None, c["rank"] or 0, c["name"]))],
          [48, 24, 9, 38, 28, 24, 36, 36, 18, 18, 24, 14])
    sheet(wb, "Emails", ["College", "Email", "Role", "Confidence", "Free mail", "Source", "Source link"],
          [[c["name"], e["email"], e["role"].replace("_", " "), e["confidence"], "yes" if e["personal"] else "", e["source"], e["sourceUrl"]]
           for c in colleges for e in c["emails"]], [48, 40, 24, 12, 10, 28, 50])
    sheet(wb, "Social", ["College", "Platform", "Link", "Check first"],
          [[c["name"], s["platform"], s["url"], "yes" if s["check"] else ""] for c in colleges for s in c["social"]], [48, 12, 70, 12])
    sheet(wb, "Email drafts", ["College", "To", "Subject", "Body"],
          [[c["name"], ", ".join(c["draft"]["to"]), c["draft"]["subject"], c["draft"]["body"]] for c in colleges if c["draft"]],
          [40, 40, 50, 100])
    sheet(wb, "University list", ["College", "District", "Type", "Phone", "Called on", "Outcome", "Email given"],
          [[c["name"], c["district"], c["type"], c["phone"], "", "", ""] for c in university], [70, 16, 30, 28, 14, 30, 30])
    wb.save(XLSX)


def main():
    os.makedirs(os.path.dirname(PDF), exist_ok=True)
    colleges, university = collect()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        pages, total = render(build_html(colleges, university, {}), folder)
        again, total = render(build_html(colleges, university, pages), folder)  # second pass fills page numbers
    assert pages == again, "page numbers moved between passes"
    missing = [c["name"] for c in colleges if c["id"] not in pages]
    assert not missing, f"no PDF link target for {missing}"
    build_xlsx(colleges, university)
    print(f"{len(colleges)} colleges, {sum(len(c['emails']) for c in colleges)} emails, "
          f"{len(university)} university-list colleges, {total} pages")


if __name__ == "__main__":
    main()

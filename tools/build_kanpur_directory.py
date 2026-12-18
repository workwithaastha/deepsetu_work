"""DeepSetu-branded directory of the colleges of Kanpur: name, type, email and phone.

Usage: uv run --with pillow --with segno --with reportlab python tools/build_kanpur_directory.py
Reads site/data/data.js and, if present, pdf/mail/sent_log.csv. Writes pdf/DeepSetu_Kanpur_College_Directory.pdf
(gitignored: it holds contact data). Phones are the numbers colleges publish for their offices.
"""
import csv
import re
from difflib import SequenceMatcher
import datetime
import subprocess
import tempfile
import pathlib
from html import escape

import build_brochure as b
import build_mail as m

OUT = b.ROOT / "pdf" / "DeepSetu_Kanpur_College_Directory.pdf"
ORDER = ["Technical", "Mixed / group", "Management", "General / arts-science-commerce", "Women's / girls' college",
         "Law", "Education / teacher training", "Agriculture", "Industry institute", "Unknown"]
CONF = {"high": "", "medium": "", "low": "*", "unverified": "*"}


def rows():
    d = m.data()
    contacts = {}
    for c in d["contacts"]:
        if c["city"] == "Kanpur":
            contacts.setdefault(c["institution"], []).append(c)
    drafts = {x["institution"]: x for x in d["drafts"] if x["city"] == "Kanpur"}
    calls = {}
    for c in d["calls"]:
        if c["district"].startswith("Kanpur"):
            calls[c["college"]] = c
    sent = set()
    log = b.ROOT / "pdf" / "mail" / "sent_log.csv"
    if log.exists():
        with open(log, encoding="utf-8-sig") as f:
            sent = {m.NAMES.get(r["College"], r["College"]) for r in csv.DictReader(f) if r["Sent on"]}
    out, used = [], set()
    for inst, x in drafts.items():
        c = calls.get(x["name"]) or calls.get(inst)
        if c:
            used.add(c["college"])
        trust = {"high": 0, "medium": 1, "unverified": 2, "low": 3}
        emails = sorted(contacts.get(inst, []), key=lambda e: (trust[e["confidence"]], e["email"]))
        out.append({"name": x["name"], "type": x["segment"], "emails": [(e["email"], CONF[e["confidence"]]) for e in emails],
                    "phone": c["phone"] if c else "", "sent": m.NAMES.get(x["name"], x["name"]) in sent
                    or x["name"] in sent})
    def key(s):
        return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

    known = [key(r["name"]) for r in out] + [key(i) for i in drafts]
    for name, c in calls.items():
        # The call list spells some names differently from the email list: skip those already shown.
        if name not in used and not any(SequenceMatcher(None, key(name), k).ratio() > 0.75 for k in known):
            out.append({"name": name, "type": c["segment"], "emails": [], "phone": c["phone"], "sent": False})
    return out


def page(items, assets):
    today = datetime.date.today().strftime("%d %B %Y")
    # Colleges with neither an email nor a phone go in a compact list at the end.
    bare = sorted((r for r in items if not r["emails"] and not r["phone"]), key=lambda r: r["name"].lower())
    items_all, items = items, [r for r in items if r["emails"] or r["phone"]]
    by = {}
    for r in items:
        by.setdefault(r["type"], []).append(r)
    body, n = [], 0
    for kind in sorted(by, key=lambda k: ORDER.index(k) if k in ORDER else 99):
        body.append(f'<tr class="grp"><td colspan="5">{escape(kind)} ({len(by[kind])})</td></tr>')
        for r in sorted(by[kind], key=lambda r: (not r["emails"], r["name"].lower())):
            n += 1
            mails = "".join(f'<div>{escape(e)}{escape(star)}</div>' for e, star in r["emails"]) or '<span class="none">Not found</span>'
            phone = escape(r["phone"]) if r["phone"] else '<span class="none">Not found</span>'
            mark = '<span class="ok">Sent 14 Dec</span>' if r["sent"] else ""
            body.append(f'<tr><td class="no">{n}</td><td class="nm">{escape(r["name"])}</td><td>{mails}</td>'
                        f'<td class="ph">{phone}</td><td>{mark}</td></tr>')
    with_mail = sum(1 for r in items if r["emails"])
    with_phone = sum(1 for r in items if r["phone"])
    items = items_all
    extra = ""
    if bare:
        extra = ('<h2 class="sub">Other colleges on the CSJM University list ({}): no email or phone found yet</h2><ul class="names">{}</ul>'
                 .format(len(bare), "".join("<li>%s</li>" % escape(r["name"]) for r in bare)))
    return f"""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>DeepSetu AI Technologies: Kanpur college directory</title>
<style>
@page {{ size: A4; margin: 0 0 9mm 0 }}
* {{ box-sizing: border-box }}
body {{ margin: 0; font-family: "Segoe UI", sans-serif; font-size: 8.6pt; color: #14213d; -webkit-print-color-adjust: exact; print-color-adjust: exact }}
.hero {{ background: #081a45; color: #fff; padding: 11mm 14mm 8mm; position: relative; page-break-after: avoid }}
.hero img {{ height: 17mm; display: block }}
.hero h1 {{ font: 700 21pt Bahnschrift, "Segoe UI", sans-serif; margin: 6mm 0 1mm }}
.hero p {{ margin: 0; color: #cfd9f2; font-size: 9.5pt }}
.hero:after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 1.6mm; background: #f4a800 }}
.stats {{ display: flex; gap: 6mm; padding: 5mm 14mm 2mm }}
.stats div {{ border-left: 1.2mm solid #f4a800; padding-left: 3mm }}
.stats b {{ display: block; font: 700 16pt Bahnschrift, sans-serif; color: #081a45 }}
.stats span {{ font-size: 8pt; color: #4a5a7a }}
table {{ width: 100%; border-collapse: collapse; margin: 3mm 0 0 }}
.wrap {{ padding: 0 14mm 12mm }}
thead th {{ background: #0b52c4; color: #fff; text-align: left; font-weight: 600; padding: 2.2mm 2mm; font-size: 8.4pt }}
thead {{ display: table-header-group }}
tr {{ break-inside: avoid }}
td {{ padding: 1.8mm 2mm; border-bottom: .2mm solid #d6deef; vertical-align: top }}
tr:nth-child(even) td {{ background: #f3f6fc }}
tr.grp td {{ background: #081a45 !important; color: #f4a800; font: 700 9.2pt Bahnschrift, sans-serif; padding: 2mm; border: 0 }}
.no {{ width: 8mm; color: #6b7a99 }}
.nm {{ width: 56mm; font-weight: 600; color: #081a45 }}
.ph {{ width: 30mm; white-space: nowrap }}
td:last-child {{ width: 20mm }}
.none {{ color: #9aa6c2 }}
.ok {{ color: #137a3d; font-weight: 600; white-space: nowrap }}
.sub {{ font: 700 10pt Bahnschrift, sans-serif; color: #081a45; margin: 6mm 0 2mm; border-bottom: .5mm solid #f4a800; padding-bottom: 1mm; break-after: avoid }}
.names {{ columns: 2; column-gap: 8mm; margin: 0; padding-left: 4mm; font-size: 8pt }}
.names li {{ break-inside: avoid; margin: .6mm 0 }}
.note {{ margin-top: 4mm; font-size: 7.8pt; color: #4a5a7a }}
</style>
<section class="hero"><img src="{assets['dark']}" alt="DeepSetu AI Technologies">
<h1>Kanpur college directory</h1><p>Name, email and contact number of colleges in Kanpur. Prepared {today}.</p></section>
<div class="stats"><div><b>{len(items)}</b><span>colleges</span></div><div><b>{with_mail}</b><span>with an email</span></div>
<div><b>{with_phone}</b><span>with a phone number</span></div></div>
<div class="wrap"><table><thead><tr><th>No</th><th>College</th><th>Email</th><th>Phone</th><th>Mailed</th></tr></thead>
<tbody>{''.join(body)}</tbody></table>
{extra}<p class="note">* Email from a listing website or the DeepSetu directory, not read on the college's own site. Confirm before relying on it.
Phones are the office or helpline numbers the colleges publish. DeepSetu AI Technologies, hr@deepsetuai.in, +91 91319 72687, deepsetuai.in. Internal use.</p></div>
</html>"""


def main():
    items = rows()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        assets = {"dark": b.small_logo("logo_dark_alpha.png", 1100, tmp)}
        html_file = pathlib.Path(tmp) / "dir.html"
        html_file.write_text(page(items, assets), encoding="utf-8")
        OUT.unlink(missing_ok=True)
        subprocess.run([b.EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}\\edge", "--no-pdf-header-footer",
                        f"--print-to-pdf={OUT}", html_file.as_uri()], check=True, capture_output=True, timeout=120)
    print(len(items), "colleges ->", OUT.relative_to(b.ROOT), OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()

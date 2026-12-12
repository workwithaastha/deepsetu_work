"""Build a five-day send plan for the best 100 colleges, as an Excel file for the team.

Usage: uv run --with openpyxl python tools/build_send_plan.py [first Monday, YYYY-MM-DD]
Reads site/data/data.js (run build_site_data.py first). Nothing is sent. The output is gitignored.
"""
import datetime
import json
import os
import re
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "DeepSetu_First_Week_Plan.xlsx")
PER_DAY, DAYS = 20, 5
TRUST = {"high": 0, "medium": 1}
# National institutes run their own training; they are not a first-week target.
SKIP = re.compile(r"\b(IIT|IIIT|IIM|NIT)\b|Indian Institute of|National Institute of Technology", re.I)


def role_order(role):
    for i, pattern in enumerate(("placement|tnp|training", "director|principal|dean", "registrar|info|general")):
        if re.search(pattern, role, re.I):
            return i
    return 3


def pick(data):
    """The colleges with a trustworthy official-domain address, best first, one per address domain."""
    contacts = {}
    for c in data["contacts"]:
        if not c["personal"] and c["confidence"] in TRUST:
            contacts.setdefault(c["institution"], []).append(c)
    chosen, domains = [], set()
    for d in sorted(data["drafts"], key=lambda d: (-d["score"], d["rank"], d["city"])):
        rows = contacts.get(d["institution"])
        if not rows or SKIP.search(d["name"]):
            continue
        best = min(rows, key=lambda c: (TRUST[c["confidence"]], role_order(c["role"]), c["email"]))
        domain = best["email"].split("@")[1]
        if domain in domains:
            continue
        domains.add(domain)
        chosen.append((d, best))
        if len(chosen) == PER_DAY * DAYS:
            break
    return chosen


def main(start):
    with open(os.path.join(ROOT, "site", "data", "data.js"), encoding="utf-8") as f:
        text = f.read()
    data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    phones = {c["college"]: c["phone"] for c in data["calls"] if c["phone"]}

    wb = Workbook()
    ws = wb.active
    ws.title = "Send plan"
    ws.append(["Day", "Date", "No.", "College", "City", "Type", "Send to", "Confidence", "Subject", "Message",
               "Phone", "Follow up on", "Sent?", "Reply", "Notes"])
    chosen = pick(data)
    for i, (d, c) in enumerate(chosen):
        day = start + datetime.timedelta(days=i // PER_DAY)
        ws.append([day.strftime("%A"), day, i + 1, d["name"], d["city"], d["segment"], c["email"], c["confidence"],
                   d["subject"], d["body"], phones.get(d["name"], ""), day + datetime.timedelta(days=7), "", "", ""])
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value, str) and cell.value.startswith("="):
                cell.data_type = "s"  # never let collected text run as a formula
            if isinstance(cell.value, datetime.date):
                cell.number_format = "DD MMM"
            cell.alignment = Alignment(vertical="top", wrap_text=cell.column_letter != "J")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DDDDDD")
    for letter, width in zip("ABCDEFGHIJKLMNO", (11, 9, 5, 44, 12, 22, 36, 11, 44, 40, 24, 12, 7, 20, 24)):
        ws.column_dimensions[letter].width = width
    for r in range(2, ws.max_row + 1):
        ws.row_dimensions[r].height = 30  # keeps long messages from stretching the rows
    ws.freeze_panes = "E2"
    ws.auto_filter.ref = ws.dimensions

    rules = wb.create_sheet("Before sending")
    for line in ["Send from hr@deepsetuai.in, one college per mail. Do not use BCC lists.",
                 "Day 1: first send one test to your own Gmail. Open 'Show original' and check SPF, DKIM and DMARC say PASS.",
                 "Spread the 20 mails over the day. Attach nothing in the first mail.",
                 "Open the college website for any 'medium' address before sending.",
                 "If more than 3 mails bounce in a day, stop and check the addresses.",
                 "If a college asks you to stop, mark it and never mail it again.",
                 "Follow up once, after 7 days, only if there was no reply."]:
        rules.append([line])
    rules.column_dimensions["A"].width = 110
    wb.save(OUT)
    print(f"{len(chosen)} colleges from {start:%d %b %Y}:", dict(__import__("collections").Counter(d["city"] for d, _ in chosen)))
    print("confidence:", dict(__import__("collections").Counter(c["confidence"] for _, c in chosen)))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        first = datetime.date.fromisoformat(sys.argv[1])
    else:
        today = datetime.date.today()
        first = today + datetime.timedelta(days=7 - today.weekday())  # next Monday
    main(first)

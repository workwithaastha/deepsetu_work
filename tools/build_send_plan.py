"""Make a day-by-day send plan for the mail drafts in pdf/mail/.

Usage: python tools/build_send_plan.py [start-date YYYY-MM-DD] [per-day]
Writes pdf/mail/send_plan.csv, pdf/mail/send_plan.md and site/data/plan.js (college names only, for the site). Sundays are skipped. Mails to one
organisation's domain are never sent on the same day (free mail domains are exempt).
Nothing is sent: a human imports each day's files into Drafts and presses Send.
"""
import csv
import datetime as dt
import json
import pathlib
import sys

import build_mail

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAIL = ROOT / "pdf" / "mail"
FREE = {"gmail.com", "yahoo.com", "yahoo.co.in", "rediffmail.com"}
CITIES = ["Kanpur", "Lucknow", "Ghaziabad", "Noida", "Varanasi", "Prayagraj", "Meerut", "Gorakhpur", "Bareilly", "Agra", "Mathura", "Moradabad", "Aligarh",
          "Jhansi", "Muzaffarnagar", "Saharanpur", "Sultanpur", "Ayodhya", "Amethi", "Raebareli",
          "Mainpuri", "Banda", "Hapur", "Rampur", "Azamgarh", "Jaunpur"]
TYPES = ["Technical", "Mixed", "Management", "General", "Women's", "Industry", "Education", "Law", "Unknown"]
# Colleges already mailed (pdf/mail/sent_log.csv) are left out of the plan by name.
SENT = set()


def rank(folder):
    city, kind = folder.split("/")
    return CITIES.index(city), TYPES.index(kind) if kind in TYPES else 99


def main(start, per_day):
    items = []
    with open(MAIL / "sent_log.csv", encoding="utf-8-sig") as f:
        mailed = {build_mail.NAMES.get(r["College"], r["College"]) for r in csv.DictReader(f) if r["Sent on"]}
    folders = [f"{c.name}/{k.name}" for c in MAIL.iterdir() if c.is_dir() and c.name in CITIES
               for k in c.iterdir() if k.is_dir() and (k / "recipients.csv").exists()]
    for name in sorted((f for f in folders if f not in SENT), key=rank):
        folder = MAIL / name
        city, kind = name.split("/")
        with open(folder / "recipients.csv", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if row["College"] in mailed:
                    continue
                items.append({"city": city, "type": kind, "college": row["College"], "to": row["To"],
                              "cc": row["Cc"], "file": f"{name}/{row['Mail file']}",
                              "domain": row["To"].split("@")[1]})
    queue, day, plan = list(items), start, []
    used = {}  # domain -> last day used
    while queue:
        if day.weekday() == 6:
            day += dt.timedelta(days=1)
            continue
        today = []
        # Shared-domain mails go first, so they do not pile up at the end of the plan.
        count = {}
        for it in queue:
            count[it["domain"]] = count.get(it["domain"], 0) + 1
        shared = [it for it in queue if count[it["domain"]] > 1 and it["domain"] not in FREE]
        for it in shared + [x for x in queue if x not in shared]:
            if len(today) == per_day:
                break
            last = used.get(it["domain"])
            if it["domain"] not in FREE and last and (day - last).days < 1:
                continue
            today.append(it)
            queue.remove(it)
            used[it["domain"]] = day
        plan += [(day, it) for it in today]
        day += dt.timedelta(days=1)

    with open(MAIL / "send_plan.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["Day", "Date", "No", "City", "Type", "College", "To", "Cc", "Mail file", "Sent"])
        days = sorted({d for d, _ in plan})
        for d, it in plan:
            n = [x for x in plan if x[0] == d].index((d, it)) + 1
            out.writerow([days.index(d) + 1, f"{d:%a %d %b %Y}", n, it["city"], it["type"], it["college"],
                          it["to"], it["cc"], it["file"], ""])
    lines = [f"# Send plan: {len(plan)} mails over {len(days)} days ({per_day} a day, no Sundays)", "",
             "Brochure only. Send a college its proposal only after it replies.", "",
             "| Day | Date | Mails | Cities and types |", "|---|---|---|---|"]
    for i, d in enumerate(days, 1):
        todays = [it for x, it in plan if x == d]
        groups = []
        for it in todays:
            g = f"{it['city']} {it['type']}"
            if g not in groups:
                groups.append(g)
        names = [it["city"] + " " + it["type"] for it in todays]
        parts = ", ".join("%s (%d)" % (g, names.count(g)) for g in groups)
        lines.append("| %d | %s | %d | %s |" % (i, d.strftime("%a %d %b"), len(todays), parts))
    lines += ["", "Follow-up on Mon 21 Dec 2026: the 19 Kanpur colleges mailed on 14 Dec, those with no reply."]
    # The site shows names, never addresses. Ids match the tracker's, so marks line up.
    ids = {build_mail.NAMES.get(d["name"], d["name"]): d["id"] for d in build_mail.data()["drafts"]}
    with open(MAIL / "sent_log.csv", encoding="utf-8-sig") as f:
        followup = [r["College"] for r in csv.DictReader(f) if r["Sent on"]]
    site = {"perDay": per_day, "days": [
        {"n": i, "date": f"{d:%Y-%m-%d}", "colleges": [
            {"id": ids.get(it["college"], ""), "name": it["college"], "city": it["city"], "type": it["type"]}
            for x, it in plan if x == d]} for i, d in enumerate(days, 1)],
        "followup": {"date": "2026-12-21", "colleges": [
            {"id": ids.get(n, ""), "name": n} for n in followup]}}
    missing = [c["name"] for day in site["days"] for c in day["colleges"] if not c["id"]]
    if missing:
        sys.exit(f"No tracker id for: {missing}")
    (ROOT / "site" / "data" / "plan.js").write_text("window.PLAN = " + json.dumps(site, ensure_ascii=False) + ";\n", encoding="utf-8")
    (MAIL / "send_plan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    s = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date(2026, 12, 19)
    main(s, int(sys.argv[2]) if len(sys.argv) > 2 else 20)

"""Generate site/data/data.js from the CSV files and the report builder's templates.

Usage: uv run --with reportlab python tools/build_site_data.py
(reportlab is only needed because build_report.py imports it; nothing is rendered.)
"""
import csv
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
spec = importlib.util.spec_from_file_location("build_report", os.path.join(ROOT, "tools", "build_report.py"))
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)

FREE = ("gmail.com", "yahoo.com", "yahoo.in", "hotmail.com", "outlook.com", "rediffmail.com")


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_optional(name):
    return read(name) if os.path.exists(os.path.join(ROOT, name)) else []


# Colleges researched in other districts: institution, city, segment, descriptor, website, phone.
districts = read_optional("district_colleges.csv")
DISTRICT_SEG = {r["institution"]: r["segment"] for r in districts}


def seg_of(name):
    if name in DISTRICT_SEG:
        return DISTRICT_SEG[name]
    if name in br.INFO:
        return br.INFO[name][0]
    u = name.upper()
    if re.search(r"LAW|VIDHI", u):
        return "law"
    if re.search(r"GIRLS|MAHILA|BALIKA|S\.N\. SEN", u):
        return "women"
    if re.search(r"MANAGEMENT|BUSINESS|PROFESSIONAL", u):
        return "mgmt"
    if re.search(r"TECHNOLOGY|ENGINEERING|HBTU|PSIT|MPGI|APOLLO|ALLENHOUSE", u):
        return "tech"
    if re.search(r"GROUP|VISION|AXIS|NARAINA|GOEL|AMITY|RAMA|BBD|BABU", u):
        return "mixed"
    return "general"


def label(seg):
    return br.SEG_LABEL[seg]


master = read("outreach_master.csv")
placement = read("placement_contacts.csv")

contacts = {}
for r in master:
    if r["institution"].startswith("Unassigned"):
        continue  # unidentified private individual: kept out of the site
    e = r["email"].strip().lower()
    contacts[e] = {
        "institution": r["institution"], "city": r["city"], "email": e, "role": r["role"],
        "personal": e.endswith(FREE), "confidence": "unverified",
        "source": "DeepSetu directory PDF", "sourceUrl": "", "note": "From your directory PDF; not independently verified.",
        "segment": label(seg_of(r["institution"])),
    }
no_email = []
for r in placement:
    e = (r["email"] or "").strip().lower()
    if not e:
        no_email.append({"institution": r["institution"], "city": r["city"], "note": r["note"],
                         "sourceUrl": r["source_url"], "confidence": r["confidence"]})
        continue
    if e in contacts:
        c = contacts[e]
        c["confidence"] = r["confidence"]
        c["source"] = r["source_type"]
        c["sourceUrl"] = r["source_url"]
        c["note"] = r["note"]
        if r["role"] and c["role"] in ("named_or_other", "info"):
            c["role"] = r["role"]
    else:
        contacts[e] = {
            "institution": r["institution"], "city": r["city"], "email": e, "role": r["role"],
            "personal": e.endswith(FREE), "confidence": r["confidence"],
            "source": r["source_type"], "sourceUrl": r["source_url"], "note": r["note"],
            "segment": label(seg_of(r["institution"])),
        }

def display_name(name):
    """Drop research remarks such as "(CSJMU list)" from names used inside messages."""
    return re.sub(r"\s*\((?:CSJMU list|name to confirm)\)", "", name).strip()


by_inst = {}
for c in contacts.values():
    by_inst.setdefault(c["institution"], []).append(c)

drafts = []
for name in sorted(by_inst, key=lambda n: (by_inst[n][0]["city"], n)):
    rows = by_inst[name]
    seg = seg_of(name)
    subject, body = br.tailored_email(display_name(name), seg).split("\n\n", 1)
    drafts.append({
        "id": "d-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
        "institution": name, "name": display_name(name), "city": rows[0]["city"], "segment": label(seg),
        "to": [r["email"] for r in rows],
        "hasPersonal": any(r["personal"] for r in rows),
        "subject": subject.replace("Subject: ", "", 1), "body": body.strip(),
    })

# Priority within each city: likely demand first, then how reachable the college is.
SEG_SCORE = {"tech": 5, "mgmt": 4, "mixed": 4, "general": 2, "women": 2, "edu": 1, "law": 1, "health": 1}
WHY = {5: "technical college", 4: "management or multi-course", 2: "degree college", 1: "specialised college"}
for d in drafts:
    rows = by_inst[d["institution"]]
    seg = seg_of(d["institution"])
    score = SEG_SCORE.get(seg, 2)
    why = [WHY.get(score, "college")]
    if any(not r["personal"] for r in rows):
        score += 2
        why.append("official domain email")
    if any(r["confidence"] == "high" for r in rows):
        score += 2
        why.append("seen on college website")
    if any(re.search(r"placement|director|principal|dean", r["role"], re.I) for r in rows):
        score += 2
        why.append("decision-maker or placement address")
    d["score"] = score
    d["why"] = ", ".join(why)
for city in {d["city"] for d in drafts}:
    ranked = sorted((d for d in drafts if d["city"] == city), key=lambda d: (-d["score"], d["institution"]))
    for i, d in enumerate(ranked, 1):
        d["rank"] = i

csjmu = read("kanpur_csjmu_names.csv")
calls = []
order = {"tech": 0, "mgmt": 1, "law": 2, "edu": 3, "health": 4, "women": 5, "general": 6}
tmp = []
for r in csjmu:
    seg = br.classify_csjmu(r["institution_raw"])
    tmp.append((order[seg], r["institution_raw"], r["district"], seg))
for d in districts:
    seg = d["segment"] if d["segment"] in br.CALL_OPEN else "general"
    tmp.append((order[seg], d["institution"], d["city"], seg))
DISTRICT_PHONE = {d["institution"]: d["phone"] for d in districts}
tmp.sort(key=lambda x: (x[0], x[1]))
for i, (_, name, dist, seg) in enumerate(tmp, 1):
    calls.append({
        "id": "c-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"), "priority": i, "college": name,
        "district": dist, "segment": label(seg), "segmentKey": seg,
        "locality": "" if name in DISTRICT_PHONE else br.locality(name),
        "phone": DISTRICT_PHONE[name] if name in DISTRICT_PHONE else br.phone_for(name),
        "script": br.call_script(seg),
    })

social = {}
for r in read_optional("social_links.csv"):
    item = social.setdefault(r["institution"], {"institution": r["institution"], "city": r["city"], "links": []})
    item["links"].append({"platform": r["platform"], "url": r["url"], "check": r["status"] == "check"})

meta = {
    "social": len(social), "cities": len(({c["city"] for c in contacts.values()} | {d["city"] for d in districts}) - {"Unknown"}),
    "contacts": len(contacts), "institutions": len({c["institution"] for c in contacts.values()}),
    "personal": sum(1 for c in contacts.values() if c["personal"]),
    "calls": len(calls), "callsWithPhone": sum(1 for c in calls if c["phone"]),
    "drafts": len(drafts), "noEmail": len(no_email),
}
data = {"meta": meta, "contacts": sorted(contacts.values(), key=lambda c: (c["city"], c["institution"], c["email"])),
        "noEmail": no_email, "drafts": drafts, "calls": calls,
        "social": sorted(social.values(), key=lambda x: (x["city"], x["institution"])),
        "templates": br.TEMPLATES,
        "sender": {"name": "Astha Shuka", "title": "HR Manager", "email": "hr@deepsetuai.in", "phone": "+91 91319 72687"}}

out = os.path.join(ROOT, "site", "data")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "data.js"), "w", encoding="utf-8") as f:
    f.write("window.DATA = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n")
print(meta)

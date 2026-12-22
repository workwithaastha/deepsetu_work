"""Merge district research files into the local CSVs.

Usage: python tools/import_districts.py <folder with <district>.json files>

Each file is a list of {name, type, website, phone, emails[], social[]}. Entries are validated,
so a bad email or a link on the wrong domain is dropped and reported rather than published.
Imports only add: rows already held for a district are kept, and a college already held gains only new emails.
"""
import csv
import json
import os
import re
import sys
from urllib.parse import urlsplit, urlunsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CITY = {"lucknow": "Lucknow", "noida": "Noida", "ghaziabad": "Ghaziabad", "prayagraj": "Prayagraj", "varanasi": "Varanasi",
        "agra": "Agra", "meerut": "Meerut", "gorakhpur": "Gorakhpur", "bareilly": "Bareilly",
        "mathura": "Mathura", "moradabad": "Moradabad", "aligarh": "Aligarh",
        "jhansi": "Jhansi", "muzaffarnagar": "Muzaffarnagar", "saharanpur": "Saharanpur", "sultanpur": "Sultanpur",
        "ayodhya": "Ayodhya", "amethi": "Amethi", "raebareli": "Raebareli",
        "azamgarh": "Azamgarh", "kanpur": "Kanpur", "mainpuri": "Mainpuri", "banda": "Banda", "hapur": "Hapur", "rampur": "Rampur", "jaunpur": "Jaunpur"}
# Hand-collected rows exist for these cities, so an import only adds to them.
ADD_ONLY = set(CITY.values())  # from 22 Dec 2026 every import only adds: earlier rows are kept
TYPES = {"tech", "mgmt", "general", "mixed", "women", "law", "edu", "health"}
HOSTS = {"linkedin": ("linkedin.com",), "instagram": ("instagram.com",), "facebook": ("facebook.com", "fb.com"),
         "x": ("x.com", "twitter.com"), "youtube": ("youtube.com", "youtu.be")}
EMAIL = re.compile(r"^[a-z0-9][a-z0-9._+-]*@[a-z0-9-]+(\.[a-z0-9-]+)+$")


# Sites found carrying spam or redirecting elsewhere. Never link to them.
UNSAFE_HOSTS = ("akpgc.in", "adc-au.in", "monirba.com", "kulbhaskarpgcollege.com", "bvpgc.co.in", "bareillycollege.org", "rajsms.org", "davpgcgkp.org", "davpgcollegegkp.com", "shiacollege.org")


def read(name, fields):
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: r.get(k, "") for k in fields} for r in csv.DictReader(f)]


def write(name, fields, rows):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def clean_url(url):
    """Return an http(s) URL without tracking parameters, or "" if it is not one."""
    p = urlsplit((url or "").strip())
    if p.scheme not in ("http", "https") or not p.netloc:
        return ""
    host = p.netloc.lower().split(":")[0]
    if any(host == h or host.endswith("." + h) for h in UNSAFE_HOSTS):
        return ""
    query = p.query if p.path.endswith("profile.php") else ""
    return urlunsplit((p.scheme, p.netloc, p.path, query, ""))


def social_url(platform, url):
    url = clean_url(url)
    if not url:
        return ""
    p = urlsplit(url)
    host = p.netloc.lower().split(":")[0]
    if not any(host == h or host.endswith("." + h) for h in HOSTS.get(platform, ())):
        return ""
    if p.path.strip("/") == "":
        return ""  # bare platform home page
    return urlunsplit(("https", p.netloc, p.path, p.query, ""))


def main(folder):
    d_fields = ["institution", "city", "segment", "website", "phone"]
    p_fields = ["institution", "city", "email", "role", "source_url", "source_type", "confidence", "note"]
    s_fields = ["institution", "city", "platform", "url", "status", "source_site"]

    files = [f for f in sorted(os.listdir(folder)) if f.endswith(".json") and f[:-5] in CITY]
    cities = {CITY[f[:-5]] for f in files} - ADD_ONLY
    districts = [r for r in read("district_colleges.csv", d_fields) if r["city"] not in cities]
    contacts = [r for r in read("placement_contacts.csv", p_fields) if r["city"] not in cities]
    social = [r for r in read("social_links.csv", s_fields) if r["city"] not in cities]

    seen_names = {r["institution"].lower() for r in districts + contacts}
    seen_emails = {r["email"].strip().lower() for r in contacts if r["email"]}
    seen_emails |= {r["email"].strip().lower() for r in read("outreach_master.csv", ["email"])}
    dropped = []
    seen_social = {(r["institution"].lower(), r["url"]) for r in social}
    # Institutions an ADD_ONLY city already has: new details attach to them under the same name.
    known = {(r["city"], r["institution"].lower())
             for r in districts + contacts + read("outreach_master.csv", ["institution", "city"])
             if r["city"] in ADD_ONLY}

    for fname in files:
        city = CITY[fname[:-5]]
        with open(os.path.join(folder, fname), encoding="utf-8-sig") as f:
            items = json.load(f)
        n_col = n_mail = n_soc = 0
        for it in items:
            name = " ".join(str(it.get("name", "")).split())
            if not name:
                continue
            existing = (city, name.lower()) in known
            if not existing and name.lower() in seen_names:
                name = f"{name}, {city}"
                if name.lower() in seen_names:
                    continue
            seen_names.add(name.lower())
            seg = it.get("type") if it.get("type") in TYPES else "general"
            site = clean_url(it.get("website"))
            phone = " ".join(str(it.get("phone", "")).split())
            if phone and not re.fullmatch(r"[0-9+()/ ,.-]{6,60}", phone):
                dropped.append(f"{city}: phone {phone!r}")
                phone = ""
            if not existing:
                districts.append({"institution": name, "city": city, "segment": seg, "website": site, "phone": phone})
                n_col += 1
            for e in it.get("emails") or []:
                addr = str(e.get("email", "")).strip().lower().rstrip(".")
                if not EMAIL.match(addr) or "@www." in addr:
                    dropped.append(f"{city}: email {addr!r}")
                    continue
                if addr in seen_emails:
                    # An address held from a listing site, now seen on the college's own page.
                    for r in contacts:
                        if city in ADD_ONLY and r["email"].lower() == addr and r["confidence"] != "high" and e.get("source") == "official":
                            r.update(source_url=clean_url(e.get("source_url")) or site, source_type="official website",
                                     confidence="high", note="Published on the college's own website.")
                    continue
                seen_emails.add(addr)
                # "check": on the college site, but read from a search excerpt or decoded from a protected page.
                source_type, confidence, note = {
                    "official": ("official website", "high", "Published on the college's own website."),
                    "check": ("official website", "medium", "From the college site, but not read directly; compare by eye."),
                }.get(e.get("source"), ("third-party listing", "low", "From a listing site; confirm first."))
                contacts.append({
                    "institution": name, "city": city, "email": addr, "role": str(e.get("role") or "info"),
                    "source_url": clean_url(e.get("source_url")) or site,
                    "source_type": source_type, "confidence": confidence, "note": note,
                })
                n_mail += 1
            for s in it.get("social") or []:
                platform = str(s.get("platform", "")).lower()
                url = social_url(platform, s.get("url"))
                if not url:
                    dropped.append(f"{city}: social {s.get('url')!r}")
                    continue
                if (name.lower(), url) in seen_social:
                    continue
                seen_social.add((name.lower(), url))
                check = bool(s.get("check")) or "/share/" in url or "/in/" in url
                social.append({"institution": name, "city": city, "platform": platform, "url": url,
                               "status": "check" if check else "official", "source_site": site})
                n_soc += 1
        print(f"{city}: {n_col} colleges, {n_mail} emails, {n_soc} social links")

    write("district_colleges.csv", d_fields, districts)
    write("placement_contacts.csv", p_fields, contacts)
    write("social_links.csv", s_fields, social)
    print(f"dropped {len(dropped)} invalid values")
    for line in dropped[:40]:
        print("  ", line)


if __name__ == "__main__":
    main(sys.argv[1])

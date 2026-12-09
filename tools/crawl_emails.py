"""Collect role-based contact emails published on institutions' own sites.

Usage: python -I tools/crawl_emails.py outreach_master.csv discovered_emails.csv

Reads institutional domains from the master CSV, visits only each site's
home/contact/placement pages, and keeps emails that sit on the site's own domain.
"""
import csv
import re
import ssl
import sys
import time
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
HDR = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}
PATHS = ["", "/contact", "/contact-us", "/contactus", "/contact.php", "/about-us", "/placement", "/training-placement"]
EM = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def get(url):
    try:
        req = urllib.request.Request(url, headers=HDR)
        return urllib.request.urlopen(req, timeout=12, context=CTX).read(400000).decode("utf-8", "ignore")
    except Exception:
        return ""


def deobfuscate(text):
    text = re.sub(r"\s*[\[(]\s*at\s*[\])]\s*", "@", text, flags=re.I)
    return re.sub(r"\s*[\[(]\s*dot\s*[\])]\s*", ".", text, flags=re.I)


def base_domain(d):
    parts = d.split(".")
    n = 3 if d.endswith((".ac.in", ".edu.in", ".org.in", ".co.in")) else 2
    return ".".join(parts[-n:])


def main(src, dst):
    domains = {}
    for r in csv.DictReader(open(src, encoding="utf-8")):
        if r["address_type"] != "institutional_domain":
            continue
        d = r["email"].split("@")[1]
        if d.endswith(("gov.in", "nic.in")):
            continue
        domains.setdefault(base_domain(d), r["institution"])

    rows = []
    for d, inst in domains.items():
        host = ""
        html = ""
        for h in (f"https://www.{d}", f"https://{d}"):
            html = get(h)
            if html:
                host = h
                break
        if not host:
            print("no-site", d)
            continue
        found = {}
        for p in PATHS:
            page = html if p == "" else get(host + p)
            for e in EM.findall(deobfuscate(page)):
                e = e.lower().strip(".")
                if e.endswith(d) and not e.endswith((".png", ".jpg", ".gif", ".webp")):
                    found.setdefault(e, host + p)
            time.sleep(0.4)
        rows += [[inst, e, u] for e, u in found.items()]
        print(d, len(found))

    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["institution", "email", "found_on_url"])
        w.writerows(rows)
    print("total", len(rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

"""Make ready-to-import mail files, one per college, with its brochure attached.

Usage: uv run --with pillow --with segno --with reportlab python tools/build_mail.py Kanpur Technical
Writes pdf/mail/<City>_<Type>/*.eml, one zip of them, and recipients.csv. Nothing is sent:
import the zip into the Drafts folder of hr@deepsetuai.in, check each mail, and press Send.
"""
import csv
import json
import re
import sys
import zipfile
from email.message import EmailMessage
from email.utils import formatdate
from html import escape

import build_brochure as brochure

ROOT = brochure.ROOT
SENDER = "Astha Shuka <hr@deepsetuai.in>"
ATTACHED = "I have attached a short brochure prepared for {name}."
# Directory labels that would read badly in a letter or on a cover.
NAMES = {"VSEF institutions / group": "VSEF Group of Institutions",
         "Goel Institute / Goel Group": "Goel Group of Institutions",
         "Shri Ramswaroop Memorial group / SRMBS": "Shri Ramswaroop Memorial Group of Institutions",
         "Babu Banarasi Das (BBD) group": "Babu Banarasi Das Group of Institutions",
         "I.T.S - Institute of Technology & Science / School of Management, Mohan Nagar (PG)": "I.T.S School of Management, Mohan Nagar",
         "Kashi Institute of Technology (incl. Kashi Institute of Pharmacy)": "Kashi Institute of Technology",
         "ICAR-Indian Veterinary Research Institute (Deemed University), Izatnagar": "ICAR-Indian Veterinary Research Institute, Izatnagar",
         "Rajshree Group of Institutions (Rajshree Institute of Management & Technology)": "Rajshree Group of Institutions",
         "IAMR Group of Institutions (Institute of Advanced Management and Research)": "IAMR Group of Institutions",
         "INMANTEC Institutions (Integrated Academy of Management and Technology)": "INMANTEC Institutions"}
# Where the listed address cannot receive mail: the one on the college's own website.
ADDRESS = {"Yashraj Institute of Professional Studies": "yashrajcollege@gmail.com"}


def data():
    text = (ROOT / "site" / "data" / "data.js").read_text(encoding="utf-8")
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def recipients(contacts):
    """Placement office in To and the head of the institute in CC; else the best official address."""
    trust = {"high": 0, "medium": 1, "unverified": 2, "low": 3}
    official = [c for c in contacts if not c["personal"]] or contacts

    def best(test):
        # A shared office address beats a named person's.
        found = sorted((c for c in official if test(c)),
                       key=lambda c: ("named faculty" in c["role"], trust[c["confidence"]], c["email"]))
        return found[0]["email"] if found else None

    placement = best(lambda c: c["role"].startswith("placement") or re.search(r"tnp|placement", c["email"]))
    head = best(lambda c: c["role"] in ("director", "principal", "vice_chancellor"))
    to = placement or head or best(lambda c: c["role"] == "info") or best(lambda c: True)
    return to, head if head != to else None


def readable(draft):
    old = draft["name"]
    new = NAMES.get(old, old)
    return dict(draft, name=new, subject=draft["subject"].replace(old, new), body=draft["body"].replace(old, new))


def body_text(draft):
    marker = "\n\nWe would love to hear from you"
    assert marker in draft["body"], draft["name"]
    return draft["body"].replace(marker, "\n\n" + ATTACHED.format(name=draft["name"]) + marker, 1)


def body_html(text, name):
    lines = []
    for line in text.split("\n"):
        line = escape(line)
        if line.startswith(f"For {escape(name)},"):
            line = line.replace(escape(name), f"<b>{escape(name)}</b>", 1)
        line = re.sub(r"^- ([^:]+:)", r"- <b>\1</b>", line)
        lines.append(line.replace("free first discussion", "<b>free first discussion</b>"))
    return '<div style="font-family:Arial,sans-serif;font-size:14px">' + "<br>".join(lines) + "</div>"


def message(draft, to, cc, pdf):
    mail = EmailMessage()
    mail["From"], mail["To"] = SENDER, to
    if cc:
        mail["Cc"] = cc
    mail["Subject"] = draft["subject"]
    mail["Date"] = formatdate(localtime=True)
    mail["X-Unsent"] = "1"  # opens as an unsent message in desktop mail apps
    text = body_text(draft)
    mail.set_content(text)
    mail.add_alternative(body_html(text, draft["name"]), subtype="html")
    mail.add_attachment(pdf.read_bytes(), maintype="application", subtype="pdf", filename=pdf.name)
    return mail


def main(city, segment):
    d = data()
    chosen = sorted((x for x in d["drafts"] if x["city"] == city and x["segment"] == segment),
                    key=lambda x: x["rank"])
    if not chosen:
        sys.exit(f"No colleges for {city} / {segment}")
    folder = ROOT / "pdf" / "mail" / f"{city}_{segment.split()[0]}"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.eml"):
        old.unlink()

    rows, files = [], []
    for number, draft in enumerate(map(readable, chosen), 1):
        slug = re.sub(r"[^A-Za-z0-9]+", "_", draft["name"]).strip("_")
        pdf = folder / f"DeepSetu_Brochure_{slug}.pdf"
        pdf.unlink(missing_ok=True)
        brochure.build(draft, pdf)
        if not pdf.exists():
            sys.exit(f"No brochure for {draft['name']}")
        contacts = [c for c in d["contacts"] if c["institution"] == draft["institution"]]
        to, cc = recipients(contacts)
        level = {c["email"]: c["confidence"] for c in contacts}
        if draft["name"] in ADDRESS:
            to, cc = ADDRESS[draft["name"]], None
            level[to] = "high"
        path = folder / f"{number:02d}_{slug}.eml"
        path.write_bytes(bytes(message(draft, to, cc, pdf)))
        files.append(path)
        rows.append([number, draft["name"], to, level[to], cc or "", level.get(cc, ""), path.name])
        print(f"{number}. {draft['name']}\n   To: {to} ({level[to]})" + (f"\n   Cc: {cc} ({level[cc]})" if cc else ""))

    with open(folder / "recipients.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["No", "College", "To", "Confidence", "Cc", "Cc confidence", "Mail file"])
        out.writerows(rows)
    with zipfile.ZipFile(folder / "import_to_drafts.zip", "w") as z:
        for path in files:
            z.write(path, path.name)
    print(f"{len(files)} mail files in {folder.relative_to(ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

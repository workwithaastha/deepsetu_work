"""Make ready-to-import follow-up mails that carry the common proposal PDF.

Usage: uv run --with pillow --with segno --with reportlab python tools/build_proposal_mail.py
Reads pdf/mail/sent_log.csv (the colleges already mailed, with their To and Cc) and writes
pdf/mail/Proposal_Kanpur/*.eml, recipients.csv and import_to_drafts.zip. Nothing is sent:
import the zip into the Drafts folder of hr@deepsetuai.in, check each mail, and press Send.
"""
import csv
import re
import sys
import zipfile
from email.message import EmailMessage
from email.utils import formatdate

import build_mail as m
from build_report import SIGN

ROOT = m.ROOT
PDF = ROOT / "pdf" / "DeepSetu_Training_Placement_Proposal.pdf"
# Extra Cc where the first mail went to one address only; checked on the college's own website.
EXTRA_CC = {"Kanpur Institute of Technology (KIT)": "info@kit.ac.in"}
TEXT = """Dear Sir/Madam,

Further to our earlier mail, please find attached our proposal for an industry-oriented technical training and placement programme for 2nd, 3rd and 4th year students.

For {name}, the programme covers:
- Training: Generative AI and application development, advanced DSA, competitive programming, full stack development, data science and AI.
- Delivery: 3 months, on campus, customised to your students' skill levels.
- Outcomes: pre and post training assessment, certificates and placement preparation.

The fees are given in the proposal and are negotiable.

We would be glad to have a first discussion at a time that suits you.

{sign}"""


def clean(name):
    """Drop a bracketed short form: 'Harcourt Butler Technical University (HBTU)' reads better without it."""
    return re.sub(r"\s*\([^)]*\)", "", name).strip()


def main():
    if not PDF.exists():
        sys.exit("Build the proposal first: tools/build_proposal.py")
    folder = ROOT / "pdf" / "mail" / "Proposal_Kanpur"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.eml"):
        old.unlink()
    with open(ROOT / "pdf" / "mail" / "sent_log.csv", encoding="utf-8-sig") as f:
        sent = [r for r in csv.DictReader(f) if r["Sent on"]]

    rows, files = [], []
    for number, row in enumerate(sent, 1):
        name = m.NAMES.get(row["College"], clean(row["College"]))
        cc = row["Cc"] or EXTRA_CC.get(row["College"], "")
        mail = EmailMessage()
        mail["From"], mail["To"] = m.SENDER, row["To"]
        if cc:
            mail["Cc"] = cc
        mail["Subject"] = f"Training and placement programme for students of {name}"
        mail["Date"], mail["X-Unsent"] = formatdate(localtime=True), "1"
        text = TEXT.format(name=name, sign=SIGN)
        mail.set_content(text)
        mail.add_alternative(m.body_html(text, name), subtype="html")
        mail.add_attachment(PDF.read_bytes(), maintype="application", subtype="pdf", filename=PDF.name)
        slug = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
        path = folder / f"{number:02d}_{slug}.eml"
        path.write_bytes(bytes(mail))
        files.append(path)
        rows.append([number, name, row["To"], cc, path.name])
        print(f"{number}. {name}\n   To: {row['To']}" + (f"\n   Cc: {cc}" if cc else ""))

    with open(folder / "recipients.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["No", "College", "To", "Cc", "Mail file"])
        out.writerows(rows)
    with zipfile.ZipFile(folder / "import_to_drafts.zip", "w") as z:
        for path in files:
            z.write(path, path.name)
    print(f"{len(files)} mail files in {folder.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

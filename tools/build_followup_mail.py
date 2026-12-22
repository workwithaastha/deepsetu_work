"""Make follow-up mails for the colleges of one city that were already mailed, brochure attached.

Usage: uv run --with pillow --with segno --with reportlab python tools/build_followup_mail.py Kanpur
Reads pdf/mail/sent_log.csv (To, Cc and date sent) and the brochures built for the first mail.
Writes pdf/mail/Followup/<City>/*.eml, recipients.csv and import_to_drafts.zip. The proposal is
not attached: it goes out only after a college replies. Colleges with a reply noted in the log are
skipped. Nothing is sent.
"""
import csv
import datetime as dt
import sys
import zipfile
from email.message import EmailMessage
from email.utils import formatdate

import build_mail as m

ATTACHED = "I have attached the short brochure prepared for {name} again, so you have it at hand."


def main(city):
    d = m.data()
    mine = {x["name"] for x in map(m.readable, (x for x in d["drafts"] if x["city"] == city))}
    with open(m.ROOT / "pdf" / "mail" / "sent_log.csv", encoding="utf-8-sig") as f:
        sent = [r for r in csv.DictReader(f) if r["Sent on"] and not r["Reply"].strip()]
    brochures = sorted((m.ROOT / "pdf" / "mail").glob(f"{city}/*/*.eml"))
    attached = {}
    for path in brochures:
        from email import message_from_bytes, policy
        first = message_from_bytes(path.read_bytes(), policy=policy.default)
        for part in first.iter_attachments():
            attached[first["To"]] = (part.get_filename(), part.get_content())

    folder = m.ROOT / "pdf" / "mail" / "Followup" / city
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.eml"):
        old.unlink()
    rows, files = [], []
    for row in sent:
        name = m.NAMES.get(row["College"], row["College"])
        if name not in mine:
            continue
        if row["To"] not in attached:
            sys.exit(f"No brochure found for {name}")
        date = dt.date.fromisoformat(row["Sent on"])
        text = d["templates"]["followup"].replace("{college}", name)
        subject, body = text.split("\n\n", 1)
        body = body.replace("I wrote to you last week", f"I wrote to you on {date.day} {date:%B}")
        marker = "\n\nIf another person"
        body = body.replace(marker, "\n\n" + ATTACHED.format(name=name) + marker, 1)
        mail = EmailMessage()
        mail["From"], mail["To"] = m.SENDER, row["To"]
        if row["Cc"]:
            mail["Cc"] = row["Cc"]
        mail["Subject"] = subject.replace("Subject: ", "", 1)
        mail["Date"], mail["X-Unsent"] = formatdate(localtime=True), "1"
        mail.set_content(body)
        mail.add_alternative(m.body_html(body, name), subtype="html")
        filename, pdf = attached[row["To"]]
        mail.add_attachment(pdf, maintype="application", subtype="pdf", filename=filename)
        number = len(files) + 1
        path = folder / f"{number:02d}_{filename[len('DeepSetu_Brochure_'):-4]}.eml"
        path.write_bytes(bytes(mail))
        files.append(path)
        rows.append([number, name, row["To"], row["Cc"], path.name])

    with open(folder / "recipients.csv", "w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(["No", "College", "To", "Cc", "Mail file"])
        out.writerows(rows)
    with zipfile.ZipFile(folder / "import_to_drafts.zip", "w") as z:
        for path in files:
            z.write(path, path.name)
    print(f"{len(files)} follow-up mails in {folder.relative_to(m.ROOT)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

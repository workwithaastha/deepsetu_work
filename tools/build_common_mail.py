"""Make one mail with the common brochure and the common proposal attached.

Usage: uv run --with pillow --with segno --with reportlab python tools/build_common_mail.py someone@example.com
       uv run ... python tools/build_common_mail.py hina@kit.ac.in "Kanpur Institute of Technology" "Hina Siraj"
With a college name the mail carries that college's own brochure (built if missing) and names it; the
third argument is the person to greet. Writes pdf/mail/Common_<address>.eml.
Build the proposal first (build_proposal.py); without a college name also run build_brochure.py --common.
Nothing is sent: import the file into the Drafts folder of hr@deepsetuai.in, check it, and press Send.
"""
import re
import sys
from email.message import EmailMessage
from email.utils import formatdate

import build_mail as m
from build_report import SIGN

PDFS = [m.ROOT / "pdf" / "DeepSetu_Brochure_Common.pdf", m.ROOT / "pdf" / "DeepSetu_Training_Placement_Proposal.pdf"]
TEXT = """Dear {greet},

I am writing from DeepSetu AI Technologies Pvt. Ltd, which provides AI, software and cloud training for students and colleges, and supplies screened trainers.

I have attached two documents{forcollege}:
- Brochure: what we teach, how we work and a sample 10-day faculty programme.
- Proposal: our industry-oriented technical training and placement programme for 2nd, 3rd and 4th year students. The fees are given in the proposal and are negotiable.

We would be glad to have a first discussion at a time that suits you.

{sign}"""


def main(to, college="", person=""):
    pdfs = list(PDFS)
    if college:
        import re as _re
        import build_brochure as brochure
        pdfs[0] = m.ROOT / "pdf" / ("DeepSetu_Brochure_%s.pdf" % _re.sub(r"[^A-Za-z0-9]+", "_", college).strip("_"))
        pdfs[0].unlink(missing_ok=True)
        brochure.build(brochure.load_college(college), pdfs[0])
    for pdf in pdfs:
        if not pdf.exists():
            sys.exit(f"Missing {pdf.name}")
    mail = EmailMessage()
    mail["From"], mail["To"] = m.SENDER, to
    mail["Subject"] = ("Brochure and training proposal for %s" % college) if college else "DeepSetu AI Technologies: brochure and training proposal"
    mail["Date"], mail["X-Unsent"] = formatdate(localtime=True), "1"
    text = TEXT.format(sign=SIGN, greet=person or "Sir/Madam", forcollege=" for " + college if college else "")
    mail.set_content(text)
    mail.add_alternative(m.body_html(text, college), subtype="html")
    for pdf in pdfs:
        mail.add_attachment(pdf.read_bytes(), maintype="application", subtype="pdf", filename=pdf.name)
    out = m.ROOT / "pdf" / "mail" / f"Common_{re.sub(r'[^A-Za-z0-9]+', '_', to)}.eml"
    out.write_bytes(bytes(mail))
    print(out.relative_to(m.ROOT), out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    if not 2 <= len(sys.argv) <= 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])

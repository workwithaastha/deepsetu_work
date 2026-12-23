"""Build the common training and placement proposal, the same PDF for every college.

Usage: uv run --with pillow --with segno python tools/build_proposal.py
Renders with headless Edge into pdf/. Nothing is sent.
"""
import pathlib
import subprocess
import sys
import tempfile

import segno

import build_brochure as brochure

OUT = brochure.ROOT / "pdf" / "DeepSetu_Training_Placement_Proposal.pdf"
MAIL = "mailto:hr@deepsetuai.in?subject=Training%20and%20placement%20enquiry"

PROGRAMMES = [
    ("Generative AI and application development", "Large language models, prompting and building AI applications."),
    ("Advanced data structures and algorithms", "From core structures to graphs and dynamic programming."),
    ("Competitive programming and coding", "Timed problem solving and contest practice."),
    ("Full stack development", "Front end, back end and databases, through working projects."),
    ("Data science and artificial intelligence", "Python, data analysis and machine learning."),
]
ASSESSMENT = [("Pre-training assessment", "We check each student's existing knowledge and skill level."),
              ("3-month training", "Practical assignments, coding exercises and industry-oriented learning."),
              ("Post-training assessment", "We measure improvement and how effective the programme was.")]
PLACEMENT = [("Technical interviews", "Preparation for technical rounds."),
             ("DSA and coding practice", "Regular problem solving."),
             ("Aptitude", "Preparation for aptitude tests."),
             ("Communication and soft skills", "Speaking clearly and working with others."),
             ("Resume building", "A resume that shows real work."),
             ("Mock interviews", "Practice before the real one.")]
BENEFITS = ["Training completion certificate", "Soft skills training certificate",
            "Placement assistance and career guidance", "Interview preparation",
            "Practical assignments and coding exercises", "Industry-oriented learning experience",
            "Additional online soft skills training, free"]
PARTNERSHIP = ["Academic assignments", "Industry-oriented projects", "Customised training initiatives",
               "A long-term association"]

CSS = brochure.CSS + """
.cover h1 { margin-top: 24mm; font-size: 36pt; max-width: 170mm; }
.for { color: #ffc231; font: 600 17pt Bahnschrift, sans-serif; margin-top: 9mm; }
.intro { color: #cdd9f5; font-size: 12.5pt; line-height: 1.6; max-width: 150mm; margin-top: 5mm; }
.fees { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 4mm; }
.fee { border: 1.2pt solid #cfdaf0; border-top: 3mm solid #0b52c4; border-radius: 3mm; padding: 6mm; }
.fee strong { display: block; font: 700 34pt/1.1 Bahnschrift, sans-serif; color: #081a45; margin: 3mm 0 1mm; }
.fee span { color: #51607f; }
.deal { background: #f4a800; color: #081a45; font: 600 12.5pt Bahnschrift, sans-serif; padding: 4mm 6mm;
        border-radius: 3mm; margin-top: 5mm; }
.trainers { background: #081a45; color: #fff; padding: 6mm 7mm; border-radius: 3mm; margin-top: 8mm; }
.trainers h3 { color: #ffc231; margin-bottom: 2mm; }
.flow { margin-top: 5mm; }
.flow div { display: grid; grid-template-columns: 62mm 1fr; gap: 5mm; padding: 4mm 0 4mm 6mm;
            border-left: 1.6mm solid #f4a800; }
.flow b { color: #081a45; font: 600 12.5pt Bahnschrift, sans-serif; }
"""


def rows(items):
    return "".join(f'<div class="offer" style="grid-template-columns:72mm 1fr"><h3>{t}</h3><p>{d}</p></div>'
                   for t, d in items)


def page_html(assets, college=None, extra=()):
    qr = segno.make(brochure.SITE, error="m").svg_inline(dark="#081a45", border=0, omitsize=True)
    pages = [
        f"""<h2>Training programmes</h2>
<p class="lead">Five domains, customised to the academic year, students' skill levels and your college's requirements.</p>
<div style="margin-top:6mm">{rows(PROGRAMMES)}</div>
<div class="trainers"><h3>Who teaches</h3><p>Our trainers have previously taught at LPU, Chitkara University,
Amity University and UPES Dehradun.</p></div>
<p class="note">Training is delivered on campus.</p>""",
        f"""<h2>How we measure progress</h2>
<div class="flow">{''.join(f'<div><b>{t}</b><p>{d}</p></div>' for t, d in ASSESSMENT)}</div>
<h2 class="sub">Placement preparation</h2>
{brochure.cards(PLACEMENT)}
<h2 class="sub">What students receive</h2>
<div class="panel">{brochure.ticks(BENEFITS)}</div>""",
        f"""<h2>Duration and fees</h2>
<p class="lead">Training runs for 3 months, on campus.</p>
<div class="fees">
<div class="fee"><h3>Technical training</h3><strong>&#8377;1,500</strong><span>per student per month<br>
&#8377;4,500 per student for 3 months</span></div>
<div class="fee"><h3>Placement training</h3><strong>&#8377;2,000</strong><span>per student<br>paid once</span></div>
</div>
<p class="deal">Fees are negotiable. Additional online soft skills training is free.</p>
<h2 class="sub">Collaboration and partnership</h2>
<p>We are open to discussing commercials, training structure and programme execution. Our aim is to work closely
with your college to develop students' technical abilities and improve their employability.</p>
<div class="panel" style="margin-top:5mm">{brochure.ticks(PARTNERSHIP)}</div>""",
    ]
    pages[2:2] = list(extra)
    total = len(pages) + 1
    contact = f"""<div class="contact"><div>
<h3>Let's have a first discussion</h3>
<p><b>DeepSetu AI Technologies</b></p>
<p>+91 91319 72687 &nbsp; hr@deepsetuai.in</p>
<div class="buttons"><a href="tel:+919131972687">Call</a><a href="https://wa.me/919131972687">WhatsApp</a>
<a href="{MAIL}">Email</a><a href="{brochure.SITE}">Website</a></div>
<p class="co">Company: +91 92143 87581 &nbsp; info@deepsetuai.in &nbsp; deepsetuai.in</p></div>
<div class="qr">{qr}<p>Scan to visit us</p></div></div>"""
    inner = "".join(
        f"""<section class="page"><div class="inner">
<div class="head"><img src="{assets['light']}" alt="DeepSetu AI Technologies"><p>Training and placement programme</p></div>
{body}</div>{contact if n == total else ''}
<div class="num"><span>DeepSetu AI Technologies &nbsp; deepsetuai.in</span><span>Page {n} of {total}</span></div>
</section>""" for n, body in enumerate(pages, 2))
    return f"""<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><title>DeepSetu AI Technologies: Training and Placement Programme</title>
<style>{CSS}</style>
<section class="page">
  <div class="hero cover">
    <img class="logo" src="{assets['dark']}" alt="DeepSetu AI Technologies">
    <h1>Industry-oriented technical training and placement programme</h1>
    <p class="for">{('Proposal for ' + college) if college else 'For 2nd, 3rd and 4th year students'}</p>
    {'<p class="intro">For 2nd, 3rd and 4th year students, with internship opportunities in Sales, Human Resources, Operations and Digital Marketing.</p>' if college else ''}
    <p class="intro">A structured programme to build students' technical knowledge, practical skills and placement
    readiness through industry-relevant learning.</p>
    {brochure.SWOOSH}
  </div>
  <div class="cover-foot"><a href="{brochure.SITE}">deepsetuai.in</a><a href="{MAIL}">hr@deepsetuai.in</a><a href="tel:+919131972687">+91 91319 72687</a></div>
</section>
{inner}
</html>"""


def main(out=OUT, college=None, extra=()):
    out.parent.mkdir(exist_ok=True)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        assets = {"dark": brochure.small_logo("logo_dark_alpha.png", 1100, tmp),
                  "light": brochure.small_logo("logo_light.png", 700, tmp)}
        page = pathlib.Path(tmp) / "proposal.html"
        page.write_text(page_html(assets, college, extra), encoding="utf-8")
        subprocess.run([brochure.EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}\\edge",
                        "--no-pdf-header-footer", f"--print-to-pdf={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)
    if not out.exists():
        sys.exit("Edge did not write the PDF")
    print(out.relative_to(brochure.ROOT), f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

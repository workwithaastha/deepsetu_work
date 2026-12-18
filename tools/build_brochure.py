"""Build a brochure addressed to one college: 6 pages for technical and mixed colleges, 5 for others.

Usage: uv run --with pillow --with segno python tools/build_brochure.py "Ajay Kumar Garg Engineering College"
       uv run --with pillow --with segno python tools/build_brochure.py --common   (no college name; pdf/DeepSetu_Brochure_Common.pdf)
Reads site/data/data.js (run build_site_data.py first) and the logo PNGs in the project root.
Renders with headless Edge into pdf/. Nothing is sent.
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from html import escape
from urllib.parse import quote

import segno
from PIL import Image

from build_report import PITCH

ROOT = pathlib.Path(__file__).resolve().parent.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
SITE = "https://deepsetuai.in"

# data.js holds segment labels; PITCH is keyed by the short code.
SEG_CODE = {"Technical": "tech", "Management": "mgmt", "Agriculture": "agri", "Industry institute": "industry",
            "General / arts-science-commerce": "general", "Mixed / group": "mixed", "Unknown": "unknown",
            "Law": "law", "Education / teacher training": "edu", "Women's / girls' college": "women"}

HEADLINE = {
    "tech": "Bridging your classrooms to real AI and cloud work",
    "mgmt": "AI skills for the way managers now work",
    "agri": "AI and data skills for agriculture and technology",
    "industry": "AI and data skills for process industries",
    "general": "Practical AI skills for students in every stream",
    "law": "AI skills for legal study and practice",
    "edu": "AI skills for the teachers of tomorrow",
    "women": "Beginner-friendly AI skills for every student",
    "mixed": "AI training for technical and non-technical streams",
    "unknown": "AI skills training for your students and faculty",
}

# The seven areas from the company brochure.
AREAS = [
    ("Programming foundations", "Python, logic, problem solving"),
    ("Core computer science", "Data structures, DBMS, OS, networks"),
    ("AI, ML and data", "Machine learning, data, generative AI"),
    ("Web and app development", "Front end, back end, full stack"),
    ("Cloud, DevOps and security", "Deploy, automate, secure"),
    ("Aptitude and reasoning", "Quant, logic, test preparation"),
    ("Soft skills and career", "Communication, interviews, resumes"),
]

# The ten-day faculty programme from the company proposal: title, topics, what comes out of the day.
# Shown only where the content fits.
FDP = [
    ("AI and generative AI basics", "AI, ML and deep learning; foundation models; tokens and limits; multimodal uses", "Use-case map for your department"),
    ("Prompt engineering", "Zero-shot and few-shot prompts; structured output; prompt chaining; lesson planning", "Faculty prompt toolkit"),
    ("Building LLM applications", "Application design; model APIs; Python; keys and security; error handling", "A working LLM application"),
    ("Retrieval-augmented generation", "Document processing; embeddings; vector databases; grounded answers", "Assistant that answers from documents"),
    ("Agentic AI", "Agents and planning; tool calling; memory; multi-agent ideas; human approval", "A working agent or automation"),
    ("Machine learning", "Data preparation; regression and classification; trees and forests; evaluation", "A trained model"),
    ("Data science", "NumPy and Pandas; data cleaning; exploratory analysis; charts and dashboards", "Analysis report and dashboard"),
    ("Cloud and DevOps", "Cloud basics; Git and GitHub; Docker; CI/CD; deployment and monitoring", "Deployment-ready application"),
    ("Full-stack with AI", "HTML, CSS, JavaScript; REST APIs; SQL; sign-in; adding AI features", "An AI-enabled web application"),
    ("Capstone project", "Planning; team build; mentoring; testing; documentation; presentation", "Prototype shown live"),
]
FDP_SEGMENTS = {"tech", "mixed"}

PROJECTS = [
    ("AI academic assistant", "Answers student questions from academic documents"),
    ("Research paper analyser", "Summarises and compares research documents"),
    ("Question paper generator", "Builds topic-wise assessments"),
    ("Student performance predictor", "Analyses academic data and predicts results"),
    ("Campus knowledge assistant", "Searches approved college information"),
    ("AI coding assistant", "Explains code and supports learning"),
]

METHOD = [("Hands-on labs", 40), ("Concept sessions", 30), ("Live demonstrations", 20), ("Assessment and discussion", 10)]

DELIVERABLES = ["Curriculum and schedule fitted to you", "Slides and learning resources", "Lab exercises",
                "Sample datasets and guides", "Module-wise assignments", "Quizzes and practical assessments",
                "Capstone project mentoring", "Final project presentations", "Attendance and assessment records",
                "Participant feedback summary", "Completion report"]

FORMATS = [("Guest lecture", "One focused session on a current topic."),
           ("Workshop or bootcamp", "Intensive, practice-first days on one skill."),
           ("Semester course", "A trainer who teaches alongside your timetable."),
           ("Faculty development", "Programmes that help teachers use and teach new tools."),
           ("Project mentoring", "Guidance for student projects from idea to demo."),
           ("Placement preparation", "Aptitude, communication, resumes and interviews.")]

SCREENING = ["Screening call", "Demo session", "Document check", "Agreement"]

STEPS = [("Talk", "Tell us what you need."), ("Plan", "We suggest a plan and a trainer."),
         ("Deliver", "We run the sessions."), ("Review", "We review the results with you.")]

NEXT = ["Student technology bootcamps", "AI and machine learning workshops", "Full-stack development training",
        "Certification preparation", "Faculty research prototypes", "Hackathons and innovation challenges",
        "Department-specific workshops", "Practical lab and curriculum updates"]

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 10.5pt/1.45 "Segoe UI", sans-serif; color: #17213b; }
h1, h2, h3, .college { font-family: Bahnschrift, "Segoe UI", sans-serif; color: #081a45; }
.page { width: 210mm; height: 296.8mm; position: relative; overflow: hidden; page-break-after: always; }
.page:last-child { page-break-after: auto; }

.hero { height: 244mm; background: #081a45; color: #fff; padding: 18mm 16mm 0; position: relative; }
.hero .logo { width: 128mm; display: block; }
.college { color: #ffc231; font-weight: 700; line-height: 1.12; max-width: 175mm; margin-top: 26mm; text-wrap: balance; }
.city { color: #cdd9f5; font-size: 12pt; margin-top: 2mm; }
.hero h1 { color: #fff; font-size: 30pt; font-weight: 600; line-height: 1.14; max-width: 155mm; margin-top: 14mm; text-wrap: balance; }
.hero h1::before { content: ""; display: block; width: 24mm; height: 1.8mm; background: #19b5f0; margin-bottom: 6mm; }
.swoosh { position: absolute; left: 0; bottom: -3px; width: 210mm; height: 58mm; }
.cover-foot { position: absolute; left: 16mm; right: 16mm; bottom: 9mm; display: flex; justify-content: space-between;
              font-size: 10pt; color: #081a45; }

.inner { padding: 10mm 16mm 0; }
.head { display: flex; align-items: center; justify-content: space-between; gap: 8mm;
        border-bottom: 2.5pt solid #f4a800; padding-bottom: 2.5mm; }
.head img { width: 40mm; }
.head p { text-align: right; font-size: 9.5pt; color: #51607f; max-width: 120mm; }
.num { position: absolute; left: 16mm; right: 16mm; bottom: 7mm; display: flex; justify-content: space-between;
       font-size: 9pt; color: #51607f; }
h2 { font-size: 21pt; font-weight: 600; line-height: 1.18; margin: 8mm 0 3.5mm; text-wrap: balance; }
h3 { font-size: 13pt; font-weight: 600; line-height: 1.25; }
h2.sub { font-size: 15pt; margin-top: 11mm; }
.roomy .grid { gap: 6mm 8mm; }
.roomy .grid div { padding-top: 2.5mm; padding-bottom: 2.5mm; }
.tight h2.sub { margin-top: 6mm; }
.tight .cols li { padding: 0.9mm 0 0.9mm 6mm; }
.tight .cols li::before { top: 2.8mm; }
.tight .panel { padding: 3.5mm 6mm; }
.lead { font-size: 12.5pt; line-height: 1.55; color: #081a45; max-width: 170mm; }
.note { font-size: 9.5pt; color: #51607f; margin-top: 3mm; }

.offer { display: grid; grid-template-columns: 50mm 1fr; gap: 5mm; padding: 7.5mm 0; border-top: 0.6pt solid #cfdaf0; }
.offer h3 { color: #0b52c4; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 3.5mm 8mm; }
.grid div { padding: 1.5mm 0 1.5mm 4mm; border-left: 2.5pt solid #19b5f0; }
.grid b { display: block; color: #081a45; line-height: 1.3; }
.grid span { font-size: 9.5pt; color: #51607f; }
.panel { background: #eef4ff; padding: 5mm 6mm; }
.cols { column-count: 2; column-gap: 8mm; list-style: none; }
.cols li { break-inside: avoid; padding: 1.4mm 0 1.4mm 6mm; position: relative; }
.cols li::before { content: ""; position: absolute; left: 0; top: 3.3mm; width: 2.4mm; height: 2.4mm; background: #f4a800; }

.day { display: grid; grid-template-columns: 17mm 1fr 52mm; gap: 4mm; padding: 2.4mm 0; border-top: 0.6pt solid #cfdaf0; }
.day > b { color: #0b52c4; font: 600 12pt Bahnschrift, sans-serif; }
.day h3 { font-size: 12pt; }
.day p { font-size: 9.5pt; color: #51607f; }
.day em { font-style: normal; font-size: 9.5pt; background: #eef4ff; padding: 2mm 3mm; align-self: center; color: #081a45; }

.bar { display: grid; grid-template-columns: 52mm 1fr 12mm; align-items: center; gap: 4mm; padding: 1.6mm 0; }
.bar i { height: 5mm; background: #dde7f8; }
.bar i b { display: block; height: 100%; background: #0b52c4; }

a { color: inherit; text-decoration: none; }
.toc { position: absolute; left: 16mm; right: 16mm; bottom: 20mm; display: flex; gap: 3mm; }
.toc a { flex: 1; border: 1.2pt solid #0b52c4; border-radius: 3mm; padding: 2.5mm 3mm; color: #0b52c4;
         font: 600 10.5pt/1.25 Bahnschrift, sans-serif; }
.buttons { display: flex; gap: 2.5mm; margin-top: 4mm; }
.buttons a { background: #f4a800; color: #081a45; border-radius: 6mm; padding: 2mm 4.5mm;
             font: 600 10.5pt Bahnschrift, sans-serif; }
.path { position: relative; height: 40mm; }
.path svg { position: absolute; inset: 0; width: 178mm; height: 40mm; }
.step { position: absolute; width: 41mm; }
.step b { display: block; color: #081a45; font: 600 12.5pt Bahnschrift, sans-serif; }
.step span { font-size: 9pt; line-height: 1.35; display: block; color: #51607f; }
.screen { display: flex; gap: 3mm; }
.screen span { flex: 1; background: #081a45; color: #fff; text-align: center; padding: 3.5mm 2mm; font-size: 10pt; }

.contact { position: absolute; left: 0; right: 0; bottom: 14mm; height: 52mm; background: #081a45; color: #fff;
           padding: 8mm 16mm; display: flex; justify-content: space-between; align-items: center; gap: 8mm; }
.contact h3 { color: #fff; font-size: 17pt; margin-bottom: 3mm; }
.contact .co { color: #9fd6ff; font-size: 9.5pt; margin-top: 2mm; }
.qr { background: #fff; padding: 2.5mm; flex: none; text-align: center; color: #081a45; font-size: 8pt; }
.qr svg { width: 31mm; height: 31mm; display: block; }
"""

# The rising arrow from the logo, carried across the foot of the navy panel.
SWOOSH = """<svg class="swoosh" viewBox="0 0 210 48" preserveAspectRatio="none">
<path d="M0 48 L0 34 C60 50 130 40 210 12 L210 48 Z" fill="#fff"/>
<path d="M0 34 C60 50 128 40 196 14.5" fill="none" stroke="#19b5f0" stroke-width="2.6" transform="translate(0 -3.2)"/>
<path d="M0 34 C60 50 128 40 196 14.5" fill="none" stroke="#f4a800" stroke-width="2.6"/>
<path d="M207 8 L191 10.5 L197.5 14 L198 21 Z" fill="#f4a800"/>
</svg>"""


def load_college(wanted):
    text = (ROOT / "site" / "data" / "data.js").read_text(encoding="utf-8")
    drafts = json.loads(text[text.index("{"):text.rindex("}") + 1])["drafts"]
    found = [d for d in drafts if d["name"].lower() == wanted.lower()] or \
            [d for d in drafts if wanted.lower() in d["name"].lower()]
    if len(found) != 1:
        sys.exit(f"{len(found)} colleges match {wanted!r}: {[d['name'] for d in found][:10]}")
    return found[0]


def offer(bullet):
    title, text = bullet.split(": ", 1)
    return f'<div class="offer"><h3>{escape(title)}</h3><p>{escape(text[0].upper() + text[1:])}</p></div>'


def cards(items):
    return '<div class="grid">' + "".join(f"<div><b>{t}</b><span>{d}</span></div>" for t, d in items) + "</div>"


def ticks(items):
    return '<ul class="cols">' + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"


def steps_path():
    # Four points climbing left to right; labels hang under each point.
    points = [(3, 19), (48, 14), (93, 9), (138, 4)]
    line = " ".join(f"L{x} {y}" for x, y in points[1:])
    svg = (f'<svg viewBox="0 0 178 40"><path d="M3 19 {line} L172 1" fill="none" stroke="#f4a800" stroke-width="1.4"/>'
           '<path d="M178 0 L169 0 L173 1.6 L173.5 5.5 Z" fill="#f4a800"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#081a45"/>' for x, y in points) + "</svg>")
    labels = "".join(f'<div class="step" style="left:{x - 2}mm;top:{y + 4}mm"><b>{i}. {t}</b><span>{d}</span></div>'
                     for i, ((x, y), (t, d)) in enumerate(zip(points, STEPS), 1))
    return f'<div class="path">{svg}{labels}</div>'


def method_block():
    bars = "".join(f'<div class="bar"><span>{t}</span><i><b style="width:{n}%"></b></i><span>{n}%</span></div>'
                   for t, n in METHOD)
    return ('<h2 class="sub">How a programme day is spent</h2>' + bars
            + '<h2 class="sub">What you receive</h2><div class="panel">' + ticks(DELIVERABLES) + "</div>"
            '<p class="note">A participation or completion certificate can be issued to those who meet the attendance '
            'and assessment requirements, subject to your approval. No external accreditation is implied.</p>')


def page_html(college, assets):
    seg = SEG_CODE[college["segment"]]
    hook, bullets = PITCH[seg]
    name = college["name"]
    size = 36 if len(name) <= 40 else 29 if len(name) <= 65 else 22
    qr = segno.make(SITE, error="m").svg_inline(dark="#081a45", border=0, omitsize=True)

    proposal = f"""<div class="roomy"><h2>What we propose for your college</h2>
<p class="lead">{escape(hook)}</p>
<div style="margin-top:6mm">{''.join(offer(b) for b in bullets)}</div>
<h2 class="sub">About DeepSetu</h2>
<p>Setu means bridge. DeepSetu AI Technologies helps students learn skills that employers use, and helps colleges
and companies find trainers who can teach them.</p>
<h2 class="sub">How we teach</h2>
{cards([("Practice over theory", "Labs and live tools, not slides alone."),
        ("Real problems", "Exercises drawn from actual work."),
        ("Project mentoring", "Participants build and present something."),
        ("Responsible AI", "Ethics, privacy and security are part of it.")])}</div>"""

    teach = f"""<div class="roomy"><h2>What we teach</h2>
<p class="lead">Seven areas, from first programs to placement day. Pick one, or combine them across a year.</p>
<div style="margin-top:6mm">{cards(AREAS)}</div>
<h2 class="sub">Formats</h2>
{cards(FORMATS)}
<p class="note">Length, batch size and topics are agreed with your departments before we begin.</p></div>"""

    pages = [proposal, teach]
    if seg in FDP_SEGMENTS:
        days = "".join(f'<div class="day"><b>Day {i}</b><div><h3>{t}</h3><p>{d}</p></div><em>{o}</em></div>'
                       for i, (t, d, o) in enumerate(FDP, 1))
        pages.append(f"""<h2>A 10-day faculty development programme</h2>
<p class="lead">A sample plan. Each day ends with something your faculty have made.</p>
<div style="margin-top:5mm">{days}</div>
<p class="note">On campus and instructor-led. Topics and length can be changed to suit your departments. Paid cloud
or API usage, if any, is charged separately.</p>""")
        pages.append(f"""<h2>Projects your faculty can build</h2>
{cards(PROJECTS)}
{method_block()}""")
    else:
        pages.append(f'<h2>Inside a faculty development programme</h2>{method_block()}')

    pages.append(f"""<div class="tight"><h2>How we work with you</h2>
{steps_path()}
<h2 class="sub">How we screen our trainers</h2>
<div class="screen">{''.join(f'<span>{t}</span>' for t in SCREENING)}</div>
<h2 class="sub">What we need from you</h2>
<div class="panel">{ticks(["A classroom or computer lab", "Projector or large display", "Reliable internet and power",
                          "A college coordinator", "Laptops or lab systems", "Agreed dates and batch size"])}</div>
<h2 class="sub">Where we can go next</h2>
{ticks(NEXT)}</div>""")

    total = len(pages) + 1
    mail = f"mailto:hr@deepsetuai.in?subject={quote('Training enquiry from ' + name if name else 'Training enquiry')}"
    links = [(2, "Our proposal"), (3, "What we teach")]
    if seg in FDP_SEGMENTS:
        links.append((4, "10-day programme"))
    else:
        links.append((4, "Programme details"))
    links.append((total, "Contact us"))
    toc = "".join(f'<a href="#p{n}">{t}</a>' for n, t in links)
    contact = f"""<div class="contact"><div>
<h3>Let's have a first discussion</h3>
<p><b>Astha Shuka</b>, HR Manager</p>
<p>+91 91319 72687 &nbsp; hr@deepsetuai.in</p>
<div class="buttons"><a href="tel:+919131972687">Call</a><a href="https://wa.me/919131972687">WhatsApp</a>
<a href="{mail}">Email</a><a href="{SITE}">Website</a></div>
<p class="co">Company: +91 92143 87581 &nbsp; info@deepsetuai.in &nbsp; deepsetuai.in</p></div>
<div class="qr">{qr}<p>Scan to visit us</p></div></div>"""
    inner = "".join(
        f"""<section class="page" id="p{n}"><div class="inner">
<div class="head"><a href="#p1"><img src="{assets['light']}" alt="DeepSetu AI Technologies"></a><p>{escape(name)}</p></div>
{body}</div>{contact if n == total else ''}
<div class="num"><span>DeepSetu AI Technologies &nbsp; deepsetuai.in</span><span>Page {n} of {total}</span></div>
</section>""" for n, body in enumerate(pages, 2))

    return f"""<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><title>DeepSetu AI Technologies{": " + escape(name) if name else ""}</title>
<style>{CSS}</style>
<section class="page" id="p1">
  <div class="hero">
    <img class="logo" src="{assets['dark']}" alt="DeepSetu AI Technologies">
    {f'<p class="college" style="font-size:{size}pt">{escape(name)}</p><p class="city">{escape(college["city"])}</p>' if name else ''}
    <h1>{HEADLINE[seg]}</h1>
    {SWOOSH}
  </div>
  <nav class="toc">{toc}</nav>
  <div class="cover-foot"><a href="{SITE}">deepsetuai.in</a><a href="{mail}">hr@deepsetuai.in</a><a href="tel:+919131972687">+91 91319 72687</a></div>
</section>
{inner}
</html>"""


def small_logo(source, width, folder):
    image = Image.open(ROOT / source).convert("RGBA")
    image = image.crop(image.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
    image.thumbnail((width, width))
    target = pathlib.Path(folder) / source
    image.save(target, optimize=True)
    return target.as_uri()


def build(college, out):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        assets = {"dark": small_logo("logo_dark_alpha.png", 1100, tmp),
                  "light": small_logo("logo_light.png", 700, tmp)}
        page = pathlib.Path(tmp) / "brochure.html"
        page.write_text(page_html(college, assets), encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}\\edge",
                        "--no-pdf-header-footer", f"--print-to-pdf={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=120)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--common":
        college, slug = {"name": "", "city": "", "segment": "Mixed / group"}, "Common"
    else:
        college = load_college(sys.argv[1])
        slug = re.sub(r"[^A-Za-z0-9]+", "_", college["name"]).strip("_")
    os.makedirs(ROOT / "pdf", exist_ok=True)
    out = ROOT / "pdf" / f"DeepSetu_Brochure_{slug}.pdf"
    out.unlink(missing_ok=True)
    build(college, out)
    if not out.exists():
        sys.exit("Edge did not write the PDF")
    print(out.relative_to(ROOT), f"{out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

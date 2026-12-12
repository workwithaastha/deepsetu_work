"""Build the DeepSetu outreach analyst PDF.

Usage: uv run --with reportlab python tools/build_report.py
Reads outreach_master.csv and kanpur_csjmu_names.csv, writes pdf/DeepSetu_Outreach_Analysis.pdf.
Nothing is sent to anyone.
"""
import csv
import os
import re
from collections import Counter, OrderedDict
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

NAVY = colors.HexColor("#1b3a5c")
LIGHT = colors.HexColor("#e8eef6")
AMBER = colors.HexColor("#fff4dc")

SIGN = ("Warm regards,\nAstha Shuka, HR Manager\nDeepSetu AI Technologies\n"
        "+91 91319 72687 | hr@deepsetuai.in\n"
        "Company: +91 92143 87581 | info@deepsetuai.in | https://deepsetuai.in")

# Every message ends by making a reply effortless; "NO" is the way to opt out.
REPLY = "A one-word reply is enough: DEMO (we set up a time), LATER (we write next term) or NO (we will not write again)."

# First emails also give the reader something to try, matched to the college type.
TRY_PROMPT = {
    "tech": "Make a 30-day AI project plan for a final-year engineering student.",
    "mgmt": "Show a management student how to use AI to analyse a small company's sales data.",
    "general": "How can a final-year B.A., B.Sc. or B.Com. student use AI to get a first job?",
    "women": "How can a final-year woman student use AI to get her first job?",
    "law": "How can a law student use AI for case research, and what must they check themselves?",
    "edu": "Plan a lesson for a class of 40 mixed-ability students, using AI.",
    "agri": "How can an agriculture student use AI to study a crop disease?",
    "industry": "How can a sugar technology student use AI to monitor a process?",
    "health": "How can a health sciences student use AI to revise safely?",
}
ANY_PROMPT = "Make a 30-day AI learning plan for a final-year student."


def closer(seg):
    return (f'P.S. Try this today in any free AI chat tool: "{TRY_PROMPT.get(seg, ANY_PROMPT)}"\n'
            "Then ask your students how many of them could actually do it. That gap is what we train for.\n\n" + REPLY)

# institution -> (segment, short descriptor). Segment is inferred from the name only.
INFO = OrderedDict([
    ("IIT Kanpur", ("tech", "Premier technical and research institute")),
    ("Harcourt Butler Technical University (HBTU)", ("tech", "Technical university")),
    ("CSJM University (CSJMU)", ("general", "State university; affiliating body for about 150 Kanpur colleges")),
    ("CSA University of Agriculture & Technology", ("agri", "Agriculture and technology university")),
    ("National Sugar Institute (NSI)", ("industry", "Sugar technology and allied-industry institute")),
    ("Rama University, Kanpur", ("mixed", "Multi-discipline private university")),
    ("Pranveer Singh Institute of Technology (PSIT)", ("tech", "Engineering and management institute (AKTU affiliated)")),
    ("Kanpur Institute of Technology (KIT)", ("tech", "Engineering institute")),
    ("Allenhouse Institute of Technology", ("tech", "Engineering institute")),
    ("Axis Colleges", ("mixed", "Group with engineering, management and other programmes")),
    ("Maharana Pratap Group of Institutions (MPGI)", ("tech", "Engineering and professional group")),
    ("Apollo Institute of Technology", ("tech", "Technology institute")),
    ("Vision Group of Institutions", ("mixed", "Group with management and technical programmes")),
    ("Dayanand Academy of Management Studies (DAMS)", ("mgmt", "Management institute")),
    ("Christ Church College, Kanpur", ("general", "Arts, science and commerce degree college")),
    ("VSEF institutions / group", ("mixed", "Education group; programmes to confirm")),
    ("Naraina Group", ("mixed", "Education group with engineering and management institutes")),
    ("JEF (name to confirm)", ("unknown", "Institution to confirm")),
    ("Babu Banarasi Das (BBD) group", ("mixed", "Large multi-institution education group")),
    ("Institute of Management Research and Technology (IMRT)", ("mgmt", "Management and technology institute")),
    ("Shri Ramswaroop Memorial group / SRMBS", ("mixed", "Education group")),
    ("Vidya Devi Educational Trust", ("unknown", "Education trust; institutions to confirm")),
    ("SEG (name to confirm)", ("unknown", "Institution to confirm")),
    ("City Management College", ("mgmt", "Management college")),
    ("Lucknow Institute of Management and Technology (LMITM)", ("mgmt", "Management and technology institute")),
    ("Shri Ram Institute of Management & Technology (SRIMT)", ("mgmt", "Management and technology institute")),
    ("CIMT Lucknow", ("mgmt", "Management and technology institute")),
    ("Amity University, Lucknow", ("mixed", "Private university with multiple faculties")),
    ("Goel Institute / Goel Group", ("mixed", "Education group")),
    ("KIPS Institute (name to confirm)", ("unknown", "Institution to confirm")),
    ("Unassigned (recipient supplied)", ("unknown", "Institution not identified")),
])

SEG_LABEL = {"tech": "Technical", "mgmt": "Management", "agri": "Agriculture", "industry": "Industry institute",
             "general": "General / arts-science-commerce", "mixed": "Mixed / group", "unknown": "Unknown",
             "law": "Law", "edu": "Education / teacher training", "women": "Women's / girls' college",
             "health": "Health / paramedical"}

# Segment -> (hook sentence, three bullets, closing ask)
PITCH = {
 "tech": ("Many technical institutes already teach the fundamentals; the gap we see is hands-on, current practice in AI and cloud.",
          ["Student bootcamps: applied AI and machine learning, generative-AI tooling, cloud and DevOps, with project work.",
           "Faculty development: teaching with AI tools, curriculum updates and lab design for AI subjects.",
           "Trainer support: industry trainers for labs, placement-preparation tracks and certification prep."]),
 "mgmt": ("Management graduates are now expected to use AI for analysis, marketing and decisions, not just to know about it.",
          ["Student workshops: AI for business analytics, marketing and HR, plus practical use of generative-AI tools.",
           "Faculty development: bringing AI case studies and data-driven tools into management courses.",
           "Placement support: AI-skilled profiles for recruiters, with resume and interview preparation."]),
 "agri": ("AI and data tools are changing how agriculture and allied technology are taught and practised.",
          ["Student seminars: AI in agri-tech, with examples in crop monitoring, weather and supply-chain data.",
           "Faculty development: using AI tools for research writing, data analysis and teaching.",
           "Trainer support: short practical modules your departments can fold into existing programmes."]),
 "industry": ("Process industries are adopting data and AI tools, and graduates who can use them stand out.",
          ["Student seminars: AI and data analytics for process and industrial settings.",
           "Faculty development: AI tools for research, documentation and teaching.",
           "Trainer support: short, practical modules aligned to your programmes."]),
 "general": ("Students in every stream, including arts, science and commerce, now need basic AI skills for study and for work.",
          ["Student seminars: AI literacy for non-technical students, covering everyday tools, study skills and career use. No coding required.",
           "Faculty development: using AI tools to plan lessons, prepare material and support research.",
           "Career readiness: practical AI and digital skills that improve employability for all streams."]),
 "mixed": ("Your institutions serve a range of streams, and AI skills now matter for technical and non-technical students alike.",
          ["Student programmes: advanced AI, software and cloud tracks for technical streams, and AI literacy sessions for the rest.",
           "Faculty development: AI-assisted teaching and research methods across departments.",
           "Trainer support: industry trainers placed with your campuses for a term or a semester."]),
 "unknown": ("We would like to understand your programmes and see where AI skills could help your students and staff.",
          ["Student seminars: AI literacy for any stream, with an advanced track where there is technical interest.",
           "Faculty development: using AI tools in teaching, assessment and research.",
           "Trainer support: industry trainers for short or semester-long modules."]),
 "law": ("Legal education is starting to use AI for research, drafting and case analysis.",
          ["Student seminars: AI for legal research and drafting, with the limits and ethics of using it.",
           "Faculty development: AI tools for teaching, case preparation and academic writing.",
           "Career readiness: AI and digital skills for law graduates entering practice."]),
 "edu": ("Teachers are being asked to use AI in classrooms, and trainee teachers will meet it from their first posting.",
          ["Student seminars: AI for lesson planning, assessment and classroom engagement.",
           "Faculty development: using AI tools in teacher education, with responsible-use guidance.",
           "Career readiness: digital and AI skills for new teachers."]),
 "women": ("We run practical, beginner-friendly AI sessions that help every student, whatever her stream.",
          ["Student seminars: AI literacy and digital skills for study and careers, with no coding background needed.",
           "Faculty development: AI tools for planning lessons and supporting research.",
           "Career readiness: employability-focused sessions on AI at work."]),
 "health": ("AI and data tools are increasingly part of health and allied-science training.",
          ["Student seminars: AI in health and allied sciences, with practical examples.",
           "Faculty development: AI tools for teaching and documentation.",
           "Career readiness: digital and AI skills for allied-health graduates."]),
}

def tailored_email(name, seg):
    hook, bullets = PITCH[seg]
    body = [f"Subject: AI and skills training for students and faculty at {name}", "",
            "Dear Sir/Madam,", "",
            "Greetings from DeepSetu AI Technologies. We train students and colleges in AI, software and cloud, "
            "and supply experienced trainers to institutes and companies.", "",
            hook, "", f"For {name}, we would like to offer:"]
    body += [f"- {b}" for b in bullets]
    body += ["", "We offer these as a workshop, bootcamp, guest lecture or semester course. Our trainers are screened "
             "through a call, a demo session and a document check.", "",
             "May we set up a free discussion by call or meeting to understand your needs? "
             "Please share a suitable time. More about us: https://deepsetuai.in", "", SIGN, "", closer(seg)]
    return "\n".join(body)

# Short texts used by the website. "{college}" is replaced with the college name.
TEMPLATES = {
    "followup": "Subject: Following up: AI and skills training for {college}\n\n"
                "Dear Sir/Madam,\n\n"
                "I wrote to you last week about AI and skills training for students and faculty at {college}. "
                "I understand this is a busy time.\n\n"
                "Would a 15-minute free discussion be useful? If another person handles training or placement, "
                "please forward this or share their official email.\n\n" + SIGN + "\n\nP.S. " + REPLY,
    "whatsapp": "Namaste. This is Astha Shuka, HR Manager, DeepSetu AI Technologies. "
                "We offer AI, software and skills training for students and faculty at {college}: workshops, "
                "bootcamps, guest lectures and semester courses.\n"
                "May we set up a free discussion? Details: https://deepsetuai.in\n"
                "Reply DEMO, LATER or NO. After NO we will not message again.",
    "hindi": "विषय: {college} के विद्यार्थियों और शिक्षकों के लिए AI एवं कौशल प्रशिक्षण\n\n"
             "आदरणीय महोदय/महोदया,\n\n"
             "DeepSetu AI Technologies की ओर से नमस्कार। हम विद्यार्थियों और कॉलेजों को AI, सॉफ़्टवेयर, क्लाउड, "
             "एप्टीट्यूड और सॉफ़्ट स्किल्स का प्रशिक्षण देते हैं, और संस्थानों को अनुभवी प्रशिक्षक उपलब्ध कराते हैं।\n\n"
             "{college} के लिए हमारा प्रस्ताव:\n"
             "- विद्यार्थियों के लिए कार्यशाला, बूटकैंप और अतिथि व्याख्यान\n"
             "- शिक्षकों के लिए फ़ैकल्टी डेवलपमेंट कार्यक्रम\n"
             "- पूरे सेमेस्टर के लिए प्रशिक्षक सहयोग\n\n"
             "आपकी आवश्यकता समझने के लिए क्या हम एक निःशुल्क चर्चा तय कर सकते हैं? कृपया सुविधाजनक समय बताएँ।\n\n"
             "सादर,\nAstha Shuka, HR Manager\nDeepSetu AI Technologies\n"
             "+91 91319 72687 | hr@deepsetuai.in\n+91 92143 87581 | info@deepsetuai.in | https://deepsetuai.in\n\n"
             "P.S. आज ही किसी भी मुफ़्त AI चैट टूल में यह पूछकर देखें: \"अंतिम वर्ष के विद्यार्थी के लिए 30 दिन की AI सीखने की योजना बनाएँ।\"\n"
             "फिर अपने विद्यार्थियों से पूछें कि उनमें से कितने यह सच में कर सकते हैं। यही अंतर हम प्रशिक्षण से भरते हैं।\n\n"
             "बस एक शब्द में उत्तर दें: DEMO (हम समय तय करेंगे), LATER (हम अगले सत्र में लिखेंगे) या NO (हम दोबारा नहीं लिखेंगे)।",
}

def classify_csjmu(raw):
    u = raw.upper()
    if re.search(r"LAW|VIDHI", u): return "law"
    if re.search(r"EDUCATION|B\.?ED|SHIKSHAN|TRAINING|TEACHER", u): return "edu"
    if re.search(r"MANAGEMENT|MANG\.|BUSINESS|PROFESSIONAL|PROF\. STUDIES", u): return "mgmt"
    if re.search(r"TECHNOLOGY|COMPUTER|ENGINEERING|INSTITUTE OF TECH", u): return "tech"
    if re.search(r"MEDICAL|PARAMEDICAL|PHARM|NURS", u): return "health"
    if re.search(r"MAHILA|GIRLS|KANYA|BALIKA", u): return "women"
    return "general"

# Office numbers published by the colleges or in listings. Keyed by upper-case name fragment ("^" = starts with).
PHONES = {
    "DAYANAND COLLEGE OF LAW": "0512-2332984 / 0512-2546600",
    "VIRENDRA SWARUP INSTITUTE OF PROF": "0512-2611900",
    "VIRENDRA SWAROOP INSTI": "0512-2611900",
    "CHRIST CHURCH": "0512-2367659",
    "JAGRAN COLLEGE OF ARTS": "0512-2647289",
    "SETH SRI NIWAS AGARWAL": "0512-3271105 / 0512-3271106",
    "PSIT COLLEGE OF HIGHER": "0512-2230044 / 0512-2696248",
    "DAYANAND ACADEMY OF MANAGEMENT": "0512-2650021 / 0512-2652323",
    "D.A.V. COLLEGE,CIVIL": "0512-2306687",
    "V.S.S.D.": "0512-2562613",
    "P.P.N.": "0512-2361924",
    "D.B.S. COLLEGE": "0512-2651730",
    "ARMAPUR P.G": "0512-2213267",
    "S.N. SEN": "0512-2312262",
    "BRAHMANAND": "0512-2330413",
    "HARSAHAI": "0512-2542952",
    "^MAHILA MAHAVIDYALAYA, KIDWAI": "0512-2420480",
    "GURU NANAK GIRLS": "0512-2216592 / 0512-2235495",
    "BRAHMAVART": "0512-2780372",
    "HALIM MUSLIM": "0512-2553270",
    "PRACHI LAW": "+91-9621978353",
    # Published on the college's own website.
    "OXFORD MODEL INSTITUTE": "+91-7905371629",
    "SUKHWASI SINGH": "+91-7007080228 / 05115-298045",
    "^SARASWATI MAHILA MAHAVIDYALAYA, VIJAY": "0512-2234528",
    "^SARASWATI B.ED. MAHAVIDYALAYA, RUMA": "9519735150",
    "SAAII COLLEGE": "+91-8303151151",
    "BHAGWANTI EDUCATION": "9936293030 / 9653062654",
    "DAYANAND DANKU": "05115-238201 / 9305771314",
    "SUBHASH DEGREE COLLEGE": "07233023424",
    "COLLEGE OF EDUCATION AND TECHNOLOGY, DEVPALPUR": "9695747474",
    "SHIVLOK MAHILA": "+91-9804052698",
    "MAHARANA PRATAP COLLEGE FOR TEACHERS": "6307579707 / 7522000254",
    "MULAYAM SINGH MAHAVIDYALAYA": "9415078796",
}

CALL_OPEN = {
 "tech": "we run applied AI, software and cloud training for technical colleges",
 "mgmt": "we run AI-for-business workshops for management colleges",
 "law": "we run short AI sessions on legal research and drafting for law colleges",
 "edu": "we run AI sessions for trainee teachers, on lesson planning and classroom use",
 "women": "we run beginner-friendly AI and digital-skills sessions for students of every stream",
 "health": "we run AI and digital-skills sessions for allied-health students",
 "general": "we run beginner-friendly AI literacy sessions for arts, science and commerce students",
}

def call_script(seg):
    return ("Namaste, I am Astha Shuka from DeepSetu AI Technologies. " + CALL_OPEN[seg][:1].upper() + CALL_OPEN[seg][1:] + ". "
            "We offer a free first discussion to understand what you need. "
            "May I speak with the Principal, Director or the person who handles training and placement? "
            "If not available: ask for the best time to call, and for an official email to send our introduction.")

def locality(raw):
    parts = [x.strip() for x in raw.split(",")]
    parts = [x for x in parts if x and not re.fullmatch(r"KANPUR( NAGAR| DEHAT)?\.?|U", x.upper())]
    return ", ".join(parts[1:]) if len(parts) > 1 else ""

def phone_for(raw):
    u = raw.upper()
    for k, v in PHONES.items():
        if (u.startswith(k[1:]) if k.startswith("^") else k in u):
            return v
    return ""

def main():
    master = list(csv.DictReader(open("outreach_master.csv", encoding="utf-8")))
    csjmu = list(csv.DictReader(open("kanpur_csjmu_names.csv", encoding="utf-8")))
    by_inst = OrderedDict()
    for r in master:
        by_inst.setdefault(r["institution"], []).append(r)

    ss = getSampleStyleSheet()
    H1 = ParagraphStyle("H1", parent=ss["Heading1"], textColor=NAVY, fontSize=18, spaceAfter=6)
    H2 = ParagraphStyle("H2", parent=ss["Heading2"], textColor=NAVY, fontSize=13, spaceBefore=10, spaceAfter=4)
    B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.5, leading=13)
    SM = ParagraphStyle("SM", parent=B, fontSize=8, leading=10)
    MONO = ParagraphStyle("MONO", parent=B, fontName="Courier", fontSize=8, leading=10.5)

    def tbl(data, widths, head=True):
        t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
        st = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#b9c4d3")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("FONTSIZE", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
        if head: st += [("BACKGROUND", (0, 0), (-1, 0), LIGHT)]
        t.setStyle(TableStyle(st)); return t

    def P(t, s=SM): return Paragraph(escape(str(t)), s)

    n_addr = len(master); n_inst = len(by_inst)
    personal = sum(1 for r in master if r["address_type"] == "personal_free_mail")
    seg_count = Counter(INFO[i][0] for i in by_inst)
    city_inst = Counter(rs[0]["city"] for rs in by_inst.values())
    role_count = Counter(r["role"] for r in master)
    cs_seg = Counter(classify_csjmu(r["institution_raw"]) for r in csjmu)
    pc0 = list(csv.DictReader(open("placement_contacts.csv", encoding="utf-8")))
    cs_dehat = sum(1 for r in csjmu if r["district"] == "Kanpur Dehat")

    story = []
    story += [Paragraph("DeepSetu AI Technologies", H1),
              Paragraph("College Outreach: Market Analysis and Tailored Email Drafts", H2),
              Paragraph("Uttar Pradesh | Prepared for Astha Shuka, HR Manager | hr@deepsetuai.in", B), Spacer(1, 6)]
    note = Table([[Paragraph("<b>Read first.</b> Institution types are inferred from names and public lists, not verified "
                             "with each college. No email has been sent to anyone. Emails come from your own directory PDF; "
                             "official CSJMU list gives college names only. Check recipients and details before sending.", B)]],
                 colWidths=[175 * mm])
    note.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), AMBER), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0b84a")),
                              ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [note, Spacer(1, 8)]

    story.append(Paragraph("1. Executive summary", H2))
    for line in [
        f"Contact list: <b>{n_addr} email addresses across {n_inst} institutions</b> ({city_inst['Kanpur']} Kanpur, {city_inst['Lucknow']} Lucknow, "
        f"{city_inst['Unknown']} unassigned).",
        f"Data quality: <b>{personal} of {n_addr} addresses ({round(100*personal/n_addr)}%) are personal Gmail or Yahoo</b> accounts, "
        "not official domains. These carry higher bounce and spam risk and may not reach decision-makers.",
        f"Market size: CSJMU's official affiliated list names <b>{len(csjmu)} Kanpur colleges</b> ({cs_dehat} in Kanpur Dehat), "
        "mostly degree, law, education and women's colleges. None has a verified email yet.",
        f"Opportunity: of the {n_inst} institutions with emails, {seg_count['tech'] + seg_count['mgmt']} look technical or management-focused, "
        f"where a hands-on AI and cloud offer is easiest to sell, and {seg_count['mixed']} are mixed groups. "
        f"Of the {len(csjmu)} CSJMU colleges, {cs_seg['general'] + cs_seg['women'] + cs_seg['edu'] + cs_seg['law']} are general, women's, education or law colleges, "
        "so an AI-literacy offer fits them better than advanced technical training.",
        f"Placement contacts: searched for placement or T&amp;P addresses at {len({r['institution'] for r in pc0})} institutions; "
        f"only {sum(1 for r in pc0 if r['confidence']=='high' and 'placement' in r['role'])} high-confidence dedicated placement address was found (HBTU). See section 6.",
        "Recommendation: start with technical and management institutions that have an official domain, then widen to non-technical colleges as emails are found.",
    ]:
        story.append(Paragraph("• " + line, B))

    story.append(Paragraph("2. Data and segmentation", H2))
    story.append(Paragraph("Institutions with known emails, by segment (inferred from name):", B))
    story.append(tbl([["Segment", "Institutions"]] + [[SEG_LABEL[k], v] for k, v in seg_count.most_common()], [100 * mm, 40 * mm]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Address roles across the list:", B))
    story.append(tbl([["Role", "Addresses"]] + [[k, v] for k, v in role_count.most_common()], [100 * mm, 40 * mm]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("CSJMU-affiliated Kanpur colleges, by segment (inferred from name):", B))
    story.append(tbl([["Segment", "Colleges"]] + [[SEG_LABEL[k], v] for k, v in cs_seg.most_common()], [100 * mm, 40 * mm]))

    story.append(Paragraph("3. Outreach strategy", H2))
    for t in [
        "<b>Tier 1 (start here):</b> technical and management institutions on official domains, addressed to director, principal, T&amp;P or placement contacts.",
        "<b>Tier 2:</b> groups and universities with several campuses. Ask which campus or department handles training.",
        "<b>Tier 3:</b> personal-mail and unclear-institution contacts. Confirm identity first, or send only a brief introduction.",
        "<b>Tier 4:</b> the CSJMU degree, law, education and women's colleges, using the AI-literacy pitch once emails are found.",
        "<b>Cadence:</b> 20 to 30 emails a day at first, one follow-up after 7 days, then stop. Set up SPF, DKIM and DMARC for deepsetuai.in before sending.",
        "<b>Compliance:</b> use institutional role addresses where possible, keep the opt-out line, and remove anyone who replies NO. "
        "India's DPDP Act 2023 applies to personal data.",
        "<b>Offer:</b> three parts for every college: student seminars, faculty development, and trainer supply. Wording changes by segment.",
    ]:
        story.append(Paragraph("• " + t, B))

    story.append(Paragraph("4. Risks and gaps", H2))
    for t in [
        "Segments are guessed from names. A college named 'Institute of Technology' might not offer what its name suggests, and the reverse.",
        "The PDF note flags JEF, SEG and KIPS as unconfirmed, and one Yahoo address has no institution.",
        "<b>headplacement@axiscolleges</b> was excluded earlier because the domain is incomplete.",
        "Official websites were not crawled. Automated crawling was blocked in this session, so new contacts come from web searches and are mostly third-party listings.",
        "Brand name: your website says 'DeepSetu AI Technologies' and your PDF says 'DeepSetu AI &amp; Tech'. Pick one before sending.",
    ]:
        story.append(Paragraph("• " + t, B))

    story += [PageBreak(), Paragraph("5. Institution profiles", H1)]
    rows = [["Institution", "City", "Segment", "Emails", "Roles", "Notes"]]
    for name, rs in by_inst.items():
        seg, desc = INFO[name]
        pers = sum(1 for r in rs if r["address_type"] == "personal_free_mail")
        rows.append([P(name), P(rs[0]["city"]), P(SEG_LABEL[seg]), P(len(rs)),
                     P(", ".join(sorted({r["role"] for r in rs}))),
                     P(desc + (f". {pers} personal-mail address(es)." if pers else ""))])
    story.append(tbl(rows, [42 * mm, 15 * mm, 24 * mm, 11 * mm, 30 * mm, 53 * mm]))

    pc = list(csv.DictReader(open("placement_contacts.csv", encoding="utf-8")))
    conf_rank = {"high": 0, "medium": 1, "low": 2, "none": 3}
    pc.sort(key=lambda r: (r["city"], r["institution"], conf_rank.get(r["confidence"], 9)))
    story += [PageBreak(), Paragraph("6. Placement and additional contacts found", H1),
              Paragraph("Searched for placement or T&amp;P cell addresses and other institutional contacts. Only institutional or "
                        "college-published addresses are listed. Individual staff emails and personal mobile numbers were left out. "
                        "<b>High</b> = official college page; <b>medium</b> = official page for a related contact or consistent third-party "
                        "listings; <b>low</b> = single third-party listing; <b>none</b> = nothing found. Verify before sending.", B),
              Spacer(1, 4)]
    rows = [["Institution", "City", "Email", "Role", "Confidence", "Note"]]
    for r in pc:
        rows.append([P(r["institution"]), P(r["city"]), P(r["email"] or "not found"), P(r["role"]),
                     P(r["confidence"]), P(r["note"])])
    story.append(tbl(rows, [36 * mm, 14 * mm, 38 * mm, 24 * mm, 16 * mm, 52 * mm]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("Key takeaways", H2))
    for t in [
        "<b>HBTU</b> has a published placement address (placement@hbtu.ac.in). It is the only high-confidence dedicated placement email found.",
        "<b>Most colleges publish no dedicated placement email.</b> Use the general info or admissions address and ask for the placement or T&amp;P officer.",
        "<b>Amity Lucknow:</b> the central address placement@amity.edu is not confirmed as Lucknow-specific. Use admissionslko@amity.edu to be routed.",
        "<b>Not found:</b> SRIMT (website and phone only) and KIPS (institution not identified). Please confirm the correct KIPS name.",
        "<b>Name mismatches to resolve:</b> LMITM and CIMT listings may refer to differently named colleges than the ones in your PDF.",
    ]:
        story.append(Paragraph("&bull; " + t, B))

    story += [PageBreak(), Paragraph("7. Tailored email drafts (31 institutions)", H1),
              Paragraph("Each draft changes with the college type. Technical colleges get an applied AI and cloud pitch; "
                        "others get an AI-literacy pitch. Not sent.", B), Spacer(1, 4)]
    for i, (name, rs) in enumerate(by_inst.items(), 1):
        seg, _ = INFO[name]
        to = ", ".join(r["email"] for r in rs)
        head = Paragraph(f"<b>{i}. {escape(name)}</b> ({escape(rs[0]['city'])}, {escape(SEG_LABEL[seg])})", B)
        tol = Paragraph("To: " + escape(to), SM)
        body = Paragraph(escape(tailored_email(name, seg)).replace("\n", "<br/>"), MONO)
        story.append(KeepTogether([head, tol, Spacer(1, 2), body, Spacer(1, 10)]))

    story += [PageBreak(), Paragraph("8. CSJMU-affiliated Kanpur colleges: segment and suggested angle", H1),
              Paragraph("Source: CSJMU affiliated colleges list (April 2024), names extracted from the PDF layout and may be truncated. "
                        "No emails yet. Use the segment's pitch from section 7 once an email is found.", B), Spacer(1, 4)]
    angle = {k: PITCH[k][0] for k in PITCH}
    rows = [["#", "College (as listed)", "District", "Segment", "Suggested angle"]]
    for i, r in enumerate(csjmu, 1):
        seg = classify_csjmu(r["institution_raw"])
        rows.append([P(i), P(r["institution_raw"]), P(r["district"]), P(SEG_LABEL[seg]), P(angle[seg])])
    story.append(tbl(rows, [8 * mm, 55 * mm, 20 * mm, 25 * mm, 67 * mm]))

    # Call sheet: CSV for filling in during calls, plus a PDF section
    order = {"tech": 0, "mgmt": 1, "law": 2, "edu": 3, "health": 4, "women": 5, "general": 6}
    cs_rows = []
    for r in csjmu:
        seg = classify_csjmu(r["institution_raw"])
        cs_rows.append((order[seg], r["institution_raw"], r["district"], seg, locality(r["institution_raw"]), phone_for(r["institution_raw"])))
    cs_rows.sort(key=lambda x: (x[0], x[1]))
    with open("call_sheet.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["priority", "college", "district", "segment", "locality_from_list", "phone", "phone_source",
                    "call_date", "spoke_to", "designation", "official_email_given", "outcome", "next_step", "follow_up_date", "notes"])
        for i, (_, name, dist, seg, loc, ph) in enumerate(cs_rows, 1):
            w.writerow([i, name, dist, SEG_LABEL[seg], loc, ph, "third-party listing" if ph else "to find", "", "", "", "", "", "", "", ""])

    story += [PageBreak(), Paragraph("9. Call sheet: CSJMU colleges", H1),
              Paragraph("For colleges with no verified email. Sorted by priority: technical, management, law, education, health, "
                        "women's, then general colleges. <b>Phone numbers are known for only "
                        f"{sum(1 for x in cs_rows if x[5])} of {len(cs_rows)}</b>; the rest need to be found "
                        "(college office, CSJMU affiliation office, or Justdial-type directories). "
                        "A fill-in version is saved as call_sheet.csv.", B), Spacer(1, 4),
              Paragraph("Call script (adapt the middle line by college type)", H2)]
    for seg in ("tech", "mgmt", "general"):
        story.append(Paragraph(f"<b>{escape(SEG_LABEL[seg])}:</b> " + escape(call_script(seg)), SM))
        story.append(Spacer(1, 3))
    story.append(Paragraph("Call etiquette: call 10:30 to 12:30 or 2:30 to 4:30 on working days, keep the call under two minutes, "
                           "ask for an official email, note who you spoke to, and do not call again within a week unless asked.", SM))
    story.append(Spacer(1, 6))
    rows = [["#", "College (as listed)", "Locality", "Type", "Phone", "Spoke to / outcome"]]
    for i, (_, name, dist, seg, loc, ph) in enumerate(cs_rows, 1):
        rows.append([P(i), P(name), P(loc), P(SEG_LABEL[seg]), P(ph or "to find"), P("")])
    story.append(tbl(rows, [8 * mm, 56 * mm, 32 * mm, 26 * mm, 26 * mm, 32 * mm]))

    def footer(c, d):
        c.saveState(); c.setFont("Helvetica", 7.5); c.setFillColor(colors.grey)
        c.drawString(15 * mm, 8 * mm, "DeepSetu AI Technologies | College outreach analysis | Internal, not sent")
        c.drawRightString(195 * mm, 8 * mm, f"Page {d.page}"); c.restoreState()

    os.makedirs("pdf", exist_ok=True)
    SimpleDocTemplate("pdf/DeepSetu_Outreach_Analysis.pdf", pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                      topMargin=15 * mm, bottomMargin=16 * mm, title="DeepSetu College Outreach Analysis",
                      author="DeepSetu AI Technologies").build(story, onFirstPage=footer, onLaterPages=footer)
    print("ok", n_addr, n_inst, len(csjmu))

if __name__ == "__main__":
    main()

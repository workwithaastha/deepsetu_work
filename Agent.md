# DeepSetu college outreach: agent guide

Read this first. It tells you what this repo is, what is safe to do, where things stand and how to rebuild them.

Last updated: 2026-12-14.

## What this is

DeepSetu AI Technologies (https://deepsetuai.in) trains students and colleges in AI, software and cloud, and supplies trainers to institutes and companies. This repo supports outreach to colleges in **10 Uttar Pradesh districts**: Kanpur, Lucknow, Noida (Gautam Buddh Nagar), Ghaziabad, Prayagraj, Varanasi, Agra, Meerut, Gorakhpur and Bareilly.

- Owner and sender: **Astha Shuka, HR Manager**, hr@deepsetuai.in, +91 91319 72687. Messages also show the company contacts info@deepsetuai.in, +91 92143 87581.
- Offer in every message: student seminars and training, faculty development, trainer supply.
- Each college type gets its own pitch. Technical colleges get applied AI and cloud; others get AI literacy, no coding needed.

## Where things stand

- **Outreach has started.** On 14 December 2026 the user sent 19 mails from hr@deepsetuai.in, each with a brochure made for that college: all 8 Kanpur technical, 6 mixed-group and 5 management colleges.
- **Record of sends:** `pdf/mail/sent_log.csv` (local). Check it before preparing mail, so nobody is mailed twice.
- **Next:** the common proposal follow-up drafts for the 19 mailed colleges are in `pdf/mail/Proposal_Kanpur/` (made 15 Dec 2026, not yet confirmed sent). General/arts drafts (17, brochure attached) are in `pdf/mail/Kanpur/General/`; Rooprani Sukhnandan Singh Mahavidyalaya was left out because `rsscollege.org` and `rsscollege.in` have no mail server. Then follow up on 21 December 2026 with those who have not replied; calls later (user's choice). Women's (4) are in `pdf/mail/Kanpur/Women's/` and National Sugar Institute (1) in `pdf/mail/Kanpur/Industry/`. Left out of Kanpur: D.G. College (its domain has no mail server), CSA University (only a personal Gmail on file), JEF (name unconfirmed), Rooprani. Kanpur is now fully drafted; next city is the user's choice. Lucknow (15 Dec 2026): 6 technical, 12 mixed, 3 management, 5 general, 2 women's drafts in `pdf/mail/Lucknow/*/` (28 in all); left out LMITM (no mail server), City Management College and SRIMT (unverified Gmail), SEG (duplicate of Sherwood, personal Gmail), KIPS and Vidya Devi Trust (unverified Gmail). Other cities not built yet. Rule (18 Dec 2026): first mails carry only the brochure; send the common proposal only after the college replies, so the Proposal_Kanpur drafts are held until a reply. Other cities built 18 Dec 2026 (brochure only): Agra, Bareilly, Ghaziabad, Gorakhpur, Meerut, Noida, Prayagraj, Varanasi, 192 drafts in `pdf/mail/<City>/<Type>/`. Left out: Mahayogi Gorakhnath University (the address was the Ayurveda principal's). Send plan: 242 mails over 13 days from Sat 19 Dec 2026 (20 a day, no Sundays), see the site page Send plan. Mathura (6), Moradabad (3) and Aligarh (3) researched 20 Dec 2026: emails added to the data and site; 12 brochure drafts in pdf/mail/{Mathura,Moradabad,Aligarh}/*, added to the end of the send plan (254 mails). Jhansi (3), Muzaffarnagar (1), Saharanpur (2), Sultanpur, Ayodhya, Amethi and Raebareli (1 each) researched 20 Dec 2026: 10 brochure drafts, send plan now 264 mails over 14 days (last day 4 Jan). Six more researched 22 Dec 2026 (REC Mainpuri, REC Banda, Monad University Hapur, Jauhar University Rampur, REC Azamgarh, VBSPU Jaunpur): 6 drafts, send plan 270 mails. Thin yield: most remaining districts have few reputed institutes or no published email. More colleges added 22 Dec 2026 in the 20 covered cities (35: management, technical and mixed, official emails read from each college site, MX checked): Lucknow 7, Noida 13, Ghaziabad 4, Meerut 5, Kanpur 2 (incl. NSI extra addresses), Agra, Aligarh, Ayodhya, Bareilly, Mathura 1 each. Drafts rebuilt into `pdf/mail/<City>/<Type>/`; send plan now 308 mails over 16 days. `tools/import_districts.py` now only adds (ADD_ONLY covers every city), so earlier rows are never replaced. `build_send_plan.py` skips colleges named in `pdf/mail/sent_log.csv`. Check before mailing: BIT Mesra Noida uses registrar@bitmesra.ac.in (main campus address).
- `pdf/mail/restore_19_sent.json` marks all 19 as sent in the website tracker (Tracker, Restore). Restore it once, before adding notes to those colleges.

## Hard rules

1. **Never send email.** Prepare mail files; a human sends them. The user wants one mail at a time, after they confirm it.
2. **Do not harvest personal contacts.** Collect institutional or college-published addresses (info@, admission@, placement@, principal@, director@). Do not search for individuals' personal Gmail, Yahoo or LinkedIn details. Names of office-holders may be used for greetings only, taken from official sources.
3. **Keep data files local.** This repo is **public**. Commit only `site/`, `index.html`, `tools/` and docs. CSVs, Excel files, `pdf/` and `discovered_raw.txt` are in `.gitignore`. Note that `site/data/data.js` is generated from the CSVs and is public.
4. **Label confidence.** Contacts from the directory PDF are `unverified`. Third-party listings are `low` or `medium`. Only an official college page earns `high`.
5. **No personal mobiles of staff** in any file. Mobiles that a college publishes as its office or helpline number are allowed.
6. **The connected Gmail connector is a personal account** (not hr@deepsetuai.in). Do not create drafts there for real outreach.
7. Do not add a permission rule to `.claude/settings.local.json` for yourself. The user adds permission rules.
8. **Always commit and push to GitHub `main`** after every change, without being asked (user rule, 14 Dec 2026).
9. **No co-author or other attribution lines** in commit messages (user rule, 14 Dec 2026).
10. **Keep this file current.** Update it whenever the work, the rules or the files change.
11. **Do not track or ask what the user has sent** (user rule, 22 Dec 2026). The user keeps track on the site; only update the sent log if they give the data.

Because pushing is automatic, add files by name (never `git add -A`) and check `git status` first: rule 3 still applies.

## Files

| Path | Committed | What it is |
|---|---|---|
| `index.html` | yes | Redirects to `site/` |
| `site/` | yes | The outreach hub website (static HTML, CSS, JS) |
| `site/data/data.js` | yes (generated) | All data the site shows. Rebuild, do not hand-edit |
| `site/downloads/` | yes | Brochure and pamphlets (user chose to publish them) |
| `tools/build_site_data.py` | yes | CSVs to `site/data/data.js` |
| `tools/build_report.py` | yes | CSVs to `pdf/DeepSetu_Outreach_Analysis.pdf`. Also holds the email and message templates, call scripts, college-type rules and older Kanpur phone numbers |
| `tools/build_kanpur_pdf.py` | yes | Kanpur team pack: `pdf/DeepSetu_Kanpur_Colleges.pdf` and `DeepSetu_Kanpur_Colleges.xlsx`. Needs Microsoft Edge |
| `tools/build_kit_proposal.py` | yes | Proposal for Kanpur Institute of Technology: common proposal plus an internship page (Sales, HR, Operations, Digital Marketing; no duration, stipend or seat terms stated). Writes `pdf/DeepSetu_Proposal_KIT.pdf` (5 pages). `build_proposal.py` now takes a college name and extra pages |
| `tools/build_send_plan.py` | yes | `DeepSetu_First_Week_Plan.xlsx`: best 100 colleges, 20 a day for five days |
| `tools/build_brochure.py` | yes | One brochure for one college (6 pages for technical and mixed, 5 for others). Needs `logo_dark_alpha.png`, `logo_light.png` and Microsoft Edge |
| `tools/build_proposal.py` | yes | The common training and placement proposal (same for every college): `pdf/DeepSetu_Training_Placement_Proposal.pdf`, 4 pages |
| `tools/build_proposal_mail.py` | yes | Follow-up mails with the common proposal attached, one per college in `pdf/mail/sent_log.csv` (same To and Cc): `pdf/mail/Proposal_Kanpur/` (19 `.eml`, `recipients.csv`, zip). Drafts only, a human sends them |
| `tools/build_followup_mail.py` | yes | Follow-up mails to the colleges of a city already mailed (from `sent_log.csv`, skips any with a reply noted), their own brochure attached: `pdf/mail/Followup/<City>/` |
| `tools/build_send_plan.py` | yes | Day-by-day send plan: `pdf/mail/send_plan.csv`, `send_plan.md` and `site/data/plan.js` (names only). `python tools/build_send_plan.py 2026-12-19 20` (start date, mails a day). Sundays skipped; one college never twice in a day. Shown on the site page `plan.html` |
| `tools/build_kanpur_directory.py` | yes | Branded directory of Kanpur colleges (name, email, phone, mailed): `pdf/DeepSetu_Kanpur_College_Directory.pdf`, 5 pages, gitignored |
| `tools/build_common_mail.py` | yes | One mail with the common brochure (`build_brochure.py --common`) and the common proposal attached, for any single address: `pdf/mail/Common_<address>.eml` |
| `tools/build_quotation.py` | yes | Quotation template `DeepSetu_Quotation_Template.xlsx` (local): fill the yellow cells, totals calculate, save as PDF. GST 0 until the company's status is confirmed |
| `tools/build_mail.py` | yes | One `.eml` per college with its brochure attached, for a city and type, plus `recipients.csv` |
| `logo_dark_alpha.png`, `logo_light.png`, `icon_alpha.png` | yes | Company logos |
| `site/img/` | yes | Small logo copies used by the website |
| `tools/import_districts.py` | yes | Validates district research JSON and merges it into the CSVs. Holds the list of unsafe college domains |
| `tools/crawl_emails.py` | yes | Crawler for published emails. The auto-mode safety check blocked running it, so it has not been used |
| `outreach_master.csv` | no | 52 addresses, 31 institutions, from the directory PDF |
| `placement_contacts.csv` | no | Contacts found by web research, with source URL and confidence |
| `district_colleges.csv` | no | Researched colleges outside the original list: type, website, office phone |
| `social_links.csv` | no | Official social pages, with a `check` mark where doubtful |
| `kanpur_csjmu_names.csv` | no | 147 Kanpur colleges from the CSJMU affiliated list (April 2024), names only |
| `kanpur_phones.csv` | no | 27 office numbers for Kanpur colleges that had none, marked `official`, `check` or `listing` |
| `call_sheet.csv` | no | The 147 CSJMU colleges with blank call-note columns |
| `DeepSetu_*.xlsx` | no | Kanpur team data and the send plan |
| `pdf/` | no | All local PDFs, including brochures. One exception: `pdf/DeepSetu_College_Email_Directory.pdf`, the user's original directory, is committed |

The CSVs, Excel files and most PDFs exist **only on the user's computer**. Remind the user to back them up.

## Rebuild

Needs Python 3.10+ and `uv`. Node 22 only for browser tests. Run in this order:

```powershell
# 1. Data for the website. Everything below reads it.
uv run --with reportlab python tools/build_site_data.py

# 2. Analyst PDF and call_sheet.csv
uv run --with reportlab python tools/build_report.py

# 3. Kanpur team pack (PDF and Excel). Close the PDF first.
uv run --with reportlab --with openpyxl --with pypdf python tools/build_kanpur_pdf.py

# 4. First-week send plan. Optional argument: first Monday as YYYY-MM-DD
uv run --with openpyxl python tools/build_send_plan.py
```

Rebuilding the send plan **overwrites the file, including any "Sent" and "Reply" entries** the team typed in it. Copy it first.

To add a district: write `<district>.json` (format in the header of `tools/import_districts.py`), add the name to `CITY` there, run `python tools/import_districts.py <folder>`, then rebuild. A re-run replaces that city's rows, except cities in `ADD_ONLY` (Lucknow), which only gain rows.

To add or change contacts: edit `outreach_master.csv` or `placement_contacts.csv`, rebuild, then commit `site/data/data.js`.

## Sending a batch

```powershell
# City and college type as shown on the website, e.g. Kanpur Technical, Kanpur "Mixed / group"
uv run --with pillow --with segno --with reportlab python tools/build_mail.py Kanpur Management
```

It writes `pdf/mail/<City>/<Type>/`: the brochures, one mail file per college, `recipients.csv` and a zip. Rebuilding replaces the folder's mail files.

1. Check `recipients.csv`; open the college website for any `low` or `unverified` address. Check the domain has a mail server (`nslookup -type=mx domain`).
2. Show the user one mail and wait for their confirmation.
3. The user imports the `.eml` into **Drafts** in webmail (More, Import messages), checks it and presses Send.
4. Add the college to `pdf/mail/sent_log.csv`.

Recipients: placement office in To, head of the institute in CC, else the best official address. `ADDRESS` in the script overrides an address that cannot receive mail; `NAMES` tidies directory labels that would read badly. Keep it near 20 mails a day.

## The brochure

Cover (logo, college name, headline by college type), proposal, teaching areas and formats, then for technical and mixed colleges a 10-day faculty programme and project ideas, and last how we work and contacts with clickable Call, WhatsApp, Email and Website buttons. Decisions: no "Prepared for" label, no photos (the ones in the company proposal may show another organisation's classes), no fees, clients or trainer numbers, closing line "Let's have a first discussion". Technical headline: "Bridging your classrooms to real AI and cloud work".

## The common proposal

For 2nd to 4th year students, shared with any college (user's content, 14 Dec 2026): five programmes, 3 months on campus, technical Rs 1,500 per student per month, placement Rs 2,000 per student paid once, fees negotiable, free online soft skills training, certificates, pre and post assessment. The user confirmed the trainers previously taught at LPU, Chitkara University, Amity University and UPES Dehradun.

## The website (`site/`)

Live at https://workwithaastha.github.io/deepsetu_work/ (GitHub Pages, source `main`, path `/`). Navy and gold company brand: sidebar on wide screens, top bar on phones.

| Page | What it does |
|---|---|
| `index.html` | Counts and brochure downloads |
| `contacts.html` | Search, filter, sort, copy emails, CSV export |
| `drafts.html` | Draft per college; copy recipients, subject, body, follow-up, WhatsApp and Hindi text. **Copy with bold** bolds the college name, bullet headings and "free first discussion" (rules in `js/drafts.js`) |
| `tracker.html` | Filter by city, college type and status; 7-day follow-up reminder (`localStorage` key `ds-send`) |
| `call-sheet.html` | 442 colleges, script, status, notes, follow-up date (`ds-calls`). Says when a phone number needs confirming |
| `social.html` | Official social pages |

- Every list page has **Export shown** (follows the filters) and **Export all**.
- Tracker and call sheet exports have the same 13 columns: college, city or district, type, emails, phone, email status, date sent, days since sent, follow-up date, follow-up due, notes, call status, call date. The user chose these; keep message text and ranking details out.
- **Backup** and **Restore** (tracker and call sheet) save marks and notes to a JSON file and load it elsewhere. Restore accepts only known colleges and text fields.
- Marks save in one browser only and do not sync between people.

Rules for editing the site:

- **No inline scripts, inline `style=` attributes or inline event handlers.** The page CSP is `default-src 'none'; script-src 'self'; style-src 'self'`. Setting styles from JS through the CSSOM is fine.
- Set dynamic text with `textContent` or the `h()` helper in `js/common.js`. Never `innerHTML` with data.
- System fonts only. No external requests, analytics or cookies.
- Every page has `noindex`. Keep it. `robots.txt` disallows everything.
- Respect `prefers-reduced-motion` and keep labels and focus outlines.

Tests: page scripts have been checked with temporary jsdom scripts and headless Edge screenshots. They are **not committed**, so write equivalent checks after changing page scripts. The accessibility check has not been rerun since the restyle. To confirm a deploy: `gh run list --limit 2`, then check the live file. Pushes made close together cancel the earlier deploy, and the Pages build API can then report `errored` even though the newest run succeeds.

## Current numbers

- 433 emails across 272 institutions in 10 cities (99 free-mail). One draft per institution.
- 442 colleges on the call sheet; 271 with a phone number.
- Social pages for 198 institutions.
- Kanpur: 56 college profiles, 79 emails (25 high, 8 medium, 16 low, 31 unverified), 53 with a phone.
- Lucknow after the second round: 63 emails, 34 colleges with a draft.
- Send plan: 100 colleges, 93 `high` and 7 `medium` official-domain addresses. IIT, IIIT, IIM and NIT are left out.

Outside Kanpur and Lucknow, research covered about 30 to 40 likely buyers per district, not every college.

## Email setup for deepsetuai.in

Checked by DNS lookup on 2026-12-10: SPF present (`~all`), DKIM key published (selector `default`), DMARC `p=none` with no report address, reverse DNS `cp1.dnspark.in`. Records existing does not prove mail passes.

Still to do by the user: send a test to a Gmail address and confirm SPF, DKIM and DMARC show PASS; optionally set `_dmarc` to `v=DMARC1; p=none; rua=mailto:hr@deepsetuai.in`; ask the host for its hourly sending limit. Send 20 to 30 a day at first.

## Open items

- **Verify before sending.** Pages were read through a summarising fetch tool, not raw HTML. `high` means seen on the college's own site, `medium` means a search excerpt or decoded hidden address, `low` means a listing site.
- **Hindi text** needs a read by a Hindi speaker before first use.
- **Thin spots:** the web-search limit ran out near the end of Agra, Meerut, Gorakhpur and Varanasi.
- **No Kanpur phone:** JEF, Shahid Bhagat Singh Mahavidyalaya, Pt. R.K. Shukla College of Law, Babu Sukhdev Prasad Verma Law College.
- **No usable Lucknow contact:** SR Group, Techno Group, Bansal, IEM, Mumtaz PG, Karamat Husain college.
- **Identity unconfirmed:** KIPS and JEF full names; LMITM and CIMT; "SEG" in the directory PDF may be Sherwood Educational Group (check before mailing both).
- **CSJMU list names** cut or merged in the source are marked `*` in the Kanpur pack.
- **Unsafe college domains** (spam, casino or unrelated redirects) are listed in `tools/import_districts.py`. Do not link to them.
- **Analyst PDF** profiles and drafts still cover Kanpur and Lucknow only.
- **Brochure claims to confirm:** the 10-day programme was written for another university; deliverables, day split and trainer screening must be true in practice.
- **WhatsApp button** assumes +91 91319 72687 is on WhatsApp.
- **User housekeeping:** delete the IIT Kanpur test draft in the personal Gmail; remove the crawler permission rule from `.claude/settings.local.json`.
- **Website checklist:** not done: manual screen-reader and real-phone check; response headers (GitHub Pages cannot set HSTS or frame blocking); monitoring.

## Decisions so far

- Brand name for all outreach: **DeepSetu AI Technologies**. Sender name spelling confirmed: **Astha Shuka**.
- Draft only, no sending by the agent. The user reviews and sends.
- Order of outreach: Kanpur technical, then mixed groups, then management.
- Brochures are attached to the first mail.
- First audience: Kanpur and Lucknow, all colleges, including personal-mail contacts from the user's own PDF, flagged as such.
- **Medical colleges are left out** (medical, dental, nursing, pharmacy, paramedical, AYUSH), 12 Dec 2026. CSV rows are kept; `medical()` in `tools/build_site_data.py` and `MEDICAL` in `tools/build_report.py` filter them.
- Scope per district: likely buyers (universities, engineering, management, computer applications, larger PG colleges).
- Public hosting chosen after the user was warned that a static site cannot restrict access.
- No privacy page on the website.
- Brochure and pamphlets are downloadable from the dashboard.
- Messages end with a warm invitation ("We would love to hear from you as soon as possible. Let's connect...") and the signature. **No opt-out line** (user decision, 12 Dec 2026, after being told it raises spam risk). If a college asks to stop, never mail it again.
- Kanpur pack: for the team only, printer-friendly, with social pages, confidence labels, top 20, drafts, scripts, charts, index, Excel copy and blank follow-up columns.
- All local PDFs live in `pdf/`.
- Call-sheet notes are keyed by college name, so rebuilding the list does not move notes to another college.
- Agent-Reach (https://github.com/Panniantong/Agent-Reach) is installed on the author's machine for public web reads. Logged-in channels such as LinkedIn were **not** enabled, because they copy the user's Chrome login.
- Full email crawling was blocked by the auto-mode classifier, so new contacts came from web searches and page reads.

## Style

The user prefers short, direct answers. Caveman-style terse replies are active in this setup. Write code, commits and documents normally.

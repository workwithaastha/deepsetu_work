# DeepSetu college outreach: agent guide

Read this first. It tells you what this repo is, what is safe to do, where things stand and how to rebuild them.

Last updated: 2026-12-10.

## What this is

DeepSetu AI Technologies (https://deepsetuai.in) trains students and colleges in AI, software and cloud, and supplies trainers to institutes and companies. This repo supports outreach to colleges in **10 Uttar Pradesh districts**: Kanpur, Lucknow, Noida (Gautam Buddh Nagar), Ghaziabad, Prayagraj, Varanasi, Agra, Meerut, Gorakhpur and Bareilly.

- Owner and sender: **Astha Shuka, HR Manager**, hr@deepsetuai.in, +91 91319 72687. Messages also show the company contacts info@deepsetuai.in, +91 92143 87581.
- Offer in every message: student seminars and training, faculty development, trainer supply.
- Each college type gets its own pitch. Technical colleges get applied AI and cloud; others get AI literacy, no coding needed.

## Where things stand

- Research, drafts, website, Kanpur team pack and a first-week send plan are done.
- **No outreach mail has been sent from this project.** The next step belongs to the team: send one test mail, then start the plan on Monday 14 December 2026.
- Suggested next work, only if the user asks: recheck `low` and `unverified` addresses before mailing them; the same team pack for other cities; more districts after the first replies show which college types answer.

## Hard rules

1. **Never send email.** Draft only. A human sends after checking the recipients.
2. **Do not harvest personal contacts.** Collect institutional or college-published addresses (info@, admission@, placement@, principal@, director@). Do not search for individuals' personal Gmail, Yahoo or LinkedIn details. Names of office-holders may be used for greetings only, taken from official sources.
3. **Keep data files local.** This repo is **public**. Commit only `site/`, `index.html`, `tools/` and docs. CSVs, Excel files, `pdf/` and `discovered_raw.txt` are in `.gitignore`. Note that `site/data/data.js` is generated from the CSVs and is public.
4. **Label confidence.** Contacts from the directory PDF are `unverified`. Third-party listings are `low` or `medium`. Only an official college page earns `high`.
5. **No personal mobiles of staff** in any file. Mobiles that a college publishes as its office or helpline number are allowed.
6. **The connected Gmail connector is a personal account** (not hr@deepsetuai.in). Do not create drafts there for real outreach.
7. Do not add a permission rule to `.claude/settings.local.json` for yourself. The user adds permission rules.
8. Commit or push only when the user asks.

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
| `tools/build_send_plan.py` | yes | `DeepSetu_First_Week_Plan.xlsx`: best 100 colleges, 20 a day for five days |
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

## The website (`site/`)

Live at https://workwithaastha.github.io/deepsetu_work/ (GitHub Pages, source `main`, path `/`).

| Page | What it does |
|---|---|
| `index.html` | Counts and brochure downloads |
| `contacts.html` | Search, filter, sort, copy emails, CSV export |
| `drafts.html` | Draft per college; copy recipients, subject, body, follow-up, WhatsApp and Hindi text. **Copy with bold** bolds the college name, bullet headings and "free first discussion" (rules in `js/drafts.js`) |
| `tracker.html` | Top 20 per city, send status, 7-day follow-up reminder (`localStorage` key `ds-send`) |
| `call-sheet.html` | 442 colleges, script, status, notes, follow-up date (`ds-calls`). Says when a phone number needs confirming |
| `social.html` | Official social pages |

Notes and statuses save in one browser only and do not sync. Export CSV for a copy. Light and dark theme is saved per device (`ds-theme`). Ranking is a heuristic on college type and address quality, not a measure of interest.

Rules for editing the site:

- **No inline scripts, inline `style=` attributes or inline event handlers.** The page CSP is `default-src 'none'; script-src 'self'; style-src 'self'`. Setting styles from JS through the CSSOM is fine.
- Set dynamic text with `textContent` or the `h()` helper in `js/common.js`. Never `innerHTML` with data.
- System fonts only. No external requests, analytics or cookies.
- Every page has `noindex`. Keep it. `robots.txt` disallows everything.
- Respect `prefers-reduced-motion` and keep labels and focus outlines.

Tests: a jsdom smoke test and an axe-core accessibility check were run from a temporary folder before publishing. They are **not committed**, so write equivalent checks after changing page scripts. To confirm a deploy: `gh api repos/workwithaastha/deepsetu_work/pages/builds/latest --jq '.status + " " + .commit'`.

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
- **User housekeeping:** delete the IIT Kanpur test draft in the personal Gmail; remove the crawler permission rule from `.claude/settings.local.json`.
- **Website checklist:** not done: manual screen-reader and real-phone check; response headers (GitHub Pages cannot set HSTS or frame blocking); monitoring.

## Decisions so far

- Brand name for all outreach: **DeepSetu AI Technologies**. Sender name spelling confirmed: **Astha Shuka**.
- Draft only, no sending. The user reviews.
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

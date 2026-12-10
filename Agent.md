# DeepSetu college outreach: agent guide

Read this first. It tells you what this repo is, what is safe to do, and how to rebuild things.

## What this is

DeepSetu AI Technologies (https://deepsetuai.in) trains students and colleges in AI, software and cloud, and supplies trainers to institutes and companies. This repo supports outreach to colleges in **10 Uttar Pradesh districts**: Kanpur, Lucknow, Noida (Gautam Buddh Nagar), Ghaziabad, Prayagraj, Varanasi, Agra, Meerut, Gorakhpur and Bareilly.

- Owner and sender: **Astha Shuka, HR Manager**, hr@deepsetuai.in, +91 91319 72687. Messages also show the company contacts info@deepsetuai.in, +91 92143 87581.
- Offer in every message: student seminars and training, faculty development, trainer supply.
- Technical colleges get an applied AI and cloud pitch. All other colleges get an AI-literacy pitch (no coding needed).

Last updated: 2026-12-10.

## Hard rules

1. **Never send email.** Draft only. A human sends after checking the recipients.
2. **Do not harvest personal contacts.** Collect institutional or college-published addresses (info@, admission@, placement@, principal@, director@). Do not search for individuals' personal Gmail, Yahoo or LinkedIn details. Names of office-holders may be used for greetings only, taken from official sources.
3. **Keep data files local.** This repo is **public**. Only `site/`, `index.html`, `tools/` and docs are committed. CSVs, the PDF reports and `discovered_raw.txt` are in `.gitignore`. Do not commit them.
4. **Label confidence.** Contacts from the directory PDF are `unverified`. Web-search results are mostly third-party listings, so they are `low` or `medium`. Only an official college page earns `high`.
5. **No personal mobiles of staff** in any file.
6. **The connected Gmail connector is a personal account** (not hr@deepsetuai.in). Do not create drafts there for real outreach.
7. Do not add a permission rule to `.claude/settings.local.json` for yourself. The user adds permission rules.

## Files

| Path | Committed | What it is |
|---|---|---|
| `index.html` | yes | Redirects to `site/` |
| `site/` | yes | The outreach hub website (static HTML, CSS, JS) |
| `site/data/data.js` | yes (generated) | All data the site shows. Rebuild, do not hand-edit |
| `tools/build_site_data.py` | yes | CSVs to `site/data/data.js` |
| `tools/build_report.py` | yes | CSVs to `DeepSetu_Outreach_Analysis.pdf`. Also holds the email templates and college-type rules |
| `tools/import_districts.py` | yes | Validates district research JSON and merges it into the CSVs. Holds the list of unsafe college domains |
| `site/downloads/` | yes | Brochure and pamphlets (user chose to publish them) |
| `district_colleges.csv` | no | Colleges in the 8 other districts: type, website, office phone |
| `social_links.csv` | no | Official social pages, with a `check` mark where doubtful |
| `tools/crawl_emails.py` | yes | Crawler for published emails on college sites. The auto-mode safety check blocked running it, so it has not been used |
| `outreach_master.csv` | no | 52 addresses, 31 institutions, from `DeepSetu_College_Email_Directory.pdf` |
| `placement_contacts.csv` | no | Placement and other contacts found by web search, with source URL and confidence |
| `kanpur_csjmu_names.csv` | no | 147 Kanpur colleges from the CSJMU affiliated list (Apr 2024), names only |
| `call_sheet.csv` | no | The 147 colleges with segment, locality, phone, and blank call-note columns |
| `pdf/DeepSetu_Outreach_Analysis.pdf` | no | Analyst report. Its profiles, drafts and call sheet cover Kanpur and Lucknow; the contacts table covers all cities |
| `pdf/DeepSetu_College_Email_Directory.pdf` | yes (original) | Source directory from the user |
| `tools/build_kanpur_pdf.py` | yes | Kanpur team pack to `pdf/DeepSetu_Kanpur_Colleges.pdf` and an `.xlsx` in the root. Needs Microsoft Edge |
| `kanpur_phones.csv` | no | Office numbers researched for Kanpur colleges that had none, with a trust label; used by the team pack and the call sheet |
| `tools/build_send_plan.py` | yes | Best 100 colleges over five days to `DeepSetu_First_Week_Plan.xlsx` (not committed). Skips national institutes |
| Email setup (checked 10 Dec 2026) | n/a | deepsetuai.in has SPF, a DKIM key (`default`) and DMARC `p=none` with no report address. Send one test and confirm PASS before bulk mailing |
| `pdf/` | no | All local PDFs, including brochures. Website copies stay in `site/downloads/` |

## Rebuild

Needs Python 3.10+, `uv`, and Node 22 only if you run the browser tests.

```powershell
# Data for the website
uv run --with reportlab python tools/build_site_data.py

# Analyst PDF and call_sheet.csv
uv run --with reportlab python tools/build_report.py
```

`reportlab` is only needed because both scripts import `build_report.py`. If `uv` fails with a temp-file error, run it again.

To add a district: write `<district>.json` (format in the header of `tools/import_districts.py`), add the name to `CITY` there, run `python tools/import_districts.py <folder>`, then rebuild.

To add or change contacts: edit `outreach_master.csv` or `placement_contacts.csv`, rebuild, then commit `site/data/data.js`.

## The website (`site/`)

Pages: `index.html` (dashboard), `contacts.html`, `drafts.html`, `tracker.html`, `call-sheet.html`, `social.html`. Live at https://workwithaastha.github.io/deepsetu_work/ (GitHub Pages, source: `main`, path `/`).

- **Contacts:** search; filter by city, college type, role, confidence, address type; sort; copy one email, all visible, one per line, or selected rows; CSV export.
- **Email drafts:** copy recipients, subject, body, or everything. Technical colleges and others get different text.
- **Priority and tracker:** top 20 per city, send status, 7-day follow-up reminder (`localStorage` key `ds-send`), CSV export. The rank is a heuristic on college type and address quality.
- **Social pages:** official accounts linked from college websites; filter and CSV export.
- **Drafts also give:** follow-up, WhatsApp and Hindi texts (templates in `tools/build_report.py`).
- **Call sheet:** 460 colleges, script, status, notes, follow-up date. Notes save in the browser (`localStorage` key `ds-calls`) and do not sync between devices. Export CSV for a copy.
- Light and dark theme toggle, saved per device (`ds-theme`).

Rules for editing the site:

- **No inline scripts, inline `style=` attributes or inline event handlers.** The page CSP is `default-src 'none'; script-src 'self'; style-src 'self'`. Setting styles from JS through the CSSOM (`el.style.setProperty`) is fine.
- Set dynamic text with `textContent` or the `h()` helper in `js/common.js`. Never `innerHTML` with data.
- System fonts only. No external requests, analytics or cookies.
- Every page has `noindex`. Keep it. `robots.txt` disallows everything.
- Respect `prefers-reduced-motion` and keep labels and focus outlines.

Tests: a jsdom smoke test was run before publishing (16 checks covering dashboard, filters, copy, drafts, call-sheet saving). It is not committed. Re-run equivalent checks after changing page scripts.

## Current numbers

- 452 emails across 288 institutions in 10 cities (108 free-mail). One draft per institution.
- 460 colleges on the call sheet; 289 with a phone number.
- Social pages for 209 institutions.
- Kanpur and Lucknow data came first and is the most mixed in quality. The 8 other districts: about 30 to 40 likely buyers each, not every college.

## Open items

- **Verify before sending.** New-district pages were read through a summarising fetch tool, not raw HTML. `high` means seen on the college's own site, `medium` means a search excerpt or decoded hidden address, `low` means a listing site.
- **Thin spots:** the web-search limit ran out near the end of Agra, Meerut, Gorakhpur and Varanasi. Smaller colleges there are the likely gaps.
- **Unsafe college domains** (spam, casino or unrelated redirects) are listed in `tools/import_districts.py`. Do not link to them.
- **Not found:** KIPS Lucknow full name; LMITM and CIMT identity unconfirmed; "SEG" in the directory PDF may be Sherwood Educational Group (check before mailing both).
- **Lucknow second round (10 Dec 2026):** `import_districts.py` only adds rows for Lucknow, never replaces them. shiacollege.org carries injected spam and is blocked.
- **Domain mail setup:** confirm SPF, DKIM and DMARC for deepsetuai.in, and send 20 to 30 a day at first.
- **Website checklist:** not done: manual screen-reader and real-phone check; response headers (GitHub Pages cannot set HSTS or frame blocking).

## Decisions so far

- Brand name for all outreach: **DeepSetu AI Technologies**. Sender name spelling confirmed: **Astha Shuka**.
- No privacy page on the website (user decision).
- Brochure and pamphlets are downloadable from the dashboard (user decision).
- Scope per district: likely buyers (universities, engineering, management, computer applications, larger PG colleges).
- Call-sheet notes are keyed by college name, so rebuilding the list does not move notes to another college.

- Draft only, no sending. Reviewed by the user.
- First audience: Kanpur and Lucknow, all colleges, including personal-mail contacts from the user's own PDF, flagged as such.
- Public hosting chosen by the user after being warned that a static site cannot restrict access. The personal-mail filter on Contacts lets users hide those addresses.
- Agent-Reach (https://github.com/Panniantong/Agent-Reach) is installed on the author's machine for public web reads. Logged-in channels such as LinkedIn were **not** enabled, because they copy the user's Chrome login.
- Full email crawling was blocked by the auto-mode classifier, so new contacts came from web searches.

## Style

The user prefers short, direct answers. Caveman-style terse replies are active in this setup. Write code, commits and documents normally.

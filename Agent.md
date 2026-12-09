# DeepSetu college outreach: agent guide

Read this first. It tells you what this repo is, what is safe to do, and how to rebuild things.

## What this is

DeepSetu AI Technologies (https://deepsetuai.in) trains students and colleges in AI, software and cloud, and supplies trainers to institutes and companies. This repo supports outreach to colleges in **Kanpur and Lucknow, UP**.

- Owner and sender: **Astha Shuka, HR Manager**, hr@deepsetuai.in, +91 91319 72687.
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
| `tools/crawl_emails.py` | yes | Crawler for published emails on college sites. The auto-mode safety check blocked running it, so it has not been used |
| `outreach_master.csv` | no | 52 addresses, 31 institutions, from `DeepSetu_College_Email_Directory.pdf` |
| `placement_contacts.csv` | no | Placement and other contacts found by web search, with source URL and confidence |
| `kanpur_csjmu_names.csv` | no | 147 Kanpur colleges from the CSJMU affiliated list (Apr 2024), names only |
| `call_sheet.csv` | no | The 147 colleges with segment, locality, phone, and blank call-note columns |
| `DeepSetu_Outreach_Analysis.pdf` | no | Analyst report (summary, segments, strategy, risks, contacts, 30 drafts, call sheet) |
| `DeepSetu_College_Email_Directory.pdf` | yes (original) | Source directory from the user |

## Rebuild

Needs Python 3.10+, `uv`, and Node 22 only if you run the browser tests.

```powershell
# Data for the website
uv run --with reportlab python tools/build_site_data.py

# Analyst PDF and call_sheet.csv
uv run --with reportlab python tools/build_report.py
```

`reportlab` is only needed because both scripts import `build_report.py`. If `uv` fails with a temp-file error, run it again.

To add or change contacts: edit `outreach_master.csv` or `placement_contacts.csv`, rebuild, then commit `site/data/data.js`.

## The website (`site/`)

Pages: `index.html` (dashboard), `contacts.html`, `drafts.html`, `call-sheet.html`. Live at https://workwithaastha.github.io/deepsetu_work/ (GitHub Pages, source: `main`, path `/`).

- **Contacts:** search; filter by city, college type, role, confidence, address type; sort; copy one email, all visible, one per line, or selected rows; CSV export.
- **Email drafts:** copy recipients, subject, body, or everything. Technical colleges and others get different text.
- **Call sheet:** 147 colleges, script, status, notes, follow-up date. Notes save in the browser (`localStorage` key `ds-calls`) and do not sync between devices. Export CSV for a copy.
- Light and dark theme toggle, saved per device (`ds-theme`).

Rules for editing the site:

- **No inline scripts, inline `style=` attributes or inline event handlers.** The page CSP is `default-src 'none'; script-src 'self'; style-src 'self'`. Setting styles from JS through the CSSOM (`el.style.setProperty`) is fine.
- Set dynamic text with `textContent` or the `h()` helper in `js/common.js`. Never `innerHTML` with data.
- System fonts only. No external requests, analytics or cookies.
- Every page has `noindex`. Keep it. `robots.txt` disallows everything.
- Respect `prefers-reduced-motion` and keep labels and focus outlines.

Tests: a jsdom smoke test was run before publishing (16 checks covering dashboard, filters, copy, drafts, call-sheet saving). It is not committed. Re-run equivalent checks after changing page scripts.

## Current numbers

- 82 emails on the site across 43 institutions (22 Gmail, Yahoo or Rediffmail addresses).
- 30 tailored drafts (one institution with no known name was excluded).
- 147 CSJMU colleges on the call sheet (duplicates removed); phone numbers for 21.
- 13 colleges where no email was found: shown in a separate list on the Contacts page.
- One unidentified individual's address (an unassigned Yahoo recipient) is deliberately left out of the public data.

## Open items

- **KIPS Lucknow:** institution not identified. Needs the correct full name.
- **LMITM / CIMT:** listings may describe differently named colleges than the user's PDF (`directorlmitm@gmail.com`, `cimtlucknow@gmail.com`). Confirm which is current.
- **SRIMT:** website and phone only, no email found.
- **Placement emails:** only HBTU has a high-confidence dedicated address (`placement@hbtu.ac.in`). Most colleges publish none.
- **Call sheet phones:** 126 of 147 missing. Try the CSJMU affiliation office or local directories. Do not trust aggregator numbers without a check.
- **Unsearched colleges:** the larger PG colleges and the technical, management and some law colleges have been searched. Roughly 100 smaller degree, women's and education colleges have not.
- **Domain mail setup:** confirm SPF, DKIM and DMARC for deepsetuai.in, and send 20 to 30 a day at first.
- **Website checklist** (`d:\code\GITHUB\Skills\claude-toolkit\website-checklist.md`): not yet done: a manual screen-reader and real-device accessibility check, and response headers (GitHub Pages cannot set HSTS or frame blocking).

## Decisions so far

- Brand name for all outreach: **DeepSetu AI Technologies**. Sender name spelling confirmed: **Astha Shuka**.
- No privacy page on the website (user decision).
- Call-sheet notes are keyed by college name, so rebuilding the list does not move notes to another college.

- Draft only, no sending. Reviewed by the user.
- Chosen audience: Kanpur and Lucknow, all colleges, including personal-mail contacts from the user's own PDF, flagged as such.
- Public hosting chosen by the user after being warned that a static site cannot restrict access. The personal-mail filter on Contacts lets users hide those addresses.
- Agent-Reach (https://github.com/Panniantong/Agent-Reach) is installed on the author's machine for public web reads. Logged-in channels such as LinkedIn were **not** enabled, because they copy the user's Chrome login.
- Full email crawling was blocked by the auto-mode classifier, so new contacts came from web searches.

## Style

The user prefers short, direct answers. Caveman-style terse replies are active in this setup. Write code, commits and documents normally.

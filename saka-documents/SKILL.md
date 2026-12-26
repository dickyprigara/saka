---
name: saka-documents
description: Make a case study, PRD (product requirements document), slide deck, one-page report, resume or portfolio as a finished PDF in the Saka style (navy, clean, sourced). Use when the user asks for a case study, project write-up, PRD, product spec, slides, presentation, one-pager, short or monthly report, resume, CV or portfolio in this style, or anything "in Saka style", in English or Indonesian.
---

# Saka documents

Saka documents help a busy reader see the point, check the facts and know what happens next. The output is a PDF: A4 for documents, 16:9 for slides. Slides can also be an editable PowerPoint file.

| Type | Use it for | Template | Guide | Page limit |
|---|---|---|---|---|
| Case study | Showing past or current work | `templates/case-study.html` | `references/case-study.md` | 4 |
| PRD | Agreeing what to build and why | `templates/prd.html` | `references/prd.md` | 6 |
| Slides | Presenting a problem and getting a decision | `templates/slides.html` | `references/slides.md` | 12 |
| One-page report | Giving a busy reader the conclusion, the numbers and the next step | `templates/one-pager.html` | `references/one-pager.md` | 1 |
| Resume | Applying for a job; readable by hiring software | `templates/resume.html` | `references/resume.md` | 2 |
| Portfolio | Showing several projects in one file | `templates/portfolio.html` | `references/portfolio.md` | 8 |

Read only the guide for the type you make. If the request fits none of them (a letter, a long report), say that it has no template yet. Offer to make it with `assets/saka.css` and the rules below, and don't pretend a template exists.

## Steps

1. **Read `profile.md`** for the author's name, role and contact. What the user says now wins over the profile.
2. **Collect facts before writing.** Use what the user gave: files, chats, links. Read the guide for the type. If two sources disagree, don't pick silently: ask, or list it as an open question.
3. **Ask once, briefly, for what only the user knows**: their own role, the team, dates, the result. If they can't answer or aren't there, mark the gap in the document as "Not measured yet" or leave the optional section out. Never fill a gap with a plausible guess.
4. **Copy the template** to the working folder and fill it. Remove every `[[...]]` and every optional block that you don't use.
5. **Numbers worth comparing?** Read `references/charts.md` before adding a chart. Charts are written as numbers and drawn by the script, never by hand.
6. **Build**: `python3 <skill>/scripts/build.py my-doc.html --out Name_Type_Project.pdf`. The page limit comes from the type; `--max-pages` changes it. It writes the PDF and one PNG per page, then runs the checks. One-page reports and resumes are fitted to the page automatically: roomier or tighter spacing, never below 9pt. It exits with an error if a check fails. For a resume, add `--docx` for a Word copy. For slides, add `--pptx` when the user wants PowerPoint, Google Slides or something they can edit (needs `python-pptx`).
7. **Look at every PNG.** Fix cut-off text, a heading alone at the bottom, a mostly empty last page, or a short table split across pages (only the PRD requirements table may continue on the next page). Build again.
8. **Fix what the build reports yourself; never hand the user a failed build.**
   - "Cut about N words": you cut them. Drop background first, then repeated points, then the weakest finding or oldest detail. Keep the conclusion, bad news, sources, limits and anything that is needed to act safely. Say in the reply what you cut.
   - "ASK THE USER": a source, status, owner, date or test is missing. The build still works and shows the gap ("No source given", "No owner yet"). Ask the user all the questions together, once, in plain words. Put in the answers and build again. If they don't know, or don't answer, deliver it with the gaps showing and list them in the reply. Never refuse, never fill a gap with a guess, never hide it.
   - A number that was only the user's own guess is not a result. Offer to leave it out, or label it `Estimate` with "my own guess".
9. **Deliver the PDF.** In the reply, list the facts the user should confirm, above all anything about their personal role or decisions.

## Rules that never bend

- **Never invent** a number, result, quote, user or date. No "about 30% faster" without a measurement.
- **Every number shows its source**: a link, a document name, "example data", or "No source given" when the user can't name one.
- **Every result has a status**: `Measured`, `Estimate`, `Observed` or `Not measured yet` (`Not measured` for finished work). `Observed` means the author saw it but has no figure to show. A target is not a result. Portfolios add `Delivered` and `Proposed`. A resume has no labels, so say it in words: "(team estimate)".
- **Say "I" only for what the author did.** Name the team's or an AI tool's part when it was theirs.
- **Never write a requirement nobody asked for as if it were agreed.** Mark your own suggestions in the reply so the user can accept or drop them.
- **Leave out what may be confidential**: employer data, client names, recruitment tests. If unsure, ask, and until then use a neutral description.

## Look

- Titles state the point as a sentence. Not "Overview" but "Research costs more than a small shop can pay".
- One orange item per chart: the value to notice. Everything else is navy or grey.
- Green, amber and red are for status only, always with a word.
- Bold and size give emphasis. No italics, emoji, gradients or shadows.
- Tables: text left, numbers right. Never go below 9pt, or 24px on slides.
- Stay inside the page limit. The build tightens the layout; you cut the words that still don't fit.

## Writing

- Plain, short sentences and common words. Sentence case in headings.
- Write in the user's language. For Indonesian set `lang="id"` and use the Indonesian labels in the guide.
- No slogans and no "leveraged", "seamless" or "cutting-edge".

## Files

- `profile.md`: the author's details. Remove them before sharing this skill with others.
- `scripts/chart.py`: draws bar, horizontal bar and line charts, and refuses data it can't draw honestly.
- `scripts/ats.py`: checks how hiring software reads a resume, compares it with a job post and writes the Word copy.
- `scripts/pptx_export.py`: writes the PowerPoint file from the measured slides.
- `assets/saka.css`: colours, type and components. It follows the Saka design system; if Saka changes, update this file too.
- `assets/saka-slides.css`: slide sizes and layouts, added on top of `saka.css`.
- `assets/fonts/`: Plus Jakarta Sans and its licence (SIL Open Font License 1.1). Keep them together. PDFs carry the font inside. A PowerPoint file doesn't: when you deliver one, also give the user the three files in `assets/fonts/install/` and tell them to install these once.

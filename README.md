# Saka

**An open-source design system and AI document engine that checks the evidence, not only the layout.**

Saka is a skill for Claude, plus the design system behind it. It turns your facts into case studies, product requirements (PRDs), slides, one-page reports, resumes and portfolios that a reader can check.

Every chart shows its source and every result says how sure you are. If something is missing, Saka asks you, and shows the gap when nobody knows.

| Case study | PRD | Charts |
|---|---|---|
| ![First page of a case study](docs/case-study.png) | ![Requirements table of a PRD](docs/prd.png) | ![Line and bar charts](docs/charts.png) |

| One-page report | Resume | Portfolio |
|---|---|---|
| ![One-page report with three key numbers, a chart and two actions](docs/one-pager.png) | ![One-page resume of a made-up person](docs/resume.png) | ![First page of a portfolio with a table of projects](docs/portfolio.png) |

![A slide with a chart of six service scores](docs/slides.png)

## Why I built it

AI tools can make a document look finished before its facts are. I wanted my own product documents to look clean and to be honest about what is proven, so the rules are part of the tool.

## What it checks

**It asks you** when a fact is missing that only you can know:

- where a number or chart comes from
- how sure you are of a result: measured, estimated, observed or not measured
- who takes care of an action or an open question
- how important a requirement is, and how to test it
- when and where you had a job or did a project

If you don't know, you still get your document. It says "No source given" or "No owner yet", so the reader can see the gap.

**It stops** when the document itself is broken:

- a section or placeholder is still empty
- a chart has no title, or its bars don't start at zero
- a resume loses a word or its order when software reads it
- a slide has text below 24px, runs off the edge or has a title that isn't a full point

It can't tell whether a fact is true. That is still your job.

## What it does for you

- **Fits the page.** Bring long notes. Claude picks what the reader needs, and the build adjusts spacing and text size until a report fits one page and a resume fits two. Text never goes below 9pt. If it is still too long, the build says how many words to cut and Claude cuts them and tells you which.
- **Writes a resume that hiring software (ATS) can read.** One column, standard headings, real text. The build reads the finished PDF back with up to three programs to check that no word is lost or joined to another. You also get a Word copy, and a list of job post terms that your resume doesn't mention.

There is no single ATS standard, so nobody can promise that a resume will pass every system.

## Use it

1. Download this repository.
2. Fill in `saka-documents/profile.md`.
3. Zip the `saka-documents` folder and add it to Claude as a skill.
4. Ask: "Make a case study about my project."

To build a document without Claude, you need Python 3 with Playwright and Chromium (or WeasyPrint), and Poppler for the page checks:

```bash
python3 saka-documents/scripts/build.py examples/case-study.html --out case-study.pdf
```

For slides, add `--pptx` to get an editable PowerPoint file as well (needs `python-pptx`). For a resume, `--docx` adds a Word copy (needs `python-docx`) and `--terms terms.txt` compares it with a job post. Resume checks work best with `pypdf` and `pypdfium2` installed.

## The font

Plus Jakarta Sans comes with Saka, so there is nothing to look for.

- **PDF:** the font is inside the file. Nobody has to install anything.
- **PowerPoint:** install the three files in `saka-documents/assets/fonts/install/` once on each computer that opens the file. Without them, PowerPoint uses another font.
- **Google Slides:** already has the font.

## What's inside

| Folder | What it holds |
|---|---|
| `saka-documents/` | The skill: instructions, six templates, the chart script and the checks |
| `design-system/` | Colors, type, spacing and 10 interface components, with light, dark and high-contrast themes |
| `examples/` | A case study, a PRD, a slide deck, a one-page report, a resume, a portfolio and sample charts, as HTML and PDF |

The component previews need the page around them that Claude's design system viewer provides, so opening one alone shows a blank page.

The case study, PRD and one-page report are about MarketLens, a prototype of mine. Its concept screen in the case study and the sample charts use made-up numbers, and they say so. The slide deck is a separate, anonymous example with made-up numbers. The resume and portfolio belong to a made-up person.

## Limits

- Six document types: case study, PRD, slides, one-page report, resume and portfolio. Slides can be a PDF or an editable PowerPoint file.
- Three chart types: bar, horizontal bar and line. No negative values yet.
- English and Indonesian labels.
- The resume has been checked with three PDF readers, not inside a real hiring system.
- Tested on a few of my own documents so far.

## How it was made

I set the direction, made the choices and reviewed the results. Claude (Anthropic) wrote the code and helped with the design.

The idea of a document skill and of a one-page report template, the chart limits and the "do we need a chart?" test were inspired by [Kami](https://github.com/tw93/Kami) by Tw93 (MIT). Saka's templates and scripts were written separately.

## License

Saka is under the [MIT License](LICENSE). It includes:

- Plus Jakarta Sans by the Plus Jakarta Sans Project Authors, under the SIL Open Font License 1.1
- React and ReactDOM 18.3.1, under the MIT License

Their license texts are next to their files.

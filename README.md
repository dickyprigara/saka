# Saka

Saka helps you make case studies, product requirements (PRDs) and slides that a reader can check. It is a skill for Claude, plus the design system behind it.

Every chart needs a source, and every result says how sure you are: measured, estimated, observed or not measured.

| Case study | PRD | Charts |
|---|---|---|
| ![First page of a case study](docs/case-study.png) | ![Requirements table of a PRD](docs/prd.png) | ![Line and bar charts](docs/charts.png) |

![A slide with a chart of six service scores](docs/slides.png)

## Why I built it

AI tools can make a document look finished before its facts are. I wanted my own product documents to look clean and to be honest about what is proven, so the rules are part of the tool.

## What it checks

The build stops when:

- a section or placeholder is still empty
- a chart has no title or source, or its bars don't start at zero
- a result has no status
- a requirement has no priority or no clear way to test it
- an open question has no owner or deadline
- a slide has text below 24px, runs off the edge or has a title that isn't a full point

It can't tell whether a fact is true. That is still your job.

## Use it

1. Download this repository.
2. Fill in `saka-documents/profile.md`.
3. Zip the `saka-documents` folder and add it to Claude as a skill.
4. Ask: "Make a case study about my project."

To build a document without Claude, you need Python 3 with Playwright and Chromium (or WeasyPrint), and Poppler for the page checks:

```bash
python3 saka-documents/scripts/build.py examples/case-study.html --out case-study.pdf
```

For slides, add `--pptx` to get an editable PowerPoint file as well (needs `python-pptx`). Install the free font Plus Jakarta Sans so it looks the same.

## What's inside

| Folder | What it holds |
|---|---|
| `saka-documents/` | The skill: instructions, three templates, the chart script and the checks |
| `design-system/` | Colors, type, spacing and 10 interface components, with light, dark and high-contrast themes |
| `examples/` | A case study, a PRD, a slide deck and sample charts, as HTML and PDF |

The component previews need the page around them that Claude's design system viewer provides, so opening one alone shows a blank page.

The case study and PRD are about MarketLens, a prototype of mine. Its concept screen and the sample charts use made-up numbers, and they say so. The slide deck is a separate, anonymous example with made-up numbers.

## Limits

- Three document types: case study, PRD and slides. Slides can be a PDF or an editable PowerPoint file.
- Three chart types: bar, horizontal bar and line. No negative values yet.
- English and Indonesian labels.
- Tested on a few of my own documents so far.

## How it was made

I set the direction, made the choices and reviewed the results. Claude (Anthropic) wrote the code and helped with the design.

The idea of a document skill, the chart limits and the "do we need a chart?" test were inspired by [Kami](https://github.com/tw93/Kami) by Tw93 (MIT). Saka's templates and scripts were written separately.

## License

Saka is under the [MIT License](LICENSE). It includes:

- Plus Jakarta Sans by the Plus Jakarta Sans Project Authors, under the SIL Open Font License 1.1
- React and ReactDOM 18.3.1, under the MIT License

Their license texts are next to their files.

# Slides: a deck people can follow in the room and read later

The output is a 16:9 PDF, plus a text file with the speaker notes. With `--pptx` you also get an editable PowerPoint file: text, tables, shapes and charts are real objects, and the notes are in the notes pane.

Tell the user two things about the PowerPoint file: it needs the free font Plus Jakarta Sans installed to look the same (Google Slides already has it), and status labels become coloured text. If they change it in PowerPoint, the checks no longer apply.

## The order

1. **Cover:** the promise as a sentence, who it is for, the date.
2. **Summary:** the whole story on one slide, for people who read only this.
3. **What is happening:** the evidence, one point per slide.
4. **Why:** the cause.
5. **What to do:** the plan, with owners.
6. **How we will know:** measures, targets and status.
7. **Decision:** what you need, from whom.

Leave out a step the story doesn't need. Twelve slides at most; put detail in a document.

## One slide

- One point, stated in the title as a sentence. Reading only the titles should tell the story.
- One main thing to look at: a chart, a table, three big numbers or a few steps. Never two charts.
- About 60 words at most. The rest goes in `<aside class="notes">`.
- Nothing below 24px, and nothing outside the slide. The build checks both when it uses Chromium.
- Charts use `"size": "slide"` and `"show_title": false`, because the slide title already says it.
- Figures outside a chart need a `source` line, just as in a document.

## Blocks

`numbers` (big figures, three at most, one `hot`), `steps`, `table` (five rows at most), `split` (chart and a short text), `notice` (the decision).

## Making a real deck anonymous

- Remove the company, product, place and people, and check the notes and file name too.
- Exact figures can identify a company. Replace them, keep the pattern, and write "Example data" on every slide that has them. Never present a replaced number as real.
- Follow any confidentiality rule on the original. If the rule is unknown, ask before it goes public.

## Indonesian labels

Summary: Ringkasan. What is happening: Kondisi saat ini. Why: Penyebab. The plan: Rencana. How we will know: Ukuran keberhasilan. Decision: Keputusan. Owner: Penanggung jawab. Today: Saat ini. Target: Target. Source: Sumber. Example data: Data contoh.

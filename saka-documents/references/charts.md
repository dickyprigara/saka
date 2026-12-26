# Charts

Never draw a chart by hand. Write the numbers; `scripts/chart.py` draws them each time the document is built, so a bar can't disagree with its number.

## Do we need one?

Ask: would a sentence teach the reader just as much? If yes, write the sentence. A chart must add a comparison, a ranking or a change over time. One chart answers one question.

## Which one?

| The reader needs to see | Type | Limit |
|---|---|---|
| A ranking, or parts of a whole | `hbar` | 12 bars |
| A few amounts side by side, or two points in time | `bar` | 8 categories, 3 series |
| Change over time | `line` | 3 to 12 points, 3 lines |
| Exact values | A table | |

There is no pie or donut: people compare bar lengths more easily. Over the limit: group small items as "Other", or make two charts. Don't loosen the limit.

## Rules

- The title states the insight: "Price complaints passed waiting time in November", not "Complaints by month". Check that the numbers really show it.
- Give a `source`. Without one, the chart says "No source given" and the build asks for it. Made-up numbers say "Example data".
- One orange `focus`: the thing the title talks about. No focus is fine too.
- Bars start at zero. A line may start higher with `"zero": false`; the note then says so.
- Use exact values and let `decimals` round them for display.
- Sort an `hbar` by size, unless the order means something.
- A refused chart means the data is wrong or unclear. Fix the data or ask; never work around the script.

## How to write one

```html
<script type="application/json" data-chart>
{"type": "line", "title": "Price complaints passed waiting time in November",
 "categories": ["Sep", "Oct", "Nov", "Dec"],
 "series": [{"name": "Price", "values": [19, 26, 34, 41]}, {"name": "Waiting time", "values": [28, 28, 27, 27]}],
 "focus": "Price", "suffix": "%", "note": "Share of posts.", "source": "Example data"}
</script>
```

If the section heading already states the insight, add `"show_title": false`. For Indonesian add `"lang": "id"`. All options are listed at the top of `scripts/chart.py`.

The chart limits and the "do we need one?" test were inspired by Kami (github.com/tw93/Kami, MIT licence). The script was written for Saka.

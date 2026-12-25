Build pages, documents and slides that people can check and trust. Saka shows facts plainly, keeps everything on one steady grid and gives the reader one clear next step.

## Principles

- **Facts first.** Lead with the answer, then show the evidence.
- **Show where it comes from.** Every figure has a source, a date or a label such as "estimate" or "example data".
- **One next step.** Each screen has one `primary` button; each slide makes one point.
- **Same thing, same look.** A state, color or word means one thing everywhere.
- **Plan for bad days.** Design the loading, empty and error views with the main one.

## Color

- Set pages on `bg` or `bg-subtle` and put content on `surface` with a `border`.
- Use `accent` (navy) for the primary action, selected states and key figures. Keep it under a tenth of the screen.
- Use green, amber and red only for status, always with a word. Never use them as decoration.
- Use `chart-2` (orange) for the value the reader should notice. Everything else in the chart is `chart-1` or `chart-3`.
- Use the High contrast theme when `prefers-contrast: more` is set.

## Type

- Set everything in Plus Jakarta Sans, a free font by Tokotype. Its fallback is the system font, then Arial.
- Use the six screen styles as they are. Emphasize with weight, not with a new size.
- Use tabular figures wherever numbers line up.
- On slides, use the `slide-*` styles and nothing below `slide-small` (24px).

## Layout and shape

- Space everything on the 4px scale. Use `space-6` inside cards and `space-8` between sections.
- Use `radius-sm` for controls and `radius-md` for containers. Nothing is a pill.
- Separate with a `border`, not a shadow. `shadow-overlay` is for dialogs and menus.
- Align text left and numbers right.

## Data

- Choose a `DataTable` for exact values and a `BarChart` for a comparison.
- Start bars at zero and print the value beside each bar.
- Write "not found" or "not measured yet" where data is missing.

## Writing

- Use sentence case and short, plain sentences.
- Start buttons with a verb: "Save report", "Add a source".
- Put help above the field. Errors say how to fix the problem: "Enter a full address, like dana@example.com".
- No emoji and no slogans.

## Accessibility

- Text meets 4.5:1 in Light and Dark and 7:1 in High contrast.
- Keyboard focus is a 3px `focus` ring with a 2px gap.
- Buttons, fields and tabs are at least `control` (44px) high.
- Nothing moves by itself.

## Icons and logo

- Use one outline icon set, such as Lucide (open source), beside a word.
- There is no logo. Set the name in Plus Jakarta Sans, weight 700.

## Licenses

- Plus Jakarta Sans: SIL Open Font License 1.1. Copyright 2020 The Plus Jakarta Sans Project Authors. The license text is in `fonts/PlusJakartaSans-LICENSE.txt`.
- React and ReactDOM 18.3.1: MIT License. Copyright Facebook, Inc. and its affiliates. The license text is in `components/lib/REACT-LICENSE.txt`.
- Keep both license files with Saka whenever you share its files. Never sell the font file by itself.
- Slides, PDFs and images made with the font need no credit.

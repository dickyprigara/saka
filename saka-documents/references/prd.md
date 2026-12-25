# PRD: what each section must answer

A PRD lets a designer, an engineer and a decision maker agree on the same thing before work starts. All sections are required except Sources, which is needed as soon as an outside figure appears.

| Section | Must answer | Leave out |
|---|---|---|
| Title | What the user will be able to do | The feature name alone |
| Facts | Owner, status, version and date, release | |
| In short | Problem, proposal, what is needed from the reader | Background |
| The problem | Who has it, evidence, what happens if nothing is done | The solution |
| Users | Main user and the job to be done: "When..., I want..., so I can..." | Invented personas and quotes |
| Goals and limits | Up to three goals; what this version will not do | Goals no metric covers |
| How it works | The main path in three to five steps | Screens nobody designed |
| Requirements | ID, need, priority, how we know it works | Technical design |
| Success metrics | Metric, today, target, status | Targets shown as results |
| Risks | What could go wrong and the answer to it | Risks without an answer |
| Rollout | Stages and what must be true to move on | Dates nobody agreed |
| Open questions | Question, owner, needed before | |

## Requirements

- One need per row. Write what the user can do, not how it is built.
- MoSCoW: **Must** (it fails without this), **Should** (important, can wait a little), **Could** (nice to have). **Won't** goes under "Not in this version".
- Keep Must at 60% or less.
- "How we know it works" is something a tester can say yes or no to. Good: "Uploading the same file twice adds it once." Bad: "Upload is easy."
- Number them R1, R2 and never reuse a number.

## Metrics

Use the statuses Measured, Estimate and Not measured yet. If no target was agreed, write "To be set" and add an open question. Never make up a target.

## Questions to ask when facts are missing (pick at most four)

1. Who is the first user, and what do they do today instead?
2. What must be true for you to call this a success?
3. What is out of scope or already ruled out?
4. What limits apply: date, budget, team, law, existing systems?

## For a job test

State every assumption as an assumption. Follow the test's own format and page limit first. Don't reuse the company's material elsewhere.

## Indonesian labels

In short: Ringkasan. The problem: Masalah. Users: Pengguna. Goals and limits: Tujuan dan batasan. Goals: Tujuan. Not in this version: Tidak termasuk versi ini. How it works: Cara kerja. Requirements: Kebutuhan. Need: Kebutuhan. Priority: Prioritas. How we know it works: Kriteria penerimaan. Must/Should/Could: Wajib/Penting/Tambahan. Success metrics: Ukuran keberhasilan. Today: Saat ini. Target: Target. Risks: Risiko. Response: Penanganan. Rollout: Tahap rilis. Open questions: Pertanyaan terbuka. Owner: Penanggung jawab. Needed before: Dibutuhkan sebelum. Not measured yet: Belum diukur. To be set: Belum ditentukan. Sources: Sumber.

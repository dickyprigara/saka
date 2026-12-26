# Resume: what each section must answer

A recruiter gives a resume a quick first look, and hiring software may read it before a person does. So it has one column, standard headings and real text. Two pages at most; one is enough for under about five years of work. The build adjusts spacing and text size to fit.

| Section | Must answer | Leave out |
|---|---|---|
| Contact | Name, target job, city, phone, email, links | Photo, birth date, religion, marital status, ID number, full address |
| Summary | What the person does, where, and the strongest proof. Two or three sentences | "Results-oriented", "passionate", "hard-working" |
| Experience | Newest first: title, company, dates, what they did and what changed | Duties with no result or purpose |
| Projects (optional) | Project, own role, result, link | Projects already explained in full under Experience |
| Skills | Grouped, and only skills the person can discuss in an interview | Star ratings and skill bars |
| Education | Degree, school, years | School before university, once there is a degree |
| Certifications (optional) | Name, issuer, year | Expired ones without saying so |

If an employer's form asks for a photo or personal details, give them there and not in this file.

## Bullets

- Start with a verb. One idea, two lines, 35 words at most. Three to six per job.
- Say from what to what: "raised monthly sales from 5 to 15 units" beats "raised sales by 200%".
- A resume has no status labels, so the words must carry them: "about 20% cheaper (finance team's estimate)". If the number is only the person's own guess, leave it out and say what changed.
- "Led", "built" and "owned" only for what the person did. Otherwise "helped", "managed delivery of" or "with a team of 6".
- Two things that happened together are not cause and effect. Write "after the change".

## Hiring software (ATS)

There is no single ATS standard: each system reads files its own way, and none publishes a score to aim for. These rules cover the problems that hiring systems and career offices warn about. The build checks each one.

| Rule | Why |
|---|---|
| One column. No tables, text boxes, pictures or icons | Software may mix up the order or skip them |
| Name and contact in the page itself, no page header, footer or page numbers | Headers and footers are often skipped |
| Standard headings: Summary, Experience, Skills, Education | Software files the text under them |
| Job title in full, then company and dates on the next line | It links the three to one job |
| Dates like "Mar 2023 – Present" | Software works out years of experience from them |
| Real text and real fonts, under 2.5 MB | Scans and drawn letters can't be read |
| Plain bullets. "From 5 to 15", not an arrow | Symbols may be dropped |

The build reads the finished PDF back with up to three programs and fails if a word is lost, joined to another or out of order. It also saves that text (`...-as-software-reads-it.txt`): show it to the user if they worry.

Follow the file type in the job post. If it names none, use the PDF. If a form fills in the details wrongly, try the Word copy (`--docx`).

Don't promise that a resume will "pass". Good format only makes it readable; a person or a search still looks for the right experience. Never hide keywords in white text or repeat them.

A portfolio is for people, not for these systems. Link to it from the resume, and keep every fact an employer must see in the resume itself.

## Matching a job post

1. Pull the 10 to 20 terms that matter from the post: job title, skills, tools, certificates. Write them to a file, one per line, spelled as in the post.
2. Build with `--terms terms.txt`. It lists the terms that the resume does not contain.
3. Show the missing ones to the user and ask which are true. Add only those, inside a real bullet or the skills list. Leave the rest out.
4. Write a short form out once if the post does: "Standard Operating Procedure (SOP)".


Use the job post's own words where they are true: "stakeholder management" if the post says so. Never add a skill, tool or year of experience the user didn't confirm. Reorder and cut first; don't rewrite facts. List every change in the reply.

## Questions to ask when facts are missing (pick at most four)

1. Which job is this for? Paste the post if you have it.
2. What changed because of your work, from what to what, and who counted it?
3. Which parts did you do yourself?
4. What are the exact start and end months?

## Indonesian labels

Summary: Ringkasan. Experience: Pengalaman kerja. Projects: Proyek. Skills: Keahlian. Education: Pendidikan. Certifications: Sertifikasi. Present: Sekarang.

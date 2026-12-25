# ResumeMatch

Paste your resume and a job description. ResumeMatch shows your keyword
match score, exactly which job skills you already mention, which ones are
missing, and how your resume structure holds up — before you hit apply.

![ResumeMatch home screen](docs/screenshot-home.png)

## Why

Most job applications disappear into a black box. Recruiters and ATS
software scan for the skills named in the job post, but applicants rarely
check whether their resume actually mentions them. ResumeMatch makes that
check transparent and instant: no sign-up, no upload to a random service,
and an honest explanation of every number it shows.

**Honest note:** ResumeMatch is a transparent keyword heuristic, not a
real ATS. No tool can guarantee an interview. It only adds value if you
add missing keywords you genuinely have experience with — never invent
skills.

## Features

- **Match score ring** — percentage of the job's detected skills that your
  resume mentions, plus a weighted score based on how often the job post
  repeats each skill (its emphasis signal)
- **Matched / missing skill chips** — every skill labelled with how many
  times the job post mentions it, so you fix the important gaps first
- **90+ skill taxonomy with aliases** — JS → JavaScript, Node → Node.js,
  Postgres → PostgreSQL, and word-boundary matching so "Java" never
  false-matches inside "JavaScript"
- **Resume structure checks** — contact email, profile link, experience /
  education / skills / projects sections, action verbs, quantified
  results, and length
- **Prioritised suggestions** — concrete next fixes, not generic advice
- **Paste or upload** — resume as pasted text, `.txt`, or text-based `.pdf`
- **Downloadable Markdown report** of the full analysis
- **One-click sample** — a sample resume + job that scores 50% so you can
  see matched and missing skills immediately
- **Private by design** — text is analysed in memory only, never stored

![Match score and missing keywords](docs/screenshot-results.png)

![Structure checks and suggestions](docs/screenshot-checks.png)

## Tech stack

Python · Flask · pypdf · vanilla JS single-page UI · pytest

## Run locally

```bash
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000
```

Try it with the files in `sample_data/`, or click **Load sample**.

## Tests

```bash
pip install pytest
python -m pytest tests -q
```

26 tests cover skill extraction and aliases, false-positive guards,
scoring (plain + weighted), section detection, structure checks, the
Markdown report, and the HTTP API including `.txt` upload.

## Deploy

`render.yaml` is included for a free Render web service. Two honest notes:

- Free hosting **sleeps when idle**, so the first request after a quiet
  spell takes a few seconds to wake.
- Resume text is processed **in memory only** and never written to disk
  or stored on the server.

## License

MIT — see [LICENSE](LICENSE). Built by Zohaib Ullah, Full-Stack Developer.

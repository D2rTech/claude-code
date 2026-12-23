# Level I mock exams

A practice app with a full timed mock and random topic tests. Independent of, and not endorsed by, CFA Institute.

## Run

```sh
python3 app.py            # http://127.0.0.1:8000  (Python 3.10+, no dependencies)
python3 -m unittest -qb tests.test_app
```

## What it does

- **Full mock:** 180 three-option questions, two 135-minute sessions of 90, optional break, session 1 locks when it ends,
  auto-submit on timeout, flag and navigate, no negative marking, score and review by topic.
- **Topic tests:** 10 to 30 random questions, 90 seconds each.
- **Question bank:** 145 hand-written conceptual questions plus calculation generators that draw new numbers each time.
  All are original. None come from past or leaked exams.

Topic counts and 2027 names live in `mock/blueprint.py`. The weight ranges there come from prep-provider summaries,
so check them against CFA Institute's published outline for your exam window.

## Add questions with RAG

```sh
pip install -r requirements.txt
rag/fetch_sources.sh                     # OpenStax Principles of Finance
python3 -m rag.store                     # index everything in rag/sources.json
ant auth login                           # or set ANTHROPIC_API_KEY
python3 -m rag.generate --topic fixed_income --count 10
```

Restart the app to load the new questions. Generation calls the Claude API and is billed; it uses `claude-opus-5-6`,
which requires 30-day data retention. Each question is answered again blind and dropped on disagreement. That lowers
the error rate but does not replace human review.

To add your own material, put it under `data/sources/` and add an entry with its licence to `rag/sources.json`
(`.txt`, `.md`, `.cnxml`, `.pdf`).

## Content rules

- **No past papers.** CFA Institute does not release exam questions; copies circulating online are unauthorised.
- **Publicly readable is not the same as reusable.** The CFA curriculum, mock exams and most prep-provider material
  are copyrighted. Add them only with written permission.
- **The OpenStax textbook is CC BY-NC-SA 4.0.** Questions generated from it are for non-commercial use. Before charging
  for the app, remove that source and its generated questions, or get permission.
- It is a finance textbook: coverage of ethics, alternatives and derivatives is thin, so add licensed sources for those.
- Before publishing the app, pick a name that does not use "CFA" as part of the product name, and read CFA Institute's
  trademark guidelines.

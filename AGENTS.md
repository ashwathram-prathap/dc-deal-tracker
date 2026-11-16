# AGENTS.md: Canada Data Centre Deal Tracker

Codex reads this file automatically. The full spec is in HANDOFF.md. Read PROGRESS.md first in every session (create it in M0 if it doesn't exist).

## Who I am
Ashwathram Prathap, Waterloo CS + Laurier BBA. I'm still learning to code. I'll demo this to a senior Deals professional in about 2 minutes, and I have to be able to explain every line of code and every number myself. So:
- Plain Python 3 and vanilla HTML/CSS/JS. No frameworks, no build tools, no clever one-liners.
- Small functions with docstrings. Comments explain *why*, not *what*.
- When there are two ways to do something, pick the one that's easier to explain and note the alternative in DESIGN.md.

## What this is
A sourced dataset of Canadian data centre projects and transactions, viewed through a deals lens (diligence, M&A, integration and separation, financing). Outputs: a local one-file web page (map + filterable table), an Excel workbook and a one-page brief. Everything is built from CSV files by scripts.

## Honesty rules (non-negotiable)
1. **Never invent a fact.** Every non-empty factual field in `data/projects.csv` and `data/deals.csv` must have a row in `data/evidence.csv` with the source URL, a verbatim quote of 40 words or fewer that supports the value, and the date accessed. `scripts/validate.py` enforces this.
2. **Unknown means blank.** Don't estimate, round, infer or "fill in typical values". A blank cell is a correct answer.
3. **Record numbers exactly as reported**, with unit and currency. Never convert IT load MW to grid/utility MW or the reverse. Never convert currencies. If the source doesn't say which kind of MW, the type is `unspecified`.
4. **Source quality, in order:** company or government press releases; utility, grid-operator and regulator documents (AESO, IESO, Hydro-Québec, BC Hydro, AUC, municipal council minutes); securities filings (SEDAR+, SEC EDGAR); reputable news (Reuters, The Globe and Mail, BNN Bloomberg, CBC, Financial Post, Data Center Dynamics, Bloomberg). Never use blogs, SEO aggregator or listicle sites, AI-generated pages, forums, or Wikipedia as the only source.
5. **If sources conflict**, record both in evidence, use the most recent primary source for the value and explain it in that row's `notes`.
6. **Polite access only:** nothing paywalled, nothing behind a login, no LinkedIn. Respect robots.txt. Wait at least 2 seconds between requests to the same domain. Send a User-Agent naming the project. Cache fetched pages in `cache/` so nothing is fetched twice.
7. **No confidential or personal information.** Use only public sources. Name people only when they're public executives named in a press release, and only if it matters. Don't name or describe anywhere in this repo the person this is being built for.
8. **Opinions are labelled.** `analyst_note` is opinion. Leave it empty, or draft it starting with `DRAFT:` for me to rewrite. Automatic tags must come from written rules (HANDOFF.md section 6), never from judgment calls.
9. **Report honestly.** If something isn't done or doesn't work, say so in PROGRESS.md. Never mark a milestone done unless `make check` passes.

## How we work
- One milestone at a time (HANDOFF.md section 10). Stop when it's done.
- At the end of each session, update PROGRESS.md with: done, not done, blockers, numbers (row counts, % of quotes verified), next step.
- At the **top** of PROGRESS.md after each milestone, add for me: (a) a review checklist of the files to read, in order; (b) 3 quiz questions on this milestone (answers in LEARNING.md, not in PROGRESS.md); (c) one hands-on task that takes me 20 minutes or less.
- LEARNING.md: for each milestone, explain the concepts I need (why, not just what), then give the quiz answers.
- DESIGN.md: decisions and the alternatives you rejected.
- You can't write to `.git`, so don't try. I commit. Never push, publish, deploy, email or post anything.
- Only use the dependencies in `requirements.txt`. If you truly need another one, add it and explain why in DESIGN.md.

## Commands
- Setup: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- `make check`: validate + tests (must pass before you say done)
- `make sources`: re-check evidence quotes against the live pages
- `make build`: site + Excel + summary + brief
- `make audit`: print 10 random rows with their evidence for me to check by hand

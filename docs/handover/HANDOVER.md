# Handover: read this first

Prepared 2026-12-20 by Claude Code for whichever agent continues the project (e.g.
OpenAI Codex). The owner should not have to explain the project again: everything known
is in this folder.

## 1. Reading order

1. `AGENTS.md` (repository root): rules you must follow.
2. This file.
3. `PROJECT_MASTER_CONTEXT.md`: what the project is, constraints, decisions.
4. `CURRENT_STATUS.md`: what works, what doesn't, where work stopped.
5. `ARCHITECTURE.md`: code map, API, database, data flow.
6. `ENVIRONMENT_SETUP.md`: install, run, test.
7. `ROADMAP.md`: what to do next.
8. `DEVELOPMENT_HISTORY.md`: how we got here, bugs and lessons.
9. `CONNECTIONS.md`: hosting and external services.
10. For research questions: `docs/KNOWN_LIMITATIONS.md`, `docs/FINAL_RELEASE_AUDIT.md`,
    `docs/research_v2_findings.md`, `paper/`.

## 2. The ten things most likely to be lost or misunderstood

1. **Audited research files are frozen.** `results/`, `data/`, `models/`, `paper/`,
   `notebooks/`, `experiments/`, `archive/` must not change. New results only in new
   `results/v2/<name>/` folders. CI fails if `results/ data/ models/ paper/` differ from
   the commit.
2. **`scripts/final_numerical_consistency_audit.py` overwrites audited CSVs.** Use
   `scripts/verify_audit_reproduces.py` (redirects writes to a temp dir). Training scripts
   in `src/models/` also overwrite files: run them in a throwaway clone.
3. **scikit-learn must stay at 1.9.1** or `models/*.joblib` will not load and 38 tests
   fail.
4. **The headline numbers are fixed facts**: 1,867.94 kg shipment-safe, 0 kg past the
   60-minute margin, 472.08 kg held back, mean Jain 0.9738 over S1-S9; S1 alone 291.09 kg,
   J 0.9974. A live run of scenario 1 must reproduce S1 exactly (there is a test).
5. **Two kinds of "safe kg"**: shipment-level (sum of shipments that arrived with ≥60 min
   left) vs plan-level (a scenario counts only if its whole plan has zero violations).
   Explained in `docs/KNOWN_LIMITATIONS.md` section 1. Against HPF + Clarke-Wright the
   shipment-level difference is **not** significant (p = 0.195).
6. **Safety comes from PA-VRP, fairness from PAPS 2.0.** With PA-VRP, every allocator gets
   0 kg past margin (`results/v2/allocator_router/`). Do not claim PAPS makes food safe.
7. **Generic names only in the UI/API/browser bundle.** The research site table contains
   real organisation names; `src/pipeline/display.py` maps them to generic labels, and
   the export replaces them in free text. A leak of this kind was found and fixed on
   2026-12-17.
8. **Render does not auto-deploy on push** (Vercel does). After changing `api/` or `src/`,
   the owner must press Manual Deploy in Render (or fix the integration).
9. **The free API sleeps**; the first request can take up to about a minute. The GitHub
   keep-awake job does not prevent it (it is throttled and often fails with 502 while
   Render wakes). The website shows a "starting the server" message meanwhile.
10. **Baselines were made deterministic on 2026-12-17.** FCFS+NN and HPF+CW still equal
    the committed audit; Prop+NN now gives 1,110.88 kg safe vs the committed 1,058.88 kg.
    The committed CSVs, the website and the paper keep the committed values; the new
    values are in `results/v2/deterministic_baselines/`. Do not "fix" the committed CSVs.

## 3. Who is who

* **Owner:** S Rajat Pandey. The repository belongs to GitHub owner `Eclipse27`; the
  pull requests were merged under the name "Rajat Pandey". Co-author Achintya
  Dwivedi; guide Dr. P. Balaji Srikaanth, SRM Institute of Science and Technology.
  The owner's personal contact details are private and must not be put into files or
  sent to external services.
* **Production accounts** (passwords held privately by the owner, not in Git):
  `admin@nourishnet.example`, `dispatcher@nourishnet.example`,
  `kitchen.d03@nourishnet.example` (donor D03), `ngo.n03@nourishnet.example` (NGO N03),
  `driver.v04@nourishnet.example` (van V04). The owner was advised to change these
  passwords because they appeared in a chat.

## 4. Exact steps to resume development

```bash
git clone https://github.com/Eclipse27/NourishNet.git && cd NourishNet
git log --oneline -3              # expect the migration-package commit on top of 88b56bc
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r api/requirements.txt pytest
npm ci && npx playwright install chromium
pytest -q                                          # expect: 71 passed
python scripts/verify_audit_reproduces.py          # expect: RESULT: PASS
python scripts/export_frontend_data.py --check     # expect: 8 x OK
npm run lint && npx tsc --noEmit && npm run build  # expect: clean
npx playwright test --trace off                    # expect: 6 passed
git status                                         # expect: clean
```

If any of these fail before you have changed anything, stop and fix the environment
first (most likely cause: a different scikit-learn version, or Playwright browsers not
installed).

Then:
1. Ask the owner which owner actions in `ROADMAP.md` (items 1-4) are done.
2. Pick the next roadmap item, create a branch, make small commits with tests, open a
   PR, wait for CI, let the owner merge.
3. If the change touches the API, remind the owner to deploy Render manually after merge.
4. Re-run the production smoke check after deploys: open the site, sign in as
   dispatcher, run Scenario 1 on `/app` (expect 291.09 kg, J 0.9974), check
   `https://nourishnet-api-ahsj.onrender.com/health` reports `postgresql`.

## 5. Things the previous agent could not access or verify

* The conversation of the other Claude session that made commits `9d1a9af`, `66b8ab1`,
  `88b56bc` (only the diffs were seen).
* Whether Render's missing auto-deploy is caused by the GitHub link (likely, not
  confirmed).
* Camera QR scanning on a real phone; map tiles inside the agent sandbox (blocked).
* The Neon database contents beyond what the API returns (no direct SQL session was
  opened on production); schema head is assumed from the API's start-up migration.
* Load/concurrency behaviour; no penetration test was performed.
* Anything in the owner's Google Drive, Gmail or other accounts (never used).

## 6. Files outside the repository

* A plain-English Word guide (`NourishNet_Project_Guide.docx`, 34 pages) was sent to
  the owner on 2026-12-16. It is **not** in the repository and contains two statements
  later found to be wrong: that a GitHub job keeps the API awake, and that every push
  redeploys the API. The repository docs are correct.
* The previous agent's temporary session folder (secret copies, test scripts) will be
  deleted; nothing in it is required.

## 7. Migration package contents

`AGENTS.md`, `docs/handover/{HANDOVER, PROJECT_MASTER_CONTEXT, ARCHITECTURE,
DEVELOPMENT_HISTORY, ENVIRONMENT_SETUP, CURRENT_STATUS, ROADMAP, CONNECTIONS}.md`,
`docs/handover/pip-freeze-verified.txt`, `docs/handover/MIGRATION_CHECKLIST.md`.

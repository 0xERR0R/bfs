# Swiss Municipality Search Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Look up a Swiss municipality by BFS number or approximate name as soon as the user types.

**Architecture:** Manually import an official dated snapshot into versioned CSV and metadata. Build a single self-contained HTML page from those files; only the importer contacts the register.

**Tech Stack:** Make, Python 3 standard library, HTML, CSS, vanilla JavaScript, Node's built-in test runner for development, GitHub Pages Actions.

**Spec:** [Approved search design](../specs/2026-12-11-municipality-search-design.md)

## Global Constraints

- Use English for project-authored content; preserve official municipality names and canton codes.
- Embed CSS, JavaScript and data; no frameworks, fonts served externally, or package installation.
- Always use a dark theme, including under light system preferences. Normal text contrast must be at least 4.5:1.
- Show at most five results. Run the search entirely in memory.
- Update data manually; publish on every push to `main` from the checked-in snapshot.

## Review Focus

- An invalid download must leave both data files intact.
- Parent rows may appear after their children; district and municipality BFS numbers are not globally unique across levels.
- Accented and bilingual names must match without changing their displayed spelling.
- Canton suffixes should appear once; other parenthetical qualifiers must survive.
- Opening the built file locally must work without requests or a web server.

## Files and tasks

### 1. Import the official register

**Files:** `scripts/update_data.py` (download and convert), `scripts/dataset.py` (shared validation), `tests/test_data.py`, `Makefile`, `data/municipalities.csv`, `data/snapshot.json`, `README.md`.

**Interface:** `make update-data [DATE=YYYY-MM-DD]` writes `bfs,municipality,canton` in ascending numeric order and JSON keys `date` (ISO) and `source` (download URL). `validate(rows: list[dict[str, str]]) -> None` raises `ValueError` for invalid output.

- [ ] Fetch the snapshot for today's date in Europe/Zurich from `https://www.agvchapp.bfs.admin.ch/api/communes/snapshot?date=DD-MM-YYYY`. Inspect the actual hierarchy and special-area records before selecting rows.
- [ ] Add failing conversion tests with shuffled parents, repeated codes across levels, a lake entry, and `2534,Zuchwil,SO`. Add failure tests with duplicate municipality numbers, missing cantons and a malformed download; assert that existing CSV and metadata bytes stay unchanged. Run `python3 -m unittest discover -s tests -p test_data.py` and confirm failure before implementing.
- [ ] Index parents by historical ID, resolve each political municipality to its canton, validate required fields and all 26 canton codes, then replace the outputs only after both are prepared. Add the Make target and document prerequisites, source URL, date syntax, CSV format, diff review and versioning.
- [ ] Run the data tests, then `make update-data`. Inspect the source date, 26-canton coverage and Zuchwil row. Repeat for the same date and confirm byte-identical output.

### 2. Rank search results

**Files:** `web/search.js`, `tests/search.test.cjs`. **Interface:** `search(rows, query)` returns up to five original `{bfs, municipality, canton}` records with string values; `displayName(row)` returns the name with canton exactly once. Make the same functions available to the inline browser script and Node tests.

- [ ] Write failing tests: `2534` and `Zucw` rank Zuchwil first; exact numbers outrank longer prefix matches; blank or unrelated input yields `[]`; common prefixes return at most five. Check `Zurich` against `Zürich`, `Bienne` against `Biel/Bienne`, and `Zell (ZH)` versus `Granges (Veveyse) (FR)` for suffix handling. Run `node --test tests/search.test.cjs` and confirm failure.
- [ ] Trim input. For digits, compare only full numbers and prefixes. For names, fold case and accents and rank exact names, word prefixes and then approximate prefixes allowing one edit for queries of at least three letters. Resolve ties deterministically by name and BFS number. Keep original strings for display.
- [ ] Run `node --test tests/search.test.cjs`; expect all search cases to pass.

### 3. Build the offline page

**Files:** `scripts/build.py`, `web/page.html`, `web/style.css`, `web/interface.js`, `tests/test_build.py`, `.gitignore`; extend `Makefile` and `README.md`. **Interface:** `make build` validates Task 1 outputs, then generates `dist/index.html` using Task 2 functions.

- [ ] Write failing build checks: parse the HTML for the English input label, snapshot date, embedded Zuchwil row and absence of external scripts or styles; reject a duplicate BFS row. Run `python3 -m unittest discover -s tests -p test_build.py` to see failure.
- [ ] Inline the scripts, stylesheet and safely escaped JSON. Render live results as text, using a labelled search input, a results list, tabular right-aligned numbers and a status region. Apply charcoal surfaces, off-white text, restrained red accents and visible keyboard focus. Add build and local preview instructions; ignore generated output.
- [ ] Run the build tests and `make build`. Open `dist/index.html` locally with network disabled; verify both Zuchwil queries, clearing, and “No municipalities found.” Check mobile width, keyboard focus, light system preference, text contrast and zero network requests while typing.

### 4. Publish the checked-in snapshot

**Files:** `.github/workflows/pages.yml`; extend `README.md`. **Interface:** push to `main` → test → build → upload `dist` → deploy to the `github-pages` environment.

- [ ] Configure the workflow to run the Python and Node tests above and `make build` before uploading the Pages artifact. Grant Pages write and OIDC permissions to the deploy job. Never invoke `update-data` in deployment.
- [ ] Document selecting **Settings → Pages → Source → GitHub Actions**. Verify the local test and build commands from the workflow. On the first authorized push, check the deployed page and compare its displayed date with `data/snapshot.json`.

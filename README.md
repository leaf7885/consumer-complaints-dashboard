# SIGNAL — Consumer Complaint Intelligence

An interactive portfolio project by Léa Fanon, using **42,096 real CFPB complaint records** received in Washington State in 2025. It explores reported financial-services concerns through descriptive analytics, transparent review rules and source-record inspection.

**No simulated records. No machine-learning fraud claims. No backend or Python needed to view or deploy.**

## Open it tonight

Extract the complete ZIP, then double-click `index.html`. The `data/complaints.js` snapshot loads as a regular script, so this version works locally without starting a server. Keep the complete folder structure intact. Initial data loading can take a moment because the snapshot contains over 42,000 records.

## Publish using GitHub Desktop and GitHub Pages

1. In GitHub Desktop, create a new repository named `complaint-intelligence`.
2. Copy this folder’s contents into that repository folder. `index.html`, `style.css`, `app.js`, `analytics.js` and `data/` must be directly at the repository root, not inside another nested folder.
3. Commit the files, then Publish repository. Uncheck “Keep this code private” to use GitHub Pages with a free account.
4. On GitHub’s website, open the repository’s Settings > Pages.
5. Select Deploy from a branch > main > /(root), then Save.
6. When the Pages deployment succeeds, visit the URL GitHub displays. For your account and the suggested repository name, this is expected to be https://leaf7885.github.io/complaint-intelligence/ (not live until you publish).

No credentials or API keys belong in this repository. No build step is needed. The included `.nojekyll` file disables unnecessary Jekyll processing.

Official GitHub guide: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## Analytical questions

- Which consumer issues are most frequently reported in this published dataset?
- Which issues show a large descriptive increase relative to a recent baseline?
- What source records support those changes?
- How do reported responses vary across selected products and companies?

## Features

- Date, product, company and issue filters; case-insensitive record search.
- Counts, review-term matches and a correctly specified timely-response denominator.
- Monthly volume chart, issue distribution and response breakdown.
- Emerging-issue screens with explicit target/baseline windows and calendar-day adjustment.
- Paginated record explorer and a source-field detail dialog.
- Filtered CSV export with spreadsheet formula-injection mitigation.
- Responsive layout, keyboard focus styles and SVG chart text alternatives.

## Real dataset and reproducibility

Source: CFPB Consumer Complaint Database, https://www.consumerfinance.gov/data-research/consumer-complaints/
API: https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/

Scope: Washington State (`state=WA`), received dates 2025-01-01 through 2025-12-31. The snapshot is fixed and historical; it is not a live feed. Retrieval time and exact request URLs appear in `data/provenance.json`.

The ingestion script requests twelve monthly partitions and checks that every returned row matches the requested state/date range. It requires each partition’s retrieved count to equal the API-reported total, rejects timed-out API responses, checks unique complaint IDs, and writes data atomically. If a future partition exceeds the API’s 10,000-record request size, the script stops; it must be split into smaller date windows rather than silently sampled. Historical source records can change, so subsequent refreshes may differ.

To refresh with Python 3 (standard library only):

```sh
python scripts/refresh_data.py
```

The script updates `complaints.json`, `complaints.js` and `provenance.json`. No Python is required for normal website use. The JSON snapshot is retained for analysis; the website uses the JS copy for direct local-file compatibility.

## Methods

### Unit
One row is one published complaint, not one unique consumer, incident or verified crime.

### Review-term matches
A deterministic case-insensitive substring rule screens the `issue` and `sub_issue` fields. The exact terms are in `analytics.js` and the app’s Data & methods tab. They cover fraud, scams, identity theft, unauthorized activity and selected ownership/permission phrases. Matches may be disputed or unrelated to actual fraud; concerns expressed differently will be missed. Neither companies nor individuals receive a fraud probability score.

### Emerging issues
The target is the latest complete calendar month inside the selected date range. Its baseline is the immediately preceding three full months, including months with zero complaints for an issue. All four months must lie fully within the selected range and the 2025 snapshot. Current filters also apply to the comparison.

For each issue:

- target rate = target count / calendar days in target month;
- baseline rate = baseline count / combined calendar days in baseline;
- descriptive rate ratio = target rate / baseline rate;
- expected target count = baseline rate × target-month days.

A review prompt requires target count >= 10, baseline count >= 20 and daily-rate ratio >= 2. These are transparent screening thresholds, **not confidence intervals, statistical significance tests, causal claims or validated fraud detection**. They do not correct for seasonality or multiple comparisons.

### Timely response
`Yes / (Yes + No)`. Missing/other responses are excluded and their count is shown. Timeliness is not satisfaction, truth or successful resolution.

### Example observed in this snapshot
With default filters, “Written notification about debt” has 249 December complaints versus 290 across September–November, giving a calendar-adjusted daily-rate ratio of about 2.52. This is a descriptive lead for further investigation, not evidence of fraud or a specific cause.

## Important limitations

CFPB complaints are not a representative statistical sample. Publication criteria, consumer awareness, company size, publicity, duplicate/repeated experiences and issue-taxonomy changes affect counts. No transaction or customer denominator is provided. Do not rank companies as “most fraudulent” from complaint totals. Missing/other company responses remain visible as a separate category. ZIP codes and full consumer narratives are not redistributed here; the record explorer displays structured public fields only. This project supports portfolio analysis, not real-world investigative or regulatory decisions.

## Project structure

- `index.html`, `style.css`: interface and design.
- `app.js`: filter state, charts, explorer and CSV export. All external record strings are rendered via textContent.
- `analytics.js`: reusable, dependency-free analytical functions.
- `data/`: real snapshot, browser-compatible copy and source manifest.
- `scripts/refresh_data.py`: reproducible API ingestion.
- `scripts/analysis.sql`: SQLite-compatible monthly product summary query.
- `tests/analytics.test.cjs`: meaningful analytical edge cases and source-coverage checks.

## Validation

```sh
node tests/analytics.test.cjs
```

Tests cover inclusive date boundaries, intersecting filters, keyword matches, missing-response denominators, zero baseline months, day normalization, partial-month exclusion, safe CSV values and all twelve source partitions. JavaScript syntax and Python compilation were checked. Visual browser QA has not been completed in the authoring environment; review desktop and phone layout after deployment. The SQL file is included as an analytical companion, not a claimed deployed database backend.

## Portfolio positioning

Suggested repository description: “Real CFPB complaint intelligence: reproducible ingestion, transparent anomaly screens, interactive record exploration and responsible interpretation.”

This is a complementary project to a healthcare operations dashboard: it emphasizes data provenance, investigative questions and evidence inspection. A future extension could add manually reviewed narrative themes or a versioned SQL warehouse, with separate validation before making stronger claims.

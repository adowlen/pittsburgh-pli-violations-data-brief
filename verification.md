# Verification - Pittsburgh PLI/DOMI/ES Violations

## Independent recount (the decisive check)
Script: code/audit.py, a separate stdlib-only (csv/json/re) implementation written independently of the pandas build in code/pull_and_build.py. Full output: data/audit_output.txt in the companion meta-analysis repository (https://github.com/adowlen/pittsburgh-blight-stack-data-brief). Checks covering this brief PASS:
- PLI rows 653,152; cases 190,645; unresolved cases (any row in a live status) 12,051; unresolved-case parcels 9,138.

## Definitions audited
- "Unresolved" PLI case is this brief's construction (any row in In Court / In Violation / Clean & Lien / Ready to Close / Under Investigation / Appealed). It is defined in the brief text and never attributed to the source. The source publishes no "open" status; using one would have been an error.
- Case outcome shares (58.8% Violation Found, 34.5% No Violation Found, 41.6% Violation Resolved) are "cases with at least one row carrying that outcome" and overlap by design; the brief says so. Row-level outcome shares on dated rows are different numbers (Violation Found 42.4%, No Violation Found 15.0% of 440,028 dated rows) and are not used in the brief, to avoid mixing bases.
- Cases by first year use each case's earliest dated investigation row; 213,124 rows carry no investigation date or outcome (violation-line rows) and are excluded from outcome shares.

## Known weaknesses (printed in the brief or held here)
- PLI case-type labels are inconsistent across feed eras (three weeds/debris variants); the brief reports the combined row count with the variants named.
- PLI dated rows run to 2026-10-18; the file is a snapshot as pulled 2026-12-21, and case statuses move as cases are worked.

## Sync gate
Every number in brief-draft.md was cross-checked against stats.json after the final build: row, case, and parcel counts (653,152; 190,645; 57,671), outcome counts and shares (112,126 / 58.8%; 65,812 / 34.5%; 79,318 / 41.6%), row status counts, unresolved counts by first year (including 2,022 pre-2023 and 6,138 from 2026), case-type counts (weeds/debris variants 133,103 + 25,680 + 18,054 = 176,837 combined), cases by first-investigation year, and the neighborhood case counts.

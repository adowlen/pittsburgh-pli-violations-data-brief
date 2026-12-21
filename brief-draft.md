# Pittsburgh PLI violations: 190,645 enforcement cases in six years, and 12,051 are still unresolved

**One-line summary:** The Pittsburgh PLI/DOMI/ES Violations Report holds 653,152 rows covering 190,645 cases on 57,671 parcels, with dated investigations from June 1, 2020 to October 18, 2026; 58.8% of cases have at least one recorded "Violation Found" outcome, and 12,051 cases (6.3%) are unresolved under this brief's definition, 2,022 of them first investigated before 2023.

## The shape of the file

The report is the City of Pittsburgh's published record of code enforcement by the Department of Permits, Licenses and Inspections (PLI) and the departments whose cases it carries (DOMI and Environmental Services). Each case is a series of rows: violation lines and investigation lines. Of the 653,152 rows, 213,124 carry no investigation date or outcome; those are violation-line rows, and they are excluded from every outcome figure in this brief. Outcome figures are computed at case level: a case counts once, under each outcome any of its dated investigation rows carries.

The caseload has grown every year of the file. Cases by the year of their first dated investigation:

- 2020: 11,292 (the file begins June 1, 2020)
- 2021: 20,822
- 2022: 24,162
- 2023: 29,126
- 2024: 31,837
- 2025: 36,883
- 2026: 36,499 (through October 18, 2026)

The cases touch 57,671 parcels. Repeat contact is normal: 19,266 parcels carry 10 or more rows, and the most-touched parcel carries 382 rows.

## Outcomes

At case level, of 190,645 cases:

- 112,126 cases (58.8%) have at least one "Violation Found" outcome
- 65,812 cases (34.5%) have at least one "No Violation Found" outcome
- 79,318 cases (41.6%) have at least one "Violation Resolved" outcome

A case can carry more than one of these across successive investigations, so the shares overlap by design and do not sum to 100%. Row-level status tells the same story in bulk: 598,559 rows are Closed and 144 Cancelled, against 40,711 rows In Court, 7,683 In Violation, 5,330 Clean & Lien, 541 Ready to Close, 158 Under Investigation, and 26 Appealed.

## The unresolved tail

This brief calls a case unresolved when at least one of its rows sits in a live status (In Court, In Violation, Clean & Lien, Ready to Close, Under Investigation, or Appealed) rather than Closed or Cancelled. That is this brief's construction, defined here from the file's own status values; the source publishes no "open" status of its own.

On that definition, 12,051 cases (6.3%) are unresolved, on 9,138 parcels. Most of the tail is recent, which is expected: 6,138 unresolved cases were first investigated in 2026. The tail's old end is the finding: 2,022 unresolved cases were first investigated before 2023 (352 from 2020, 638 from 2021, 1,032 from 2022), and a further 972 date from 2023. A case first investigated in 2021 that still carries a live status in late 2026 has been open, on the public record, for five years.

## What the cases are

By case type as recorded, the file is mostly exterior upkeep: weeds and debris under three label variants across feed eras (Weeds/Debris 133,103 rows, Weeds and Debris 25,680, Weeds or Debris 18,054; 176,837 combined), vacant building (74,259 rows), refuse violations (66,997), building maintenance (52,603), fire safety system issue (43,999), refuse or recycling violations (42,963), and building without a permit (37,744). The three weeds and debris labels are one kind of case recorded three ways; this brief reports them as recorded and combined, not silently merged.

By neighborhood, case counts concentrate in the South Side: South Side Flats (13,366 cases), South Side Slopes (12,076), then Carrick (6,874), Brookline (6,288), Mount Washington (6,079), and Hazelwood (5,635). These are counts of enforcement contact, which follow complaint volume and inspection practice as well as conditions; this brief does not read them as a ranking of neighborhood conditions.

## What this might mean

One reading is that the system's open end is small but old: 93.7% of cases reach a closed or cancelled status, yet the 6.3% that do not include cases old enough that the delay, not the violation, is now the story. The strongest alternative explanation is that the unresolved share is what a live enforcement system looks like from outside: court cases legitimately run long, liens are a collection tool rather than a failure, and a status snapshot cannot distinguish a case being worked from a case forgotten. That alternative is partly testable from this same file (a worked case accumulates new rows; a forgotten one does not), but the test is not run here, and this brief does not claim it. A second limit is definitional: "unresolved" is this brief's construction, and a reader who excludes Clean & Lien or Ready to Close from "live" gets a smaller tail.

## Who can act

- **City of Pittsburgh, Department of Permits, Licenses and Inspections (PLI):** owns the violations report. Concrete action: publish an explicit case-open status in the file (one field), so residents and researchers do not have to construct one from row statuses. Cost class: low-cost operational change. Outcome measure: the field appearing in the WPRDC dataset; dataset that would show it: this one.
- **City of Pittsburgh, Department of Permits, Licenses and Inspections (PLI):** owns the caseload. Concrete action: publish a quarterly count of cases unresolved for more than two years, so the old tail is a number the city itself reports. Cost class: low-cost operational change. Outcome measure: the count appearing in PLI reporting; dataset that would show it: this file, re-pulled.

## Methods and limits

- Source: Pittsburgh PLI/DOMI/ES Violations Report, City of Pittsburgh, via WPRDC (data.wprdc.org/dataset/pittsburgh-pli-violations-report), datastore dump pulled December 21, 2026. Dated investigation rows run June 1, 2020 to October 18, 2026. License: Creative Commons CCZero.
- "Unresolved" is this brief's construction, defined above from the file's own status values, not a status the source publishes. Using a source "open" status would have been an error; there is none.
- Case outcome shares are "cases with at least one row carrying that outcome" and overlap by design. Row-level outcome shares on dated rows are different numbers (Violation Found 42.4%, No Violation Found 15.0% of 440,028 dated investigation rows) and are not used in this brief, to avoid mixing bases.
- Case-type labels are inconsistent across feed eras (three weeds/debris variants; the dataset page records a March 2026 feed upgrade). The brief reports labels as recorded.
- Every figure in this brief was verified by an independent stdlib recount (code/audit.py): 653,152 rows, 190,645 cases, 12,051 unresolved cases, 9,138 unresolved-case parcels (verification.md).
- This brief reads the enforcement file on its own. The same parcels read together with the city's tax delinquency and condemned lists are the subject of the companion meta-analysis, The Blight Stack: https://github.com/adowlen/pittsburgh-blight-stack-data-brief

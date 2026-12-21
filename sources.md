# Sources

Dataset from the Western Pennsylvania Regional Data Center (WPRDC), data.wprdc.org, pulled December 21, 2026.

1. **Pittsburgh PLI/DOMI/ES Violations Report** - City of Pittsburgh. URL: https://data.wprdc.org/dataset/pittsburgh-pli-violations-report ; datastore dump used: https://data.wprdc.org/datastore/dump/70c06278-92c5-4040-ab28-17671866f81c . 653,152 rows (violation and investigation lines), 190,645 cases, dated investigations 2020-06-01 to 2026-10-18; 213,124 rows carry no investigation date/outcome. Fields used: casefile_number, parcel_id, status, case_file_type, investigation_date, investigation_outcome, violation_code_section_title, neighborhood, ward. License: Creative Commons CCZero. Note: the dataset page records a March 2026 feed upgrade; case-type labels include near-duplicate variants across eras (Weeds/Debris, Weeds and Debris, Weeds or Debris), reported as recorded.

The enforcement file read together with the city's tax delinquency and condemned lists, on the county parcel ID, is the companion meta-analysis: The Blight Stack, https://github.com/adowlen/pittsburgh-blight-stack-data-brief (full source list, including scouted-and-not-joined datasets, is in that repository's sources.md).

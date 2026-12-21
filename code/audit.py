#!/usr/bin/env python3
"""Independent recount of headline figures, stdlib csv only (no pandas),
written separately from pull_and_build.py so the two implementations
cross-check each other. Output: ../data/audit_output.txt"""
import csv, json, re, sys
from pathlib import Path
from collections import Counter

csv.field_size_limit(sys.maxsize)
D = Path(__file__).resolve().parent.parent / "data"
out = []
def norm(x):
    s = re.sub(r"[^0-9A-Za-z]", "", (x or "")).upper()
    return s or None

# Delinquency totals via csv
tot = 0.0; pins = set(); rows = 0
with open(D/"tax_delinquency.csv") as f:
    for r in csv.DictReader(f):
        rows += 1
        pins.add(norm(r["pin"]))
        for c in ["current_delq_tax","current_delq_pi","prior_delq_tax","prior_delq_pi"]:
            try: tot += float(r[c] or 0)
            except ValueError: pass
out.append(f"delinquency rows={rows} pins={len(pins)} total_owed={tot:.2f}")

# Condemned pins
con_pins = set(); con_rows = 0
with open(D/"condemned.csv") as f:
    for r in csv.DictReader(f):
        con_rows += 1
        p = norm(r["parcel_id"])
        if p: con_pins.add(p)
out.append(f"condemned rows={con_rows} pins={len(con_pins)}")
both = pins & con_pins
out.append(f"delinquent_and_condemned={len(both)} share_of_condemned={len(both)/len(con_pins):.4f}")

# owed by the overlap, second pass
tot_both = 0.0
with open(D/"tax_delinquency.csv") as f:
    for r in csv.DictReader(f):
        if norm(r["pin"]) in both:
            for c in ["current_delq_tax","current_delq_pi","prior_delq_tax","prior_delq_pi"]:
                try: tot_both += float(r[c] or 0)
                except ValueError: pass
out.append(f"total_owed_by_overlap={tot_both:.2f}")

# PLI: case count + unresolved parcels (streaming, status set per case)
UNRES = {"In Court","In Violation","Clean & Lien","Ready to Close","Under Investigation","Appealed"}
case_unres = {}
case_parcel = {}
pli_rows = 0
with open(D/"pli_violations.csv") as f:
    for r in csv.DictReader(f):
        pli_rows += 1
        cf = r["casefile_number"]
        if cf not in case_unres:
            case_unres[cf] = False; case_parcel[cf] = norm(r["parcel_id"])
        if r["status"] in UNRES: case_unres[cf] = True
unres_parcels = {case_parcel[c] for c,u in case_unres.items() if u and case_parcel[c]}
out.append(f"pli rows={pli_rows} cases={len(case_unres)} unresolved_cases={sum(case_unres.values())} unresolved_parcels={len(unres_parcels)}")
triple = both & unres_parcels
out.append(f"triple_stack={len(triple)} condemned_and_unresolved={len(con_pins & unres_parcels)}")

# Assessments city parcels
n = 0
with open(D/"assessments_pittsburgh.csv") as f:
    for r in csv.DictReader(f): n += 1
out.append(f"assessments_pittsburgh_rows={n}")

# Compare against stats.json
S = json.load(open(D.parent/"stats.json"))
checks = [
    ("delinquency rows", S["delinquency"]["rows"], rows),
    ("delinquency total owed", S["delinquency"]["total_owed_all"], round(tot,2)),
    ("condemned rows", S["condemned"]["rows"], con_rows),
    ("condemned parcels", S["condemned"]["unique_parcels"], len(con_pins)),
    ("overlap parcels", S["joined"]["delinquent_and_condemned"]["parcels"], len(both)),
    ("overlap owed", S["joined"]["delinquent_and_condemned"]["total_owed_by_these"], round(tot_both,2)),
    ("pli rows", S["pli"]["rows"], pli_rows),
    ("pli cases", S["pli"]["case_level_rows"], len(case_unres)),
    ("pli unresolved cases", S["pli"]["cases_unresolved_any_row"], sum(case_unres.values())),
    ("triple stack", S["joined"]["triple_stack"]["delinquent_condemned_unresolved_pli_parcels"], len(triple)),
    ("assessments rows", S["assessments"]["rows"], n),
]
allpass = True
for label, a, b in checks:
    ok = (a == b)
    allpass &= ok
    out.append(f"CHECK {label}: stats.json={a} recount={b} {'PASS' if ok else 'FAIL'}")
out.append("ALL PASS" if allpass else "FAILURES PRESENT")
txt = "\n".join(out)
print(txt)
(D/"audit_output.txt").write_text(txt + "\n")

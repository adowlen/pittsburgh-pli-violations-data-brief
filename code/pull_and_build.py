#!/usr/bin/env python3
"""Machine Readable - Pittsburgh first brief package build.
Pulls (already downloaded to ../data, URLs in sources.md) and analyzes:
  A. City of Pittsburgh Property Tax Delinquency (WPRDC datastore dump)
  B. Pittsburgh PLI/DOMI/ES Violations Report (WPRDC datastore dump)
  C. Condemned and Dead-End Properties (WPRDC datastore dump)
  D. Allegheny County Property Assessments, City of Pittsburgh subset
     (WPRDC datastore API resource 65855e14, MUNIDESC LIKE %PITTSBURGH)
Outputs ../stats.json and ../data/*.csv extracts. Every figure in the brief
comes from stats.json. Run: python3 pull_and_build.py
"""
import json, re
import pandas as pd
import numpy as np
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data"
S = {}

def norm_pin(x):
    if pd.isna(x): return None
    s = re.sub(r"[^0-9A-Za-z]", "", str(x)).upper()
    return s or None

# ---------- A. Tax delinquency ----------
dlq = pd.read_csv(D / "tax_delinquency.csv", dtype=str)
dlq["pin_n"] = dlq["pin"].map(norm_pin)
for c in ["current_delq_tax","current_delq_pi","prior_delq_tax","prior_delq_pi","prior_years"]:
    dlq[c] = pd.to_numeric(dlq[c], errors="coerce").fillna(0)
dlq["total_owed"] = dlq["current_delq_tax"]+dlq["current_delq_pi"]+dlq["prior_delq_tax"]+dlq["prior_delq_pi"]
S["delinquency"] = {
    "rows": int(len(dlq)),
    "unique_parcels": int(dlq["pin_n"].nunique()),
    "total_owed_all": round(float(dlq["total_owed"].sum()), 2),
    "total_current_tax": round(float(dlq["current_delq_tax"].sum()), 2),
    "total_prior_tax": round(float(dlq["prior_delq_tax"].sum()), 2),
    "median_owed_parcels_owing": round(float(dlq.loc[dlq.total_owed>0,"total_owed"].median()), 2),
    "mean_owed": round(float(dlq["total_owed"].mean()), 2),
    "parcels_owing_zero": int((dlq["total_owed"]<=0).sum()),
    "share_owed_by_top10pct_parcels": round(float(dlq.nlargest(max(1,int(0.10*dlq["pin_n"].nunique())), "total_owed")["total_owed"].sum()/dlq["total_owed"].sum()), 4),
    "prior_years_max": int(dlq["prior_years"].max()),
    "parcels_prior_years_ge1": int((dlq["prior_years"]>=1).sum()),
    "parcels_prior_years_ge3": int((dlq["prior_years"]>=3).sum()),
    "parcels_prior_years_ge5": int((dlq["prior_years"]>=5).sum()),
    "property_type_top": dlq["state_description"].value_counts().head(6).to_dict(),
    "billing_state_top": dlq["billing_city"].astype(str).str.extract(r",\s*([A-Z]{2})\s*$")[0].value_counts().head(8).to_dict(),
}
nb = dlq.groupby("neighborhood").agg(parcels=("pin_n","nunique"), owed=("total_owed","sum"), median_owed=("total_owed","median")).reset_index()
nb = nb[nb["neighborhood"].notna() & (nb["neighborhood"]!="None")].sort_values("parcels", ascending=False)
S["delinquency"]["top_neighborhoods"] = nb.head(12).round(2).to_dict("records")
nb.to_csv(D/"delinquency_by_neighborhood.csv", index=False)

# ---------- B. PLI violations ----------
cols = ["casefile_number","parcel_id","status","case_file_type","investigation_date",
        "investigation_outcome","neighborhood","ward","violation_code_section_title"]
pli = pd.read_csv(D/"pli_violations.csv", usecols=cols, dtype=str, low_memory=False)
pli["pin_n"] = pli["parcel_id"].map(norm_pin)
pli["inv_date"] = pd.to_datetime(pli["investigation_date"], errors="coerce")
pli["inv_year"] = pli["inv_date"].dt.year
S["pli"] = {
    "rows": int(len(pli)),
    "unique_cases": int(pli["casefile_number"].nunique()),
    "unique_parcels": int(pli["pin_n"].nunique()),
    "date_min": str(pli["inv_date"].min().date()) if pli["inv_date"].notna().any() else None,
    "date_max": str(pli["inv_date"].max().date()) if pli["inv_date"].notna().any() else None,
    "rows_missing_date": int(pli["inv_date"].isna().sum()),
    "status_counts": pli["status"].value_counts(dropna=False).head(8).to_dict(),
    "outcome_counts": pli["investigation_outcome"].value_counts(dropna=False).head(10).to_dict(),
    "case_type_counts": pli["case_file_type"].value_counts(dropna=False).head(10).to_dict(),
    "top_violation_sections": pli["violation_code_section_title"].value_counts(dropna=False).head(12).to_dict(),
    "cases_by_year": pli["inv_year"].value_counts().sort_index().tail(12).to_dict(),
}
UNRES = {"In Court","In Violation","Clean & Lien","Ready to Close","Under Investigation","Appealed"}
g = pli.groupby("casefile_number")
case_agg = g.agg(first_year=("inv_year","min"),
                 any_unresolved=("status", lambda s: bool(set(s) & UNRES)),
                 all_closed=("status", lambda s: set(s) <= {"Closed","Cancelled"}),
                 has_vf=("investigation_outcome", lambda s: (s=="Violation Found").any()),
                 has_nvf=("investigation_outcome", lambda s: (s=="No Violation Found").any()),
                 has_vr=("investigation_outcome", lambda s: (s=="Violation Resolved").any()),
                 parcel=("pin_n","first"), nbh=("neighborhood","first"))
S["pli"]["case_level_rows"] = int(len(case_agg))
S["pli"]["cases_unresolved_any_row"] = int(case_agg["any_unresolved"].sum())
S["pli"]["cases_all_closed"] = int(case_agg["all_closed"].sum())
S["pli"]["cases_with_violation_found"] = int(case_agg["has_vf"].sum())
S["pli"]["cases_with_no_violation_found"] = int(case_agg["has_nvf"].sum())
S["pli"]["cases_with_violation_resolved"] = int(case_agg["has_vr"].sum())
S["pli"]["share_cases_violation_found"] = round(float(case_agg["has_vf"].mean()), 4)
S["pli"]["share_cases_no_violation_found"] = round(float(case_agg["has_nvf"].mean()), 4)
dated = pli[pli["investigation_outcome"].notna()]
S["pli"]["investigation_rows_with_outcome"] = int(len(dated))
S["pli"]["nvf_share_investigation_rows"] = round(float((dated["investigation_outcome"]=="No Violation Found").mean()), 4)
S["pli"]["vf_share_investigation_rows"] = round(float((dated["investigation_outcome"]=="Violation Found").mean()), 4)
S["pli"]["cases_by_first_year"] = case_agg["first_year"].value_counts().sort_index().to_dict()
unres = case_agg[case_agg["any_unresolved"]]
S["pli"]["unresolved_cases_by_first_year"] = unres["first_year"].value_counts().sort_index().to_dict()
S["pli"]["unresolved_cases_first_year_pre2023"] = int((unres["first_year"]<2023).sum())
S["pli"]["parcels_with_unresolved_case"] = int(unres["parcel"].nunique())
cases = case_agg.reset_index()  # downstream: one row per case
pc = pli.groupby("pin_n").size()
S["pli"]["parcels_with_10plus_rows"] = int((pc>=10).sum())
S["pli"]["max_rows_one_parcel"] = int(pc.max())
pnb = pli.groupby("neighborhood").agg(rows=("casefile_number","count"), cases=("casefile_number","nunique")).reset_index()
pnb = pnb[pnb["neighborhood"].notna()].sort_values("cases", ascending=False)
pnb.to_csv(D/"pli_by_neighborhood.csv", index=False)
S["pli"]["top_neighborhoods_by_cases"] = pnb.head(10).round(4).to_dict("records")

# ---------- C. Condemned ----------
con = pd.read_csv(D/"condemned.csv", dtype=str)
con["pin_n"] = con["parcel_id"].map(norm_pin)
con["create_date"] = pd.to_datetime(con["create_date"], errors="coerce")
S["condemned"] = {
    "rows": int(len(con)),
    "unique_parcels": int(con["pin_n"].nunique()),
    "create_min": str(con["create_date"].min().date()), "create_max": str(con["create_date"].max().date()),
    "inspection_status_counts": con["inspection_status"].value_counts(dropna=False).head(8).to_dict(),
    "latest_result_counts": con["latest_inspection_result"].value_counts(dropna=False).head(8).to_dict(),
    "property_type_counts": con["property_type"].value_counts(dropna=False).head(6).to_dict(),
    "top_neighborhoods": con["neighborhood"].value_counts().head(12).to_dict(),
    "created_by_year": con["create_date"].dt.year.value_counts().sort_index().to_dict(),
}
con_latest = con.sort_values("create_date").groupby("pin_n").tail(1)
S["condemned"]["parcels_latest_result_counts"] = con_latest["latest_inspection_result"].value_counts(dropna=False).head(6).to_dict()
S["condemned"]["parcels_fail_share_of_inspected"] = round(float((con_latest["latest_inspection_result"]=="Fail").sum()/max(1, con_latest["latest_inspection_result"].isin(["Fail","Pass"]).sum())), 4)
con.to_csv(D/"condemned_clean.csv", index=False)

# ---------- D. Assessments (city base) ----------
asm = pd.read_csv(D/"assessments_pittsburgh.csv", dtype=str)
asm["pin_n"] = asm["PARID"].map(norm_pin)
asm["fmv"] = pd.to_numeric(asm["FAIRMARKETTOTAL"], errors="coerce")
S["assessments"] = {
    "rows": int(len(asm)), "unique_parcels": int(asm["pin_n"].nunique()),
    "asof": asm["ASOFDATE"].dropna().unique()[:3].tolist(),
    "class_top": asm["CLASSDESC"].value_counts().head(8).to_dict(),
    "median_fmv_all": round(float(asm["fmv"].median()), 2),
}
res = asm[asm["CLASSDESC"].str.contains("RESIDENTIAL", case=False, na=False)]
S["assessments"]["residential_parcels"] = int(len(res))
S["assessments"]["median_fmv_residential"] = round(float(res["fmv"].median()), 2)
mail = (asm["CHANGENOTICEADDRESS3"].fillna("") + " " + asm["CHANGENOTICEADDRESS4"].fillna("")).str.upper()
asm["mail_state"] = mail.str.extract(r"\b([A-Z]{2})\b\s*\d{0,5}\s*$")[0]
asm["mail_known"] = asm["mail_state"].notna()
asm["out_of_state"] = asm["mail_known"] & (asm["mail_state"]!="PA")
S["assessments"]["mail_state_known_share"] = round(float(asm["mail_known"].mean()), 4)
S["assessments"]["out_of_state_share_known"] = round(float(asm.loc[asm["mail_known"],"out_of_state"].mean()), 4)
asm.to_csv(D/"assessments_slim.csv", index=False)

# ---------- JOINS ----------
city = set(asm["pin_n"].dropna())
dlq_pins = set(dlq["pin_n"].dropna()); con_pins = set(con["pin_n"].dropna()); pli_pins = set(pli["pin_n"].dropna())
J = {}
J["match_rates"] = {
    "delinquency_pins_in_assessments": round(len(dlq_pins & city)/max(1,len(dlq_pins)), 4),
    "condemned_pins_in_assessments": round(len(con_pins & city)/max(1,len(con_pins)), 4),
    "pli_pins_in_assessments": round(len(pli_pins & city)/max(1,len(pli_pins)), 4),
}
J["delinquency_rate_city_parcels"] = round(len(dlq_pins & city)/len(city), 4)
J["condemned_rate_city_parcels"] = round(len(con_pins & city)/len(city), 4)
both_dc = dlq_pins & con_pins
J["delinquent_and_condemned"] = {
    "parcels": int(len(both_dc)),
    "share_of_condemned": round(len(both_dc)/len(con_pins), 4),
    "share_of_delinquent": round(len(both_dc)/len(dlq_pins), 4),
    "total_owed_by_these": round(float(dlq.loc[dlq["pin_n"].isin(both_dc),"total_owed"].sum()), 2),
    "median_owed_these": round(float(dlq.loc[dlq["pin_n"].isin(both_dc),"total_owed"].median()), 2),
    "median_owed_delinquent_not_condemned": round(float(dlq.loc[(dlq["total_owed"]>0) & (~dlq["pin_n"].isin(con_pins)),"total_owed"].median()), 2),
}
open_parcels = set(cases.loc[cases["any_unresolved"],"parcel"].dropna())
triple = both_dc & open_parcels
J["triple_stack"] = {
    "delinquent_condemned_unresolved_pli_parcels": int(len(triple)),
    "total_owed_by_triple": round(float(dlq.loc[dlq["pin_n"].isin(triple),"total_owed"].sum()), 2),
    "delinquent_and_unresolved_pli": int(len(dlq_pins & open_parcels)),
    "condemned_and_unresolved_pli": int(len(con_pins & open_parcels)),
    "share_of_condemned_with_unresolved_pli": round(len(con_pins & open_parcels)/len(con_pins), 4),
}
# PLI intensity on delinquent vs not
pli_cases_per_parcel = cases.groupby("parcel").size()
J["pli_case_means"] = {
    "mean_cases_delinquent_parcels_all": round(float(pli_cases_per_parcel.reindex(list(dlq_pins)).fillna(0).mean()), 3),
    "mean_cases_nondelinquent_city_parcels_all": round(float(pli_cases_per_parcel.reindex(list(city-dlq_pins)).fillna(0).mean()), 3),
}
dlq_case_counts = pli_cases_per_parcel.reindex(list(dlq_pins & pli_pins)).dropna()
nondlq_case_counts = pli_cases_per_parcel.reindex(list((city - dlq_pins) & pli_pins)).dropna()
J["pli_intensity"] = {
    "share_delinquent_parcels_with_pli_case": round(len(dlq_pins & pli_pins)/len(dlq_pins), 4),
    "share_nondelinquent_city_parcels_with_pli_case": round(len((city-dlq_pins) & pli_pins)/len(city-dlq_pins), 4),
    "median_cases_delinquent_with_cases": round(float(dlq_case_counts.median()), 2) if len(dlq_case_counts) else None,
    "median_cases_nondelinquent_with_cases": round(float(nondlq_case_counts.median()), 2) if len(nondlq_case_counts) else None,
}
# absentee gradient
amap = asm.set_index("pin_n")
def oos_share(pins):
    sub = amap.reindex(list(pins & city))
    sub = sub[sub["mail_known"]]
    if len(sub)==0: return None, 0
    return round(float(sub["out_of_state"].mean()), 4), int(len(sub))
for label, pins in [("all_city", city), ("delinquent", dlq_pins), ("condemned", con_pins),
                    ("delinquent_and_condemned", both_dc), ("triple", triple)]:
    s_, n_ = oos_share(pins)
    J.setdefault("out_of_state_mailing_share", {})[label] = {"share": s_, "n_known": n_}
# neighborhood stack: city neighborhood names are carried by the delinquency,
# condemned and PLI files (the assessment file carries only numeric NEIGHCODEs,
# so no per-neighborhood parcel denominator is taken from it). Rates here use
# delinquent parcels in the neighborhood as the denominator.
dlq_nb = dlq.groupby("neighborhood")["pin_n"].nunique().rename("delinquent_parcels")
con_nb = con.groupby("neighborhood")["pin_n"].nunique().rename("condemned_parcels")
owed_nb = dlq.groupby("neighborhood")["total_owed"].sum().rename("total_owed")
stack = pd.concat([dlq_nb, con_nb, owed_nb], axis=1).fillna(0)
stack["condemned_per_100_delinquent"] = 100*stack["condemned_parcels"]/stack["delinquent_parcels"]
stack = stack.sort_values("delinquent_parcels", ascending=False)
stack.round(4).to_csv(D/"neighborhood_stack.csv")
J["neighborhood_stack_top"] = stack.head(12).round(4).reset_index().to_dict("records")
J["neighborhood_note"] = "Assessment NEIGHDESC values are numeric codes (159 distinct), not names; neighborhood rates use delinquent-parcel denominators from the delinquency file itself."
S["joined"] = J
json.dump(S, open(Path(__file__).resolve().parent.parent/"stats.json","w"), indent=1, default=str)
print(json.dumps({k: (list(v)[:3] if isinstance(v,dict) else v) for k,v in S.items()}, indent=1, default=str)[:800])
print("stats.json written")

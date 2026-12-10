"""Recalculate audit tables from included scores; never calls an API or loads pickle/weights."""
import argparse,csv,json,math,re
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DIMS=["Strategic_Integration","Scenario_Analysis","Governance_Policy","Targets_Metrics_Price","Disclosure_Quality"]
PAPER_TAU=[.6604,.6814,.5424,.7712,.6125,.5326,.5239,.6013,.8498,.7003,.8327]
PAPER_GRADE_TAU=[.3594,.2434,.2573,.3586,.4014,.3581,.4416,.4640]
PAPER_GRADE_GAMMA=[.8567,.6103,.4121,.5324,.5898,.4844,.5821,.5754]
COMPANIES=["Tessy Plastics","AptarGroup","Porton","DANFOSS","DOMINGUES PAES EMPRESA DE SEGURANCA","ABM INDUSTRIES INC","Bloomberg"]
def ordinal(x,y):
    """Weighted pair counting; Kendall tau-b includes ties, gamma excludes tied pairs."""
    pairs=Counter(zip(x,y)); xs=Counter(x);ys=Counter(y);items=list(pairs.items())
    c=d=0
    for i,((a,b),weight) in enumerate(items):
        for (aa,bb),other in items[i+1:]:
            prod=(a-aa)*(b-bb)
            if prod>0:c+=weight*other
            elif prod<0:d+=weight*other
    n=len(x);n0=n*(n-1)//2
    tx=sum(k*(k-1)//2 for k in xs.values());ty=sum(k*(k-1)//2 for k in ys.values())
    den=math.sqrt((n0-tx)*(n0-ty))
    return {"n":n,"concordant_pairs":c,"discordant_pairs":d,
            "tau_b":(c-d)/den if den else None,"gamma":(c-d)/(c+d) if c+d else None}
def write(rows,path):
    pd.DataFrame(rows).to_csv(path,index=False,float_format="%.10g")
def rebuild(output):
    output.mkdir(parents=True,exist_ok=True)
    src=ROOT/"source";annual=[];dimension=[];counts=[];trajectories=[];taus=[];grades=[];problems=[]
    for year in range(2010,2021):
        m=pd.read_csv(src/f"data/scored/company_scores_master_rubric_{year}.csv")
        y=pd.read_csv(src/f"data/scored/company_climate_scores_{year}.csv")
        for tag,df in [("master",m),("yearly",y)]:
            if df.Company_Name.duplicated().any():raise ValueError(f"{year} {tag}: duplicate company keys")
        total=pd.to_numeric(m.Total_Score,errors="raise")
        annual.append({"year":year,"master_n":len(m),"yearly_n":len(y),"mean":total.mean(),"median":total.median(),
                       "sd_sample":total.std(ddof=1),"min":total.min(),"max":total.max(),
                       "dimension_sum_mismatches":int((m[DIMS].sum(axis=1)!=total).sum())})
        for dim in DIMS:
            vals=pd.to_numeric(m[dim],errors="raise")
            if not vals.between(0,4).all():raise ValueError(f"{year} {dim}: scores outside 0..4")
            dimension.append({"year":year,"dimension":dim,"n":len(vals),"zero_n":int((vals==0).sum()),
                              "mean":vals.mean(),"median":vals.median()})
            for score in range(5):counts.append({"year":year,"dimension":dim,"score":score,"n":int((vals==score).sum()),"proportion":float((vals==score).mean())})
        ranks=total.rank(method="average",pct=True)
        for company in COMPANIES:
            mask=m.Company_Name.eq(company)
            row={"year":year,"Company_Name":company,"present":bool(mask.any()),"percentile_average_ties":float(ranks[mask].iloc[0]) if mask.any() else None}
            row.update({col:float(m.loc[mask,col].iloc[0]) if mask.any() else None for col in DIMS+["Total_Score"]})
            trajectories.append(row)
        size=min(len(m),len(y))
        pos=ordinal(y.iloc[:size,-1].tolist(),total.iloc[:size].tolist())
        joined=y[["Company_Name",y.columns[-1]]].rename(columns={y.columns[-1]:"Yearly_Total"}).merge(m[["Company_Name","Total_Score"]],on="Company_Name",validate="one_to_one")
        matched=ordinal(joined.iloc[:,1].tolist(),joined.Total_Score.tolist())
        taus.append({"year":year,"paper_tau":PAPER_TAU[year-2010],"legacy_positional_n":size,"legacy_positional_tau":pos["tau_b"],
                     "matched_company_n":len(joined),"matched_company_tau":matched["tau_b"],
                     "paper_delta_positional":pos["tau_b"]-PAPER_TAU[year-2010] if pos["tau_b"] is not None else None})
        official=pd.read_excel(src/f"data/alist/cdp_company_year_score_{year}_climate_all.xlsx")
        merged=official.merge(m,left_on="company_name",right_on="Company_Name",how="inner")
        valid=merged.dropna().copy()
        valid["clean_grade"]=valid["score"].astype(str).str.replace(r"\d+","",regex=True).str.strip()
        valid=valid[valid.clean_grade.isin(["F","D-","D","C-","C","B-","B","A-","A"])].copy()
        codes=valid.clean_grade.str.replace("-","",regex=False).map({"F":0,"D":1,"C":2,"B":3,"A":4})
        res=ordinal(codes.tolist(),valid.Total_Score.tolist())
        grades.append({"year":year,"merged_prefilter_n":len(merged),"legacy_reported_n":len(merged[merged["score"]!="Not Available"].dropna()),"valid_letter_n":len(valid),
                       "tau_b_continuous_total":res["tau_b"],"gamma_continuous_total":res["gamma"],
                       "paper_tau":PAPER_GRADE_TAU[year-2013] if year>=2013 else None,
                       "paper_gamma":PAPER_GRADE_GAMMA[year-2013] if year>=2013 else None})
        if annual[-1]["dimension_sum_mismatches"]:problems.append({"year":year,"issue":"dimension sum differs from recorded total","n":annual[-1]["dimension_sum_mismatches"]})
    for rows,name in [(annual,"annual_score_summary"),(dimension,"dimension_summary"),(counts,"dimension_distribution"),
                       (trajectories,"selected_company_trajectories"),(taus,"kendall_yearly_vs_master"),(grades,"official_grade_agreement")]:
        write(rows,output/(name+".csv"))
    info={"scope":"Independent recalculation from saved CSV/XLSX inputs; no new model inference or exact plot-reproduction claim",
          "percentile":"pandas rank(method=average,pct=True); explicit cleanup convention, not verified production convention",
          "matching":"Exact Company_Name; no speculative entity resolution",
          "official_grades":"Recreates legacy continuous-total comparison; manuscript's five-bin thresholds unspecified",
          "missing_selected_company_years":sum(not r["present"] for r in trajectories),"data_quality_issues":problems}
    (output/"audit_summary.json").write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"output":str(output),"annual_rows":len(annual),"dimension_distribution_rows":len(counts),
                      "missing_selected_company_years":info["missing_selected_company_years"],"data_quality_issues":problems}))
if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,default=ROOT/"results/rebuilt")
    rebuild(ap.parse_args().output)

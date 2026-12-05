import pandas as pd, numpy as np, os
KOK="veri/acik"
M=pd.read_csv(f"{KOK}/metadata.csv")
rows=[]
cov={}
for t in ["electricity","chilledwater","hotwater","steam","gas"]:
    D=pd.read_csv(f"{KOK}/{t}_cleaned.csv",parse_dates=["timestamp"])
    V=D.drop(columns=["timestamp"])
    c=V.notna().mean()
    c.index=[i for i in V.columns]
    cov[t]=c
for s,g in M.groupby("site_id"):
    e=cov["electricity"].reindex(g.building_id).dropna()
    r={"saha":s,"bina":len(g),"sqm":int(g.sqm.sum()),"tz":g.timezone.iloc[0],
       "elek_sayac":len(e),"elek_kapsam":round(e.mean()*100,1) if len(e) else 0}
    for t in ["chilledwater","hotwater","steam","gas"]:
        x=cov[t].reindex(g.building_id).dropna()
        r[t[:4]]=len(x)
    rows.append(r)
print(pd.DataFrame(rows).sort_values("sqm",ascending=False).to_string(index=False))

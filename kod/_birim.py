import pandas as pd, numpy as np
KOK="veri/acik"
M=pd.read_csv(f"{KOK}/metadata.csv"); M=M[M.site_id=="Eagle"]
sq=M.set_index("building_id").sqm
for t in ["electricity","chilledwater","hotwater","steam"]:
    D=pd.read_csv(f"{KOK}/{t}_cleaned.csv",parse_dates=["timestamp"])
    c=[x for x in D.columns if x.startswith("Eagle_")]
    V=D[c]
    yil=V.sum()/2            # yillik toplam (2 yil)
    eui=(yil/sq.reindex(c)).dropna()
    print(f"{t:14s} sayac={len(c):4d} medyan_yillik={yil.median():12.0f} "
          f"medyan_birim/m2={eui.median():9.1f} p10={eui.quantile(.1):8.1f} p90={eui.quantile(.9):9.1f}")

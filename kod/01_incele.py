# -*- coding: utf-8 -*-
"""Yapi ve butunluk incelemesi. Kullanim: python -P kod/01_incele.py veri/acik"""
import sys, json, os
import pandas as pd, numpy as np

KOK = sys.argv[1]
TIP = ["electricity", "chilledwater", "hotwater", "steam", "gas"]
R = {}

M = pd.read_csv(os.path.join(KOK, "metadata.csv"))
R["meta"] = {"bina": len(M), "saha": M.site_id.nunique(), "sutun": len(M.columns)}
R["meta_eksik"] = {c: round(M[c].isna().mean() * 100, 1) for c in
                   ["sqm", "primaryspaceusage", "timezone", "yearbuilt", "occupants",
                    "numberoffloors", "industry", "heatingtype"]}
R["saha_bina"] = M.site_id.value_counts().to_dict()
R["kullanim"] = M.primaryspaceusage.value_counts().head(12).to_dict()
R["saat_dilimi"] = M.timezone.value_counts().to_dict()

W = pd.read_csv(os.path.join(KOK, "weather.csv"), parse_dates=["timestamp"])
R["hava"] = {"satir": len(W), "saha": W.site_id.nunique(),
             "ilk": str(W.timestamp.min()), "son": str(W.timestamp.max())}
R["hava_eksik"] = {c: round(W[c].isna().mean() * 100, 1) for c in W.columns if c not in
                   ["timestamp", "site_id"]}
# saha basina sicaklik kapsami ve beklenen saat sayisi
bek = 2 * 8760 + 24  # 2016 artik yil
hs = W.groupby("site_id").agg(satir=("timestamp", "size"),
                              sicaklik=("airTemperature", lambda s: s.notna().sum()))
hs["kapsam"] = (hs.sicaklik / bek * 100).round(1)
R["hava_saha"] = hs.kapsam.to_dict()

say = {}
for t in TIP:
    p = os.path.join(KOK, f"{t}_cleaned.csv")
    D = pd.read_csv(p, parse_dates=["timestamp"])
    V = D.drop(columns=["timestamp"])
    uzun = V.stack()
    say[t] = {
        "sayac": V.shape[1], "satir": len(D),
        "olcum": int(V.notna().sum().sum()),
        "doluluk": round(V.notna().sum().sum() / V.size * 100, 1),
        "sifir": int((uzun == 0).sum()), "negatif": int((uzun < 0).sum()),
        "medyan": round(float(uzun.median()), 2),
        "p999": round(float(uzun.quantile(0.999)), 1),
        "maks": round(float(uzun.max()), 1),
        "ilk": str(D.timestamp.min()), "son": str(D.timestamp.max()),
        "ts_benzersiz": int(D.timestamp.is_unique), "ts_sirali": int(D.timestamp.is_monotonic_increasing),
    }
    print(t, say[t]["sayac"], "sayac", say[t]["doluluk"], "% dolu", flush=True)
R["sayac"] = say

print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
json.dump(R, open("cikti/inceleme.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

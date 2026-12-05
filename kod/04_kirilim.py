# -*- coding: utf-8 -*-
"""Saat / gun / mevsim / bina / sicaklik kirilimlari.  python -P kod/04_kirilim.py"""
import json, numpy as np, pandas as pd

A = pd.read_pickle("cikti/enerji.pkl")
S = pd.read_pickle("cikti/sayac.pkl")
MS = pd.read_pickle("cikti/meta.pkl")
MT = pd.read_pickle("cikti/meta_tum.pkl")
H = json.load(open("cikti/hazirlik.json", encoding="utf-8"))
SQM = H["kapsam"]["gecerli_sqm"]
K = {}

# ------------------------------------------------------------------ saatlik profil
prof = []
for s in range(24):
    g = A[A.saat == s]
    prof.append({"saat": s,
                 "hafta_ici": round(float(g[~g.hafta_sonu].kwh.median()) / 1000, 1),
                 "hafta_sonu": round(float(g[g.hafta_sonu].kwh.median()) / 1000, 1),
                 "kis": round(float(g[(g.mevsim == "Kış") & ~g.hafta_sonu].kwh.median()) / 1000, 1),
                 "yaz": round(float(g[(g.mevsim == "Yaz") & ~g.hafta_sonu].kwh.median()) / 1000, 1)})
K["saat"] = prof

# ------------------------------------------------------------------ hafta gunu
GUN = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
gun = []
hi_med = float(A[~A.hafta_sonu].kwh.median())
for i, ad in enumerate(GUN):
    g = A[A.gun == i]
    gun.append({"gun": ad, "gunluk_mwh": round(float(g.groupby("tarih").kwh.sum().median()) / 1000, 1),
                "medyan_mwh": round(float(g.kwh.median()) / 1000, 1),
                "hafta_ici_yuzde": round(float(g.kwh.median() / hi_med * 100), 1),
                "tepe_mwh": round(float(g.groupby("saat").kwh.median().max()) / 1000, 1)})
K["gun"] = gun

# ------------------------------------------------------------------ mevsim
mev = []
for m in ["Kış", "İlkbahar", "Yaz", "Sonbahar"]:
    g = A[A.mevsim == m]
    mev.append({"mevsim": m, "saat": len(g),
                "ort_sic": round(float(g.sic.mean()), 1),
                "ort_mwh": round(float(g.kwh.mean()) / 1000, 1),
                "gunluk_gwh": round(float(g.groupby("tarih").kwh.sum().mean()) / 1e6, 3),
                "taban_mwh": round(float(g[(~g.hafta_sonu) & g.saat.between(0, 4)].kwh.median()) / 1000, 1),
                "tepe_mwh": round(float(g[~g.hafta_sonu].groupby("saat").kwh.median().max()) / 1000, 1),
                "pay": round(float(g.kwh.sum() / A.kwh.sum() * 100), 1)})
K["mevsim"] = mev

# ------------------------------------------------------------------ aylik seri
ay = A.groupby([A.yil, A.ay]).agg(kwh=("kwh", "sum"), sic=("sic", "mean"),
                                  gun=("tarih", "nunique")).reset_index()
ay["gunluk_mwh"] = (ay.kwh / ay.gun / 1000).round(1)
K["ay"] = [{"etiket": f"{int(r.ay):02d}/{str(int(r.yil))[2:]}", "yil": int(r.yil), "ayno": int(r.ay),
            "gwh": round(r.kwh / 1e6, 2), "sic": round(r.sic, 1),
            "gunluk_mwh": r.gunluk_mwh} for r in ay.itertuples()]

# ------------------------------------------------------------------ sicaklik bantlari
kes = [-30, -10, 0, 5, 10, 15, 18, 21, 24, 27, 40]
A["band"] = pd.cut(A.sic, kes)
sb = []
for b, g in A.groupby("band", observed=True):
    if len(g) < 50: continue
    sb.append({"band": f"{int(b.left)} – {int(b.right)}", "alt": int(b.left), "ust": int(b.right),
               "saat": len(g), "pay": round(len(g) / len(A) * 100, 1),
               "ort_mwh": round(float(g.kwh.mean()) / 1000, 1),
               "mesai_mwh": round(float(g[g.mesai].kwh.mean()) / 1000, 1) if g.mesai.any() else None,
               "dmesai_mwh": round(float(g[~g.mesai].kwh.mean()) / 1000, 1)})
K["sicaklik"] = sb

# donus noktasi: mesai disi yukun en dusuk oldugu band
dd = min([x for x in sb if x["dmesai_mwh"]], key=lambda x: x["dmesai_mwh"])
K["donus"] = {"band": dd["band"], "mwh": dd["dmesai_mwh"]}

# ------------------------------------------------------------------ isi haritasi (168 saat)
hm = A.groupby("hafta_saati").kwh.median() / 1000
K["isi"] = {"deger": [round(float(x), 1) for x in hm.values],
            "min": round(float(hm.min()), 1), "maks": round(float(hm.max()), 1)}

# ------------------------------------------------------------------ bina kirilimi
yil = S.sum() / 2
kap = S.notna().mean()
B = pd.DataFrame({"yillik_kwh": yil, "kapsam": kap})
B["sqm"] = MS.sqm.reindex(B.index)
B["tip"] = MS.primaryspaceusage.reindex(B.index)
B["eui"] = B.yillik_kwh / B.sqm
B["pay"] = B.yillik_kwh / B.yillik_kwh.sum() * 100
# bina bazinda gece/gunduz
gece = S[(S.index.hour <= 4) & (S.index.dayofweek < 5)].median()
gunduz = S[(S.index.hour.isin(range(11, 16))) & (S.index.dayofweek < 5)].median()
hsonu = S[(S.index.hour <= 4) & (S.index.dayofweek >= 5)].median()
B["nolr"] = (hsonu / gunduz * 100)
B = B.sort_values("yillik_kwh", ascending=False)
K["bina_ozet"] = {"sayi": len(B), "eui_p10": round(float(B.eui.quantile(.1))),
                  "eui_med": round(float(B.eui.median())), "eui_p90": round(float(B.eui.quantile(.9))),
                  "nolr_med": round(float(B.nolr.median()), 1),
                  "ilk10_pay": round(float(B.pay.head(max(1, len(B) // 10)).sum()), 1),
                  "ilk10_sayi": max(1, len(B) // 10)}
K["bina"] = [{"ad": i.replace("Hog_", ""), "tip": r.tip, "sqm": int(r.sqm),
              "gwh": round(r.yillik_kwh / 1e6, 2), "pay": round(r.pay, 1),
              "eui": round(r.eui), "nolr": round(r.nolr, 1) if np.isfinite(r.nolr) else None,
              "kapsam": round(r.kapsam * 100, 1)}
             for i, r in B.head(15).iterrows()]

# ------------------------------------------------------------------ kullanim tipi
tip = []
for t, g in B.groupby("tip"):
    if len(g) < 3: continue
    tip.append({"tip": t, "bina": len(g), "sqm": int(g.sqm.sum()),
                "gwh": round(float(g.yillik_kwh.sum()) / 1e6, 1),
                "pay": round(float(g.pay.sum()), 1),
                "eui_med": round(float(g.eui.median())),
                "nolr_med": round(float(g.nolr.median()), 1)})
tip.sort(key=lambda r: -r["pay"])
K["tip"] = tip

# ------------------------------------------------------------------ NOLR dagilimi
nl = B.nolr.dropna()
K["nolr"] = {"p10": round(float(nl.quantile(.1)), 1), "med": round(float(nl.median()), 1),
             "p90": round(float(nl.quantile(.9)), 1),
             "yuksek": int((nl > 80).sum()), "dusuk": int((nl < 50).sum()),
             "yuksek_pay": round(float(B[B.nolr > 80].pay.sum()), 1),
             "liste": [{"ad": i.replace("Hog_", ""), "tip": r.tip, "nolr": round(r.nolr, 1),
                        "gwh": round(r.yillik_kwh / 1e6, 2), "pay": round(r.pay, 1)}
                       for i, r in B[B.nolr > 80].sort_values("yillik_kwh", ascending=False).head(10).iterrows()]}

# ------------------------------------------------------------------ saha kiyasi (19 saha)
import os
E = pd.read_csv("veri/acik/electricity_cleaned.csv", parse_dates=["timestamp"]).set_index("timestamp")
tam = pd.date_range("2016-01-01", "2017-12-31 23:00", freq="h")
E = E.reindex(tam).mask(lambda x: x <= 0)
kiyas = []
for s, g in MT.groupby("site_id"):
    c = [x for x in g.building_id if x in E.columns]
    if not c: continue
    V = E[c]; kp = V.notna().mean(); G = list(kp[kp >= 0.80].index)
    if len(G) < 10: continue
    sq = g.set_index("building_id").sqm.reindex(G).sum()
    kiyas.append({"saha": s, "bina": len(G), "sqm": int(sq),
                  "eui": round(float(V[G].sum().sum() / 2 / sq), 1),
                  "kapsam": round(float(kp.reindex(G).mean() * 100), 1)})
kiyas.sort(key=lambda r: -r["eui"])
K["kiyas"] = kiyas
K["kiyas_ozet"] = {"saha": len(kiyas), "medyan_eui": round(float(np.median([r["eui"] for r in kiyas])), 1),
                   "hog_sira": [r["saha"] for r in kiyas].index("Hog") + 1}

json.dump(K, open("cikti/kirilim.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: K[k] for k in ["mevsim", "donus", "bina_ozet", "nolr", "kiyas_ozet"]},
                 ensure_ascii=False, indent=1))
print("\ntip:", json.dumps(K["tip"], ensure_ascii=False))

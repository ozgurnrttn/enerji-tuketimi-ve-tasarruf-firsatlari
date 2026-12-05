# -*- coding: utf-8 -*-
"""Temizlik ve hazirlik.  Kullanim: python -P kod/02_hazirla.py veri/acik

ON KARARLAR (hepsi rapora girer)
--------------------------------
1. OZNE.  Brief "bir bina veya isletme" istiyor. 19 sahanin ici taranip Hog kampusu
   secildi: 163 bina, %99,4 olcum kapsami, net bir calisma orintisi (tepe/gece 1,51,
   hafta sonu/hafta ici 0,84) ve iki ek yakit (sogutma suyu, buhar). Diger 18 saha
   yalnizca kiyas icin kullanilir.
   Not: ilk aday Eagle idi; elektrigi neredeyse tamamen sicaklik izliyor, ofislerinde
   bile calisma saati basamagi yok (tepe/gece 1,22, sabah rampasi 1,07). Calisma
   takvimi analizi orada kurulamadigi icin vazgecildi. Bu eleme rapora girer.
2. BIRIM.  Elektrigin yillik yogunlugu 173 kWh/m2 - bir kampus icin makul. Sogutma
   suyu ve sicak su ise m2 basina yuz binlerce "birim" veriyor; bunlar kWh olamaz.
   TUM mutlak KPI'lar YALNIZCA ELEKTRIK uzerinden hesaplanir. Sogutma suyu ve buhar
   sadece kendi ortalamasina normalize edilmis SEKIL olarak kullanilir, toplanmaz.
3. SAAT DILIMI.  17 544 saatlik damga kesintisiz ve benzersiz: ne ilkbaharda eksik
   saat ne sonbaharda tekrar eden saat var. Oysa saha US/Central, yani yaz saati
   uygulayan bir bolge. Demek ki kaynak, DST gecislerini damgaya yansitmamis.
4. DST TESTI.  Damga yerel STANDART saat olsaydi, saat ileri alindiginda binanin
   sabah rampasi damgada bir saat ERKENE kayardi. Haftalik rampa orta noktasi yil
   boyunca hesaplanip iki gecis tarihinin (Mart/Kasim) etrafina bakilir.
5. SIFIR.  Elektrikte sifir fiziksel olarak mumkun degil: EKSIK sayilir.
6. DONMUS SAYAC.  Arka arkaya >= 24 saat birebir ayni deger okuyan sayac o aralikta
   donmus sayilir; o olcumler EKSIK isaretlenir.
7. SAYAC DEGISIMI.  2016 ve 2017 medyanlari arasinda >= 3 kat fark varsa seviye
   kaymasi suphesi vardir; bu sayaclar yil-yila karsilastirmadan cikarilir.
8. ASIRI UC.  Kendi medyaninin 20 katindan buyuk tek saatlik okuma EKSIK isaretlenir.
8b. SEVIYE KIRILMASI.  Bir sayacin herhangi bir ayinin medyani, kendi iki yillik
    medyaninin 50 katini geciyorsa o sayac birim/sayac kirilmasi yasamis demektir ve
    TAMAMEN cikarilir. Sogutma suyunda ve buharda birer sayac bu testi tetikliyor;
    ikisi de cikarilmadan once kampusun mevsimselligi TERSINE donuk gorunuyordu.
9. KAPSAM ESIGI.  Temizlikten sonra iki yilin %80'inden azi dolu olan sayac, yillik
   toplam ve EUI hesaplarindan cikarilir.
10. CALISMA TAKVIMI VERIDE YOK.  Calisma saatleri olcumden TURETILIR: hafta ici
    medyan profilin gece tabani ile gunduz platosu arasindaki orta noktayi gectigi
    saat. Bu bir cikarimdir.
"""
import sys, os, json
import pandas as pd, numpy as np

KOK = sys.argv[1] if len(sys.argv) > 1 else "veri/acik"
SAHA = "Hog"
K = {}
tam = pd.date_range("2016-01-01", "2017-12-31 23:00", freq="h")

M = pd.read_csv(f"{KOK}/metadata.csv")
MS = M[M.site_id == SAHA].set_index("building_id")
K["saha"] = {"ad": SAHA, "bina": len(MS), "sqm": int(MS.sqm.sum()),
             "tz": MS.timezone.iloc[0],
             "sqm_medyan": int(MS.sqm.median()), "sqm_min": int(MS.sqm.min()),
             "sqm_maks": int(MS.sqm.max()),
             "yil_bilinen": int(MS.yearbuilt.notna().sum()),
             "yil_medyan": int(MS.yearbuilt.median()) if MS.yearbuilt.notna().any() else None}

# ozne secimi kaydi (rapora girer)
K["secim"] = {"aday_saha": 19, "secilen": SAHA,
              "elenen_ornek": {"saha": "Eagle", "tepe_gece": 1.22, "sabah_rampa": 1.07,
                               "neden": "çalışma saati basamağı yok"},
              "olcut": ["ölçüm kapsamı ≥ %95", "tepe/gece ≥ 1,4",
                        "hafta sonu/hafta içi ≤ 0,90", "en az iki ek yakıt"]}

W = pd.read_csv(f"{KOK}/weather.csv", parse_dates=["timestamp"])
W = W[W.site_id == SAHA].set_index("timestamp").sort_index().reindex(tam)
K["hava"] = {"sicaklik_eksik": int(W.airTemperature.isna().sum()),
             "min": round(float(W.airTemperature.min()), 1),
             "maks": round(float(W.airTemperature.max()), 1),
             "ort": round(float(W.airTemperature.mean()), 1)}
W["sic"] = W.airTemperature.interpolate(limit=6)
K["hava"]["doldurulan"] = int(K["hava"]["sicaklik_eksik"] - W.sic.isna().sum())
K["hava"]["kalan_eksik"] = int(W.sic.isna().sum())

def kirilma_bul(V):
    """karar 8b: aylik medyani kendi medyaninin 50 katini gecen sayaclar"""
    out = []
    for c in V.columns:
        s = V[c].dropna()
        if len(s) < 1000:
            continue
        am = s.groupby([s.index.year, s.index.month]).median()
        if len(am) and am.max() > 50 * max(s.median(), 1e-9):
            out.append((c, round(float(am.max() / max(s.median(), 1e-9)))))
    return out

# ---------------------------------------------------------------- elektrik temizligi
E = pd.read_csv(f"{KOK}/electricity_cleaned.csv", parse_dates=["timestamp"]).set_index("timestamp")
E = E[[c for c in E.columns if c.startswith(SAHA + "_")]].reindex(tam)
ham = int(E.notna().sum().sum())
K["temizlik"] = {"sayac": E.shape[1], "hucre": int(E.size), "ham_olcum": ham,
                 "ham_doluluk": round(ham / E.size * 100, 1),
                 "basta_eksik": int(E.isna().sum().sum())}

sifir = int((E == 0).sum().sum()); E = E.mask(E == 0)
neg = int((E < 0).sum().sum());   E = E.mask(E < 0)

donuk = 0; donuk_sayac = {}
for c in E.columns:
    s = E[c]
    grup = (s != s.shift()).cumsum()
    maske = (s.groupby(grup).transform("size") >= 24) & s.notna()
    n = int(maske.sum())
    if n:
        donuk += n; donuk_sayac[c] = n
    E.loc[maske, c] = np.nan

med = E.median()
uc = int((E > med * 20).sum().sum())
E = E.mask(E > med * 20)

kir_e = kirilma_bul(E)
E = E.drop(columns=[c for c, _ in kir_e])
K["kirilma"] = {"electricity": [{"sayac": c.replace(SAHA + "_", ""), "kat": k} for c, k in kir_e]}

K["temizlik"].update({"sifir": sifir, "negatif": neg, "donuk": donuk,
                      "donuk_sayac": len(donuk_sayac), "asiri_uc": uc,
                      "donuk_en_cok": sorted(donuk_sayac.items(), key=lambda x: -x[1])[:5],
                      "temiz_olcum": int(E.notna().sum().sum()),
                      "temiz_doluluk": round(E.notna().sum().sum() / E.size * 100, 1)})
K["temizlik"]["cikarilan"] = ham - K["temizlik"]["temiz_olcum"]

# seviye kaymasi
kayma = []
for c in E.columns:
    a, b = E.loc["2016", c].median(), E.loc["2017", c].median()
    if pd.notna(a) and pd.notna(b) and a > 0 and b > 0:
        o = max(a / b, b / a)
        if o >= 3:
            kayma.append({"sayac": c.replace(SAHA + "_", ""), "m2016": round(float(a), 1),
                          "m2017": round(float(b), 1), "oran": round(float(o), 1)})
kayma.sort(key=lambda r: -r["oran"])
K["kayma"] = {"sayi": len(kayma), "liste": kayma[:8]}

kap = E.notna().mean()
GECERLI = list(kap[kap >= 0.80].index)
K["kapsam"] = {"esik": 80, "gecerli": len(GECERLI), "elenen": int(E.shape[1] - len(GECERLI)),
               "elenen_liste": [{"sayac": c.replace(SAHA + "_", ""), "kapsam": round(float(kap[c] * 100), 1)}
                                for c in kap[kap < 0.80].sort_values().index][:10],
               "gecerli_sqm": int(MS.sqm.reindex(GECERLI).sum()),
               "gecerli_kapsam": round(float(kap.reindex(GECERLI).mean() * 100), 1)}

T = E[GECERLI].sum(axis=1, min_count=1)

# ---------------------------------------------------------------- DST testi
def orta_nokta(p):
    """gece tabani ile gunduz platosu arasindaki orta noktayi gectigi kesirli saat"""
    taban = p.loc[0:4].median(); plato = p.loc[11:15].median()
    if not np.isfinite(taban) or not np.isfinite(plato) or plato <= taban * 1.05:
        return None
    esik = (taban + plato) / 2
    for s in range(3, 13):
        if p.get(s, np.nan) >= esik > p.get(s - 1, np.nan):
            o, y = p.loc[s - 1], p.loc[s]
            return round(s - 1 + (esik - o) / (y - o), 3)
    return None

d = pd.DataFrame({"kwh": T})
d["saat"] = d.index.hour; d["gun"] = d.index.dayofweek
hi = d[d.gun < 5]
haftalik = []
for hafta, g in hi.groupby(pd.Grouper(freq="W")):
    p = g.groupby("saat").kwh.median()
    if len(p) == 24 and g.kwh.notna().sum() > 60:
        m = orta_nokta(p)
        if m: haftalik.append({"hafta": str(hafta.date()), "orta": m})
H = pd.DataFrame(haftalik)
H["t"] = pd.to_datetime(H.hafta)
GECIS = ["2016-03-13", "2016-11-06", "2017-03-12", "2017-11-05"]
def pencere(tarih, once=4, sonra=4):
    t = pd.Timestamp(tarih)
    a = H[(H.t > t - pd.Timedelta(weeks=once)) & (H.t <= t)].orta.median()
    b = H[(H.t > t) & (H.t <= t + pd.Timedelta(weeks=sonra))].orta.median()
    return (round(float(a), 2) if np.isfinite(a) else None,
            round(float(b), 2) if np.isfinite(b) else None)
K["dst"] = {"damga_sayisi": len(tam), "eksik_saat": 0, "tekrar_saat": 0,
            "haftalik": haftalik,
            "gecis": [{"tarih": g, "once": pencere(g)[0], "sonra": pencere(g)[1],
                       "fark": round(pencere(g)[1] - pencere(g)[0], 2)
                       if pencere(g)[0] and pencere(g)[1] else None} for g in GECIS]}
K["dst"]["maks_kayma"] = max(abs(x["fark"]) for x in K["dst"]["gecis"] if x["fark"] is not None)

# ---------------------------------------------------------------- calisma saatleri
p = hi.groupby("saat").kwh.median()
taban = p.loc[0:4].median(); plato = p.loc[11:15].median()
esik = (taban + plato) / 2
cal = [int(s) for s in p.index if p.loc[s] >= esik]
K["calisma"] = {"baslangic": min(cal), "bitis": max(cal), "saat": len(cal),
                "gece_taban": round(float(taban) / 1000, 1),
                "gunduz_plato": round(float(plato) / 1000, 1),
                "tepe_saat": int(p.idxmax()), "tepe": round(float(p.max()) / 1000, 1),
                "tepe_gece": round(float(p.max() / taban), 2),
                "hafta_sonu_orani": round(float(d[d.gun >= 5].kwh.median() / hi.kwh.median() * 100), 1),
                "taban_pay": round(float(taban * 8760 / T.resample("YE").sum().mean() * 100), 1)}

# ---------------------------------------------------------------- diger yakitlar (sekil)
sekil = {}
for t in ["chilledwater", "steam"]:
    D = pd.read_csv(f"{KOK}/{t}_cleaned.csv", parse_dates=["timestamp"]).set_index("timestamp")
    c = [x for x in D.columns if x.startswith(SAHA + "_")]
    V = D[c].reindex(tam).mask(lambda x: x < 0)
    V_once = V.copy()
    kir = kirilma_bul(V.mask(V == 0))
    K["kirilma"][t] = [{"sayac": x.replace(SAHA + "_", ""), "kat": k} for x, k in kir]
    V = V.drop(columns=[x for x, _ in kir])
    kapt = V.notna().mean(); iyi = list(kapt[kapt >= 0.80].index)
    s = V[iyi].sum(axis=1, min_count=1)
    sekil[t] = s / s.mean()
    K.setdefault("yakit", {})[t] = {
        "sayac": len(c), "gecerli": len(iyi),
        "sifir_pay": round(float((V[iyi] == 0).sum().sum() / V[iyi].notna().sum().sum() * 100), 1),
        "yaz_kis": round(float(s[s.index.month.isin([6, 7, 8])].mean() /
                               s[s.index.month.isin([12, 1, 2])].mean()), 2),
        "elenen": len(kir),
        "sic_kor": round(float(s.corr(W.sic)), 3),
        "sic_kor_once": round(float(V_once.sum(axis=1, min_count=1).corr(W.sic)), 3),
        "aylik": [round(float(x), 2) for x in (lambda m: m / m.mean())(
            s.groupby(s.index.month).mean())]}

# ---------------------------------------------------------------- analiz cercevesi
A = pd.DataFrame({"kwh": T, "sic": W.sic})
for t, s in sekil.items():
    A[t] = s
A["saat"] = A.index.hour
A["gun"] = A.index.dayofweek
A["hafta_sonu"] = A.gun >= 5
A["ay"] = A.index.month
A["tarih"] = A.index.normalize()
A["yil"] = A.index.year
A["mevsim"] = A.ay.map({12: "Kış", 1: "Kış", 2: "Kış", 3: "İlkbahar", 4: "İlkbahar",
                        5: "İlkbahar", 6: "Yaz", 7: "Yaz", 8: "Yaz", 9: "Sonbahar",
                        10: "Sonbahar", 11: "Sonbahar"})
A["hafta_saati"] = A.gun * 24 + A.saat
A["mesai"] = (~A.hafta_sonu) & A.saat.between(K["calisma"]["baslangic"], K["calisma"]["bitis"])
A["hdh"] = (18 - A.sic).clip(lower=0)
A["cdh"] = (A.sic - 18).clip(lower=0)

K["cerceve"] = {"satir": len(A), "kwh_eksik": int(A.kwh.isna().sum()),
                "kwh_2016": int(A.loc["2016"].kwh.sum()), "kwh_2017": int(A.loc["2017"].kwh.sum()),
                "sqm": K["kapsam"]["gecerli_sqm"]}

A.to_pickle("cikti/enerji.pkl"); E[GECERLI].to_pickle("cikti/sayac.pkl")
MS.to_pickle("cikti/meta.pkl"); W.to_pickle("cikti/hava.pkl")
M.to_pickle("cikti/meta_tum.pkl")

exec(open("kod/_sozluk.py", encoding="utf-8").read())
json.dump(K, open("cikti/hazirlik.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: v for k, v in K.items() if k not in ["sozluk", "sozluk_yok", "dst"]},
                 ensure_ascii=False, indent=1, default=str))
print("DST:", json.dumps(K["dst"]["gecis"], ensure_ascii=False), "maks", K["dst"]["maks_kayma"])

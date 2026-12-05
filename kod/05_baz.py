# -*- coding: utf-8 -*-
"""Baz cizgisi (TOWT) ve olagandisi donemler.  python -P kod/05_baz.py

MODEL: LBNL'in "Time-Of-Week and Temperature" yaklasimi.
  E_t = sum_{w=0}^{167} a_w * 1[hafta_saati_t = w]
      + sum_j b_j^occ * f_j(T_t) * 1[mesai]
      + sum_j b_j^unocc * f_j(T_t) * 1[mesai degil]
  f_j: sicakligin parcali dogrusal taban fonksiyonlari (6 dilim).
168 hafta-saati gostergesi calisma takvimini, parcali sicaklik terimi havayi tasir.
Boylece "hava ve calisma saati dikkate alinmis" bir kiyas elde edilir (brief madde 10).
"""
import json, numpy as np, pandas as pd

A = pd.read_pickle("cikti/enerji.pkl")
H = json.load(open("cikti/hazirlik.json", encoding="utf-8"))
K = {}

KES = [-25, -10, 0, 8, 15, 21, 27, 40]
def sicaklik_tabani(T):
    """parcali dogrusal taban: her dilimde o dilime dusen derece"""
    M = np.zeros((len(T), len(KES) - 1))
    for j in range(len(KES) - 1):
        M[:, j] = np.clip(T - KES[j], 0, KES[j + 1] - KES[j])
    return M

def tasarim(d):
    n = len(d)
    W = np.zeros((n, 168))
    W[np.arange(n), d.hafta_saati.values] = 1
    S = sicaklik_tabani(d.sic.values)
    occ = d.mesai.values.astype(float)[:, None]
    return np.hstack([W, S * occ, S * (1 - occ)])

M16 = A.loc["2016"].dropna(subset=["kwh", "sic"])
M17 = A.loc["2017"].dropna(subset=["kwh", "sic"])
X16, y16 = tasarim(M16), M16.kwh.values
kat, *_ = np.linalg.lstsq(X16, y16, rcond=None)

def tahmin(d):
    return tasarim(d) @ kat

def uyum(y, yh):
    r = y - yh
    return {"cvrmse": round(float(np.sqrt((r ** 2).mean()) / y.mean() * 100), 1),
            "nmbe": round(float(r.mean() / y.mean() * 100), 2),
            "r2": round(float(1 - (r ** 2).sum() / ((y - y.mean()) ** 2).sum()), 3),
            "mae_mwh": round(float(np.abs(r).mean()) / 1000, 2)}

ic = uyum(y16, tahmin(M16))
dis = uyum(M17.kwh.values, tahmin(M17))
K["model"] = {"parametre": X16.shape[1], "gozlem_2016": len(M16), "gozlem_2017": len(M17),
              "kesim": KES, "ic_uyum": ic, "dis_uyum": dis,
              "esik": {"cvrmse": 30, "nmbe": 10, "kaynak": "ASHRAE Guideline 14, saatlik model"},
              "gecti": bool(dis["cvrmse"] <= 30 and abs(dis["nmbe"]) <= 10)}

# ---- naif karsilastirma: modelin degeri ne kadar?
naif = {"sabit": uyum(M17.kwh.values, np.full(len(M17), y16.mean())),
        "sadece_takvim": None, "sadece_sicaklik": None}
Wo = np.zeros((len(M16), 168)); Wo[np.arange(len(M16)), M16.hafta_saati.values] = 1
k1, *_ = np.linalg.lstsq(Wo, y16, rcond=None)
W7 = np.zeros((len(M17), 168)); W7[np.arange(len(M17)), M17.hafta_saati.values] = 1
naif["sadece_takvim"] = uyum(M17.kwh.values, W7 @ k1)
S16 = np.hstack([np.ones((len(M16), 1)), sicaklik_tabani(M16.sic.values)])
k2, *_ = np.linalg.lstsq(S16, y16, rcond=None)
S17 = np.hstack([np.ones((len(M17), 1)), sicaklik_tabani(M17.sic.values)])
naif["sadece_sicaklik"] = uyum(M17.kwh.values, S17 @ k2)
K["naif"] = naif

# ---- hava duzeltmeli yil-yila
bek17 = float(tahmin(M17).sum())
ger17 = float(M17.kwh.sum())
ger16 = float(M16.kwh.sum())
K["yilyila"] = {
    "ger_2016_gwh": round(ger16 / 1e6, 1), "ger_2017_gwh": round(ger17 / 1e6, 1),
    "ham_degisim": round((ger17 / ger16 - 1) * 100, 1),
    "beklenen_2017_gwh": round(bek17 / 1e6, 1),
    "hava_duzeltmeli": round((ger17 / bek17 - 1) * 100, 1),
    "fark_gwh": round((ger17 - bek17) / 1e6, 1),
    "sic_2016": round(float(M16.sic.mean()), 1), "sic_2017": round(float(M17.sic.mean()), 1),
    "cdh_2016": int(M16.cdh.sum()), "cdh_2017": int(M17.cdh.sum()),
    "hdh_2016": int(M16.hdh.sum()), "hdh_2017": int(M17.hdh.sum())}

# ---- artiklar ve olagandisi donemler
A2 = A.dropna(subset=["kwh", "sic"]).copy()
A2["beklenen"] = tahmin(A2)
A2["artik"] = A2.kwh - A2.beklenen
sd = float(A2.loc["2016"].artik.std())
A2["z"] = A2.artik / sd
K["artik"] = {"sd_mwh": round(sd / 1000, 2),
              "p1": round(float(A2.z.quantile(.01)), 2), "p99": round(float(A2.z.quantile(.99)), 2),
              "asiri": int((A2.z.abs() > 3).sum()),
              "asiri_pay": round(float((A2.z.abs() > 3).mean() * 100), 2)}

# ardisik >=6 saat ayni yonde |z|>2 olan bloklar
isar = np.where(A2.z > 2, 1, np.where(A2.z < -2, -1, 0))
A2["isaret"] = isar
grup = (A2.isaret != A2.isaret.shift()).cumsum()
don = []
for _, g in A2.groupby(grup):
    if g.isaret.iloc[0] == 0 or len(g) < 6:
        continue
    don.append({"baslangic": str(g.index[0]), "bitis": str(g.index[-1]), "saat": len(g),
                "yon": "yüksek" if g.isaret.iloc[0] > 0 else "düşük",
                "sapma_mwh": round(float(g.artik.sum()) / 1000, 1),
                "ort_z": round(float(g.z.mean()), 2),
                "ger_mwh": round(float(g.kwh.mean()) / 1000, 1),
                "bek_mwh": round(float(g.beklenen.mean()) / 1000, 1),
                "sic": round(float(g.sic.mean()), 1)})
don.sort(key=lambda r: -abs(r["sapma_mwh"]))
K["donem"] = {"sayi": len(don),
              "yuksek": sum(1 for r in don if r["yon"] == "yüksek"),
              "dusuk": sum(1 for r in don if r["yon"] == "düşük"),
              "toplam_saat": sum(r["saat"] for r in don),
              "saat_pay": round(sum(r["saat"] for r in don) / len(A2) * 100, 1),
              "net_gwh": round(sum(r["sapma_mwh"] for r in don) / 1000, 2),
              "ilk": don[:12]}

# ---- resmi tatil siniflamasi (brief madde 9: kanitlanmadikca "anomali" deme)
# Saha metaverisi saat dilimini US/Central veriyor; ABD federal tatilleri kullanildi.
TATIL = {
 "2016-01-01": "Yılbaşı", "2016-01-18": "MLK Günü", "2016-02-15": "Başkanlar Günü",
 "2016-05-30": "Anma Günü", "2016-07-04": "Bağımsızlık Günü", "2016-09-05": "İşçi Bayramı",
 "2016-10-10": "Kolomb Günü", "2016-11-11": "Gaziler Günü", "2016-11-24": "Şükran Günü",
 "2016-11-25": "Şükran ertesi", "2016-12-26": "Noel (resmî)",
 "2017-01-02": "Yılbaşı (resmî)", "2017-01-16": "MLK Günü", "2017-02-20": "Başkanlar Günü",
 "2017-05-29": "Anma Günü", "2017-07-04": "Bağımsızlık Günü", "2017-09-04": "İşçi Bayramı",
 "2017-10-09": "Kolomb Günü", "2017-11-10": "Gaziler Günü", "2017-11-23": "Şükran Günü",
 "2017-11-24": "Şükran ertesi", "2017-12-25": "Noel"}
KIS_TATIL = (pd.date_range("2016-12-23", "2017-01-02").union(
             pd.date_range("2017-12-23", "2017-12-31")))
def etiketle(r):
    g = pd.date_range(pd.Timestamp(r["baslangic"]).normalize(),
                      pd.Timestamp(r["bitis"]).normalize())
    for d in g:
        k = str(d.date())
        if k in TATIL:
            return TATIL[k]
        if d in KIS_TATIL:
            return "Yılbaşı tatili"
    return None
for r in don:
    r["tatil"] = etiketle(r)
tatilli = [r for r in don if r["tatil"]]
K["donem"]["tatil_aciklanan"] = len(tatilli)
K["donem"]["tatil_dusuk"] = sum(1 for r in tatilli if r["yon"] == "düşük")
K["donem"]["aciklanamayan"] = len(don) - len(tatilli)
K["donem"]["tatil_saat_pay"] = round(sum(r["saat"] for r in tatilli) /
                                     max(sum(r["saat"] for r in don), 1) * 100, 1)
K["donem"]["ilk"] = don[:12]
K["donem"]["aciklanamayan_ilk"] = [r for r in don if not r["tatil"]][:10]

# ---- gunluk artik serisi (grafik icin)
gun = A2.groupby(A2.index.normalize()).agg(ger=("kwh", "sum"), bek=("beklenen", "sum"))
gun["sapma"] = (gun.ger - gun.bek) / gun.bek * 100
K["gunluk"] = [{"t": str(i.date()), "sapma": round(float(r.sapma), 1),
                "ger": round(float(r.ger) / 1000, 1)} for i, r in gun.iterrows()]
K["gunluk_ozet"] = {"gun": len(gun), "p5": round(float(gun.sapma.quantile(.05)), 1),
                    "p95": round(float(gun.sapma.quantile(.95)), 1),
                    "asiri_gun": int((gun.sapma.abs() > 15).sum())}

# ---- en uzun dusuk donem (tatil adayi)
dusuk = [r for r in don if r["yon"] == "düşük"]
dusuk.sort(key=lambda r: -r["saat"])
K["tatil_aday"] = dusuk[:6]

A2[["kwh", "beklenen", "artik", "z"]].to_pickle("cikti/artik.pkl")
np.save("cikti/katsayi.npy", kat)
json.dump(K, open("cikti/baz.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print(json.dumps({k: K[k] for k in ["model", "naif", "yilyila", "artik", "gunluk_ozet"]},
                 ensure_ascii=False, indent=1))
print("\ndonem:", json.dumps({k: v for k, v in K["donem"].items() if k != "ilk"}, ensure_ascii=False))
for r in K["donem"]["ilk"][:6]: print(" ", r)

# -*- coding: utf-8 -*-
"""KPI tanimlari ve degerleri.  python -P kod/03_kpi.py"""
import json, numpy as np, pandas as pd

A = pd.read_pickle("cikti/enerji.pkl")
S = pd.read_pickle("cikti/sayac.pkl")
MS = pd.read_pickle("cikti/meta.pkl")
H = json.load(open("cikti/hazirlik.json", encoding="utf-8"))
SQM = H["kapsam"]["gecerli_sqm"]
K = {"liste": [], "olcelemez": []}

def kpi(ad, formul, deger, birim, nott, grup):
    K["liste"].append({"ad": ad, "formul": formul, "deger": deger,
                       "birim": birim, "not": nott, "grup": grup})

yil = A.groupby("yil").kwh.sum()
y16, y17 = float(yil[2016]), float(yil[2017])
ort = float(A.kwh.mean())
tepe = float(A.kwh.max())
p99 = float(A.kwh.quantile(0.99))
hi = A[~A.hafta_sonu]; hs = A[A.hafta_sonu]
taban = float(hi[hi.saat.between(0, 4)].kwh.median())
mesai = A[A.mesai].kwh.sum(); dmesai = A[~A.mesai].kwh.sum()
yogun = A.kwh.nlargest(int(len(A) * 0.10)).sum()

# ------------------------------------------------------------------ hacim
kpi("Toplam tüketim (2016)",
    r"E_{yıl} = \sum_{t=1}^{8784} E_t",
    round(y16 / 1e6, 1), "GWh",
    "2016 artık yıl: 8 784 saat. 138 geçerli sayacın toplamı.", "hacim")
kpi("Toplam tüketim (2017)",
    r"E_{yıl} = \sum_{t=1}^{8760} E_t",
    round(y17 / 1e6, 1), "GWh",
    f"2016'ya göre %{(y17/y16-1)*100:+.1f}. Ham değişim; hava düzeltmesi için bkz. baz çizgisi.", "hacim")
kpi("Alan başına tüketim (EUI)",
    r"EUI = \dfrac{E_{yıl}}{A_{brüt}}",
    round((y16 + y17) / 2 / SQM, 1), "kWh/m²·yıl",
    f"İki yılın ortalaması, {SQM:,} m² brüt alana bölündü.".replace(",", " "), "hacim")
kpi("Ortalama saatlik yük",
    r"\bar{P} = \dfrac{\sum E_t}{N}",
    round(ort / 1000, 1), "MWh/saat", "17 544 saatin ortalaması.", "hacim")

# ------------------------------------------------------------------ yogunluk
kpi("Tepe saatlik yük",
    r"P_{maks} = \max_t E_t",
    round(tepe / 1000, 1), "MWh/saat",
    "Tek bir saatin en yüksek değeri. Güç (kW) talebi veride olmadığı için "
    "tepe güç bedeli hesaplanamaz.", "yogunluk")
kpi("Yoğun saat tüketimi",
    r"E_{yoğun} = \sum_{t \in Y_{10}} E_t \;/\; \sum_t E_t",
    round(yogun / A.kwh.sum() * 100, 1), "%",
    "En yoğun %10 saatin (1 754 saat) toplam içindeki payı. Düz bir yük eğrisinde "
    "bu oran %10 olurdu.", "yogunluk")
kpi("Yük faktörü",
    r"LF = \dfrac{\bar{P}}{P_{maks}}",
    round(ort / tepe, 3), "oran",
    "1'e yakın = düz yük eğrisi. Tepe yükü p99 alınırsa %.3f." % (ort / p99), "yogunluk")
kpi("Taban yük",
    r"P_{taban} = \mathrm{medyan}\,\{E_t : t \in \text{hafta içi } 00{:}00\text{–}04{:}59\}",
    round(taban / 1000, 1), "MWh/saat",
    "Kampüs boşken çekilen yük. Hafta içi gece medyanı.", "yogunluk")
kpi("Taban yük payı",
    r"\rho_{taban} = \dfrac{P_{taban} \times 8760}{E_{yıl}}",
    round(taban * 8760 / ((y16 + y17) / 2) * 100, 1), "%",
    "Yıllık tüketimin ne kadarı, hiç kimse binada yokken de akacak olan yük. "
    "Bu raporun en önemli tek sayısı.", "yogunluk")
kpi("Tepe / taban oranı",
    r"\dfrac{P_{tepe}}{P_{taban}}",
    round(float(hi.groupby("saat").kwh.median().max()) / taban, 2), "oran",
    "Hafta içi medyan profilin tepesi, gece tabanına bölündü.", "yogunluk")

# ------------------------------------------------------------------ calisma
kpi("Mesai dışı tüketim payı",
    r"\rho_{mesai dışı} = \dfrac{\sum_{t \notin M} E_t}{\sum_t E_t}",
    round(dmesai / A.kwh.sum() * 100, 1), "%",
    f"Mesai = hafta içi {H['calisma']['baslangic']:02d}:00–{H['calisma']['bitis']:02d}:59 "
    f"(ölçümden türetildi). Yılın %{(~A.mesai).mean()*100:.0f}'i mesai dışı.", "calisma")
kpi("Hafta sonu / hafta içi oranı",
    r"\dfrac{\mathrm{medyan}\,E_{hafta sonu}}{\mathrm{medyan}\,E_{hafta içi}}",
    round(float(hs.kwh.median() / hi.kwh.median()) * 100, 1), "%",
    "Kampüs hafta sonu kapalıyken bile hafta içi yükünün bu kadarını çekiyor.", "calisma")
kpi("Boş saat yük oranı (NOLR)",
    r"NOLR = \dfrac{\mathrm{medyan}\,E_{hafta sonu\,gece}}{\mathrm{medyan}\,E_{hafta içi\,gündüz}}",
    round(float(hs[hs.saat.between(0, 4)].kwh.median() /
                hi[hi.saat.between(11, 15)].kwh.median()) * 100, 1), "%",
    "Binanın tamamen boş olduğu saatlerin, en dolu olduğu saatlere oranı. "
    "İyi işletilen bir kampüste %40–50 beklenir.", "calisma")

# ------------------------------------------------------------------ hava
cd = A[A.sic > 18]
hd = A[A.sic < 18]
import numpy.polynomial.polynomial as P
eg_c = np.polyfit(cd.cdh, cd.kwh, 1)[0]
eg_h = np.polyfit(hd.hdh, hd.kwh, 1)[0]
kpi("Soğutma duyarlılığı",
    r"\beta_{soğutma} = \dfrac{\partial E}{\partial CDH},\quad CDH_t = \max(T_t - 18,\,0)",
    round(eg_c, 0), "kWh/°C·saat",
    "18 °C üzerindeki her bir derece-saat, kampüse bu kadar ek elektrik yüklüyor.", "hava")
kpi("Isıtma duyarlılığı (elektrik)",
    r"\beta_{ısıtma} = \dfrac{\partial E}{\partial HDH},\quad HDH_t = \max(18 - T_t,\,0)",
    round(eg_h, 0), "kWh/°C·saat",
    "<strong>Negatif</strong>: hava soğudukça elektrik azalıyor. Kampüste kayda değer "
    "elektrikli ısıtma yok; ısıtma buharla yapılıyor, soğudukça yalnızca artakalan soğutma "
    "yükü çekiliyor. Tasarruf araması bu yüzden ısıtmaya değil soğutmaya ve taban yüke odaklandı.", "hava")
kpi("Sıcaklık–yük korelasyonu",
    r"r(E_t,\,T_t)",
    round(float(A.kwh.corr(A.sic)), 3), "Pearson r",
    "Pozitif: yük yazın artıyor. Ham korelasyon; çalışma saati etkisinden arındırılmamış.", "hava")

# ------------------------------------------------------------------ bina
bina = S.sum() / 2
eui_b = (bina / MS.sqm.reindex(bina.index)).dropna()
kpi("Bina EUI medyanı",
    r"\mathrm{medyan}_b\;\dfrac{E_{b,yıl}}{A_b}",
    round(float(eui_b.median()), 0), "kWh/m²·yıl",
    f"{len(eui_b)} bina. En düşük {eui_b.min():.0f}, en yüksek {eui_b.max():.0f}.", "bina")
kpi("Bina EUI açıklığı (p90/p10)",
    r"\dfrac{EUI_{p90}}{EUI_{p10}}",
    round(float(eui_b.quantile(0.9) / eui_b.quantile(0.1)), 1), "kat",
    "Aynı kampüste, aynı iklimde. Açıklığın tamamı verimsizlik değil: kullanım tipi "
    "ve çalışma saati farkları da burada.", "bina")
kpi("İlk %10 binanın tüketim payı",
    r"\dfrac{\sum_{b \in \text{en büyük }10\%} E_b}{\sum_b E_b}",
    round(float(bina.nlargest(max(1, len(bina) // 10)).sum() / bina.sum() * 100), 1), "%",
    f"{max(1, len(bina)//10)} bina. Müdahale önceliklendirmesi bu yüzden bina sayısına "
    "değil, tüketim payına göre yapıldı.", "bina")

K["ozet"] = {"gwh_2016": round(y16 / 1e6, 1), "gwh_2017": round(y17 / 1e6, 1),
             "eui": round((y16 + y17) / 2 / SQM, 1), "sqm": SQM,
             "taban_pay": round(taban * 8760 / ((y16 + y17) / 2) * 100, 1),
             "taban": round(taban / 1000, 1), "tepe": round(tepe / 1000, 1),
             "bina": len(eui_b), "eui_min": round(float(eui_b.min())),
             "eui_maks": round(float(eui_b.max())),
             "degisim": round((y17 / y16 - 1) * 100, 1)}

# ------------------------------------------------------------------ olculemeyenler
K["olcelemez"] = [
 ["Parasal tasarruf (₺ / $)", r"\text{Tasarruf} \times \text{birim fiyat}",
  "Veride hiçbir tarife yok. Bu rapor tasarrufu yalnızca kWh cinsinden verir."],
 ["Tepe güç (kW) bedeli", r"P_{kW}^{maks} \times \text{güç bedeli}",
  "Saatlik enerji var, anlık güç yok. 15 dakikalık tepe güç ölçülemez."],
 ["Uç kullanım dağılımı", r"E_{aydınlatma},\,E_{HVAC},\,E_{fiş}",
  "Alt sayaç yok. Bir binanın yükünün hangi sistemden geldiği bilinemez."],
 ["Konfor etkisi", r"\Delta T_{iç},\;\text{şikâyet sayısı}",
  "İç ortam ölçümü yok. Bir düşüşün verimlilikten mi konfordan feragatten mi geldiği "
  "ayırt edilemez."],
 ["Karbon etkisi", r"E \times \text{şebeke emisyon faktörü}",
  "Şebeke emisyon faktörü veride yok; sahanın hangi ülkede olduğu bile açıklanmamış."],
 ["Yatırım geri dönüşü", r"\dfrac{\text{Yatırım}}{\text{Yıllık tasarruf} \times \text{fiyat}}",
  "Ne ekipman maliyeti ne fiyat var. Öneriler bu yüzden parayla değil, "
  "<em>uygulama zorluğuyla</em> sıralandı."],
]

json.dump(K, open("cikti/kpi.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
for r in K["liste"]:
    print(f"{r['ad']:32s} {str(r['deger']):>10s} {r['birim']}")
print("\nozet:", json.dumps(K["ozet"], ensure_ascii=False))

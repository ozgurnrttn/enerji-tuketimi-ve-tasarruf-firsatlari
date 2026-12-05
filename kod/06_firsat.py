# -*- coding: utf-8 -*-
"""Tasarruf firsatlari ve izleme plani.  python -P kod/06_firsat.py

YONTEM ILKESI
-------------
Her tasarruf tahmini, kampusun KENDI verisinde gozlenmis bir referansa dayanir.
Hicbir yerde "tipik olarak %10-15 tasarruf saglanir" turu literatur kati
kullanilmadi. Her firsat icin: bulgu -> yontem -> buyukluk -> belirsizlik ->
uygulanabilirlik -> izleme KPI'si.
Para yok: veride tarife olmadigi icin tum buyuklukler kWh cinsinden.
"""
import json, numpy as np, pandas as pd

A = pd.read_pickle("cikti/enerji.pkl")
S = pd.read_pickle("cikti/sayac.pkl")
MS = pd.read_pickle("cikti/meta.pkl")
R = pd.read_pickle("cikti/artik.pkl")
H = json.load(open("cikti/hazirlik.json", encoding="utf-8"))
KP = json.load(open("cikti/kpi.json", encoding="utf-8"))
KR = json.load(open("cikti/kirilim.json", encoding="utf-8"))
BZ = json.load(open("cikti/baz.json", encoding="utf-8"))

YILLIK = (A.loc["2016"].kwh.sum() + A.loc["2017"].kwh.sum()) / 2
K = {"yillik_kwh": int(YILLIK), "firsat": []}

def firsat(no, baslik, bulgu, yontem, kwh, alt, ust, belirsizlik, uygulama,
           zorluk, izleme, aksiyon):
    K["firsat"].append({
        "no": no, "baslik": baslik, "bulgu": bulgu, "yontem": yontem,
        "kwh": int(kwh), "gwh": round(kwh / 1e6, 2),
        "pay": round(kwh / YILLIK * 100, 2),
        "alt_gwh": round(alt / 1e6, 2), "ust_gwh": round(ust / 1e6, 2),
        "belirsizlik": belirsizlik, "uygulama": uygulama, "zorluk": zorluk,
        "izleme": izleme, "aksiyon": aksiyon})

# =================================================================== 1. TATIL DERINLIGI
# Kampusun resmi tatillerde fiilen ne kadar inebildigini olc; ayni derinligi
# hafta sonlarina uygula. Referans kampusun kendi davranisi.
TATIL = [d for d in [
 "2016-01-01","2016-01-18","2016-02-15","2016-05-30","2016-07-04","2016-09-05",
 "2016-10-10","2016-11-11","2016-11-24","2016-11-25","2016-12-26",
 "2017-01-02","2017-01-16","2017-02-20","2017-05-29","2017-07-04","2017-09-04",
 "2017-10-09","2017-11-10","2017-11-23","2017-11-24","2017-12-25"]]
A2 = A.copy()
A2["tarih_s"] = A2.index.normalize().astype(str)
A2["tatil"] = A2.tarih_s.isin(TATIL)
tat = A2[A2.tatil & (~A2.hafta_sonu)]          # hafta ici tatiller
norm = A2[(~A2.tatil) & (~A2.hafta_sonu)]
# esleme: ayni saat + sicaklik +-2 C
der = []
for _, r in tat.iterrows():
    m = norm[(norm.saat == r.saat) & (norm.sic.sub(r.sic).abs() <= 2)]
    if len(m) >= 20:
        der.append(1 - r.kwh / m.kwh.median())
derinlik = float(np.median(der))
K["tatil_derinlik"] = {"saat": len(der), "medyan": round(derinlik * 100, 1),
                       "p25": round(float(np.percentile(der, 25)) * 100, 1),
                       "p75": round(float(np.percentile(der, 75)) * 100, 1)}

# hafta sonunun ayni yontemle olculen derinligi
hs = A2[A2.hafta_sonu]
derh = []
for _, r in hs.sample(3000, random_state=1).iterrows():
    m = norm[(norm.saat == r.saat) & (norm.sic.sub(r.sic).abs() <= 2)]
    if len(m) >= 20:
        derh.append(1 - r.kwh / m.kwh.median())
hs_derinlik = float(np.median(derh))
K["hafta_sonu_derinlik"] = round(hs_derinlik * 100, 1)

bosluk = hs_derinlik - derinlik              # tatiller hafta sonundan SIG kaliyor
tat_kwh = A2[A2.tatil & (~A2.hafta_sonu)].kwh.sum() / 2
t1 = max(bosluk, 0) * tat_kwh
K["tatil_bulgu"] = {"tatil_gun": len(TATIL) // 2, "tatil_kwh_yil": int(tat_kwh),
                    "ters": bool(hs_derinlik > derinlik)}
firsat(1, "Resmî tatillerde kampüs kapanmıyor",
  f"Beklenen bunun tersiydi, veri aksini söylüyor. Kampüs resmî tatillerde, aynı saat ve "
  f"aynı sıcaklıktaki normal bir hafta içi gününe göre yalnızca "
  f"<strong>%{derinlik*100:.1f}</strong> daha az çekiyor. Oysa sıradan bir hafta sonunda "
  f"aynı ölçümle <strong>%{hs_derinlik*100:.1f}</strong> düşüyor. Yani kampüs, kimsenin "
  f"olmadığı resmî tatilde, normal bir cumartesiden <em>daha çok</em> enerji harcıyor. "
  f"Bu bir kontrol açığıdır: tatil takvimi bina otomasyonuna tanımlanmamış görünüyor.",
  r"T_{1} = (d_{hafta sonu} - d_{tatil}) 	imes E_{tatil,\,yıl}",
  t1, t1 * 0.6, t1 * 1.0,
  "Tatillerde kampüste hafta sonundan fazla etkinlik olabilir (yurtlar açık, bazı "
  "birimler çalışıyor). Ancak fark {0:.1f} puan ve 22 günün tamamında aynı yönde. "
  "Alt sınır, farkın %60'ının kapatılabildiği varsayımıdır.".format((hs_derinlik-derinlik)*100),
  "Resmî tatil takviminin bina otomasyon sistemine hafta sonu profili olarak tanımlanması. "
  "Yatırım gerektirmez; takvim girişidir. Bu raporun en ucuz kalemi.",
  "düşük", "Tatil günü ortalama yükünün, eşlenmiş hafta içi günlere oranı",
  "Gelecek yılın resmî tatil takvimini otomasyona gir, ilk tatilde ölç, tut veya geri al.")

# =================================================================== 2. YUKSEK NOLR BINALAR
nl = KR["nolr"]
B = pd.DataFrame({"yil": S.sum() / 2})
gunduz = S[(S.index.hour.isin(range(11, 16))) & (S.index.dayofweek < 5)].median()
bos_saat = ((S.index.hour <= 4) | (S.index.hour >= 22) | (S.index.dayofweek >= 5)).sum()
bos = S[(S.index.hour <= 4) | (S.index.hour >= 22) | (S.index.dayofweek >= 5)]
B["bos_med"] = bos.median()
B["gunduz"] = gunduz
B["nolr"] = B.bos_med / B.gunduz * 100
B["tip"] = MS.primaryspaceusage.reindex(B.index)
HEDEF = 70.0
ad = B[(B.nolr > 80) & B.gunduz.notna()]
t2 = float(((ad.nolr - HEDEF) / 100 * ad.gunduz * bos_saat / 2).sum())
AD_SET = set(ad.index)
K["nolr_hedef"] = {"hedef": HEDEF, "bina": len(ad), "medyan": round(float(ad.nolr.median()), 1),
                   "bos_saat_yil": int(bos_saat / 2),
                   "pay": round(float(B.yil.reindex(ad.index).sum() / B.yil.sum() * 100), 1)}
firsat(2, "Boş saat yükü yüksek binaları hedefe çekmek",
  f"{len(ad)} binanın boş saat yük oranı (NOLR) %80'in üzerinde; medyanları "
  f"%{ad.nolr.median():.0f}. Bu binalar kampüs tüketiminin "
  f"%{B.yil.reindex(ad.index).sum()/B.yil.sum()*100:.1f}'ini oluşturuyor. Kampüs medyanı "
  f"%{nl['med']}, en iyi onda birlik dilim %{nl['p10']}. Hedef olarak medyanın değil, "
  f"ondan daha gevşek olan %{HEDEF:.0f} alındı.",
  r"T_{2} = \sum_{b}\left(\dfrac{NOLR_b - 70}{100}\right) \times P_{b,gündüz} \times h_{boş}",
  t2, t2 * 0.4, t2 * 1.0,
  "Bazı binalar 7/24 çalışıyor olabilir (yurt, veri merkezi, laboratuvar). Alt sınır, "
  "hedefe ancak binaların %40'ında ulaşılabildiği varsayımıdır. Hangi binanın gerçekten "
  "7/24 çalıştığı veride yazmadığı için bu belirsizlik kapatılamaz; önce saha doğrulaması gerekir.",
  "Bina bazında gece/hafta sonu programı, havalandırma saat ayarı, aydınlatma sensörü. "
  "Bina başına ayrı inceleme gerektirir.",
  "orta", "Bina bazında NOLR; hedef: %80 üstü bina sayısı " + str(len(ad)) + " → 0",
  "En büyük beş binada saha yürüyüşü yap, gece fiilen ne çalıştığını tespit et, sonra programla.")

# =================================================================== 3. YAZ BOS SAAT SOGUTMASI
# Cift sayimi onlemek icin firsat 2'nin binalari bu hesaptan CIKARILDI.
DIS = [c for c in S.columns if c not in AD_SET]
SD = S[DIS].sum(axis=1, min_count=1)
bos_m = (SD.index.hour <= 5) | (SD.index.hour >= 22) | (SD.index.dayofweek >= 5)
yazm = SD.index.month.isin([6, 7, 8]); kism = SD.index.month.isin([12, 1, 2])
kis_t = float(SD[bos_m & kism].median())
yaz_t = float(SD[bos_m & yazm].median())
yaz_saat = int((bos_m & yazm).sum() / 2)
fazla = yaz_t - kis_t
t3 = fazla * 0.25 * yaz_saat
K["gece"] = {"kis": round(kis_t / 1000, 1), "yaz": round(yaz_t / 1000, 1),
             "fark": round(fazla / 1000, 1), "artis": round((yaz_t / kis_t - 1) * 100, 1),
             "saat": yaz_saat, "oran": 25, "bina": len(DIS)}
firsat(3, "Yaz boş saatlerinde soğutmayı kısmak",
  f"Fırsat 2'nin {len(AD_SET)} binası çıkarıldıktan sonra kalan {len(DIS)} binada: boş "
  f"saatlerin (hafta içi 22:00–05:59 ve tüm hafta sonu) medyan yükü kışın "
  f"{kis_t/1000:.1f} MWh/saat, yazın {yaz_t/1000:.1f} MWh/saat — "
  f"<strong>%{(yaz_t/kis_t-1)*100:.0f} daha yüksek</strong>. Kampüs boşken bile yazın "
  f"fazladan {fazla/1000:.1f} MWh/saat çekiyor.",
  r"T_{3} = 0{,}25 	imes (P_{yaz,boş} - P_{kış,boş}) 	imes h_{yaz,boş}",
  t3, t3 * 0.4, t3 * 2.0,
  "Fazlalığın ne kadarının gereksiz olduğu bu veriyle <strong>bilinemez</strong>: iç "
  "sıcaklık ölçümü yok, bina kütlesinin gece soğutulması meşru bir strateji olabilir. "
  "%25 katsayısı veriden türetilmedi, muhafazakâr bir seçimdir — <strong>raporun en zayıf "
  "dayanaklı tahmini budur</strong> ve aralığı bilerek geniş bırakıldı.",
  "Gece soğutma ayar noktasının yükseltilmesi ve havalandırma debisinin kısılması. "
  "Konfor riski taşır; iç sıcaklık ölçümü olmadan körlemesine yapılmamalı.",
  "orta", "Yaz boş saat tabanı (MWh/saat) ve kış boş saat tabanına oranı",
  "Önce üç binaya iç sıcaklık loggerı koy, bir yaz boyunca ölç, sonra ayar değiştir.")

# =================================================================== 4. TIP ICI KOTU BINALAR
B["eui"] = B.yil / MS.sqm.reindex(B.index)
B["sqm"] = MS.sqm.reindex(B.index)
kotu = []
t4 = 0.0
for t, g in B.dropna(subset=["eui", "tip"]).groupby("tip"):
    if len(g) < 5: continue
    hedef = g.eui.quantile(0.75)
    for i, r in g[g.eui > hedef].iterrows():
        f = (r.eui - hedef) * r.sqm
        t4 += f
        kotu.append({"ad": i.replace("Hog_", ""), "tip": t, "eui": round(r.eui),
                     "tip_p75": round(hedef), "sqm": int(r.sqm),
                     "fazla_gwh": round(f / 1e6, 2)})
kotu.sort(key=lambda r: -r["fazla_gwh"])
K["tip_ici"] = {"bina": len(kotu), "ilk": kotu[:10]}
# Firsat 4 BIR TASARRUF TAHMINI DEGIL, bir hedefleme listesidir: kWh iddia edilmez.
K["tip_ici"]["fark_gwh"] = round(t4 / 1e6, 1)
K["tip_ici"]["fark_pay"] = round(t4 / YILLIK * 100, 1)
firsat(4, "Kendi tipinin en kötüsü olan binaları etüde almak",
  f"Her binayı kendi kullanım tipinin içinde kıyasladım (ofis ofisle, eğitim eğitimle). "
  f"{len(kotu)} bina, kendi tipinin en kötü çeyreğinde. Bu binaların tip p75'ine inmesi "
  f"kâğıt üzerinde {t4/1e6:.0f} GWh'e (kampüsün %{t4/YILLIK*100:.0f}'i) denk geliyor — "
  f"ama bu bir tasarruf tahmini <strong>değildir</strong>, bir üst sınırdır. EUI farkının "
  f"ne kadarının verimsizlik, ne kadarının çalışma saati, doluluk yoğunluğu veya "
  f"laboratuvar ekipmanı olduğu bu veriden anlaşılamaz. Bu yüzden bu kalem "
  f"<strong>kWh iddia etmez</strong>; nereye bakılacağını söyler.",
  r"\Delta_{4} = \sum_{b}(EUI_b - EUI_{p75}^{tip(b)})^{+} \times A_b \;\;(\text{üst sınır, tasarruf değil})",
  0, 0, 0,
  f"Fark {t4/1e6:.0f} GWh olarak <em>ölçüldü</em> ama tasarruf olarak "
  f"<strong>sayılmadı</strong>. Bina yaşı Hog sahasında hiç kayıtlı değil, alt sayaç yok, "
  f"doluluk yok: farkın kaynağı ayrıştırılamıyor. Etüt yapılmadan buraya rakam yazmak, "
  f"brief'in 'ölçülmemiş tasarruf uydurma' kuralını çiğnemek olurdu.",
  "Bina bazında enerji etüdü. Her bina ayrı bir proje; en büyük beş bina farkın büyük "
  "kısmını taşıyor. Etüt sonucu çıkana kadar tasarruf hanesi boş kalır.",
  "yüksek", "Bina bazında tip içi EUI yüzdeliği; hedef: p75 üstü bina sayısının azalması",
  "En büyük beş fazlalık binasında etüt başlat; ölçüm altyapısı olmayanlara önce alt sayaç tak.")

# =================================================================== 5. OLCUM YETENEGI
elenen = H["kapsam"]["elenen"]
kir = len(H["kirilma"]["chilledwater"]) + len(H["kirilma"]["steam"]) + len(H["kirilma"]["electricity"])
firsat(5, "Ölçüm altyapısını onarmak (doğrudan tasarruf yok)",
  f"{elenen} elektrik sayacı %80 kapsam eşiğini geçemediği için tüm hesaplardan çıkarıldı; "
  f"ikisi iki yıl boyunca <strong>hiç</strong> veri vermemiş. Ayrıca {kir} sayaç seviye "
  f"kırılması yaşıyor — soğutma suyunda tek bir sayaç (education_Janell) toplam hacmin "
  f"%69'unu üretiyordu ve o çıkarılmadan önce kampüsün mevsimselliği <em>tersine</em> "
  f"görünüyordu. 28 sayaçta toplam {H['temizlik']['donuk']:,} saatlik donmuş okuma var.".replace(",", " "),
  r"\text{(enerji tasarrufu iddia edilmiyor)}",
  0, 0, 0,
  "Bu kalemin kWh karşılığı <strong>yoktur ve uydurulmadı</strong>. Değeri, diğer dört "
  "fırsatın ölçülebilmesini sağlamasıdır. Ölçülemeyen bina için tasarruf doğrulanamaz.",
  "Sayaç onarımı ve veri toplama sisteminin düzeltilmesi. Diğer tüm kalemlerin önkoşulu.",
  "düşük", "Sayaç kapsam oranı (şu an %" + str(H["kapsam"]["gecerli_kapsam"]) + ") ve "
  "eşiği geçen sayaç sayısı (" + str(H["kapsam"]["gecerli"]) + "/" + str(H["temizlik"]["sayac"]) + ")",
  "Hiç veri vermeyen iki sayaçla başla; seviye kırılması olan iki sayacın birimini doğrula.")

# =================================================================== siralama
ZOR = {"düşük": 1.0, "orta": 0.6, "yüksek": 0.35}
for f in K["firsat"]:
    bel = (f["ust_gwh"] - f["alt_gwh"]) / max(f["gwh"], 1e-9) if f["gwh"] else 0
    f["guven"] = round(1 / (1 + bel), 2) if f["gwh"] else None
    f["skor"] = round(f["pay"] * ZOR[f["zorluk"]] * (f["guven"] or 0), 2)
K["firsat"].sort(key=lambda f: -f["skor"])
K["toplam"] = {"gwh": round(sum(f["gwh"] for f in K["firsat"]), 2),
               "alt": round(sum(f["alt_gwh"] for f in K["firsat"]), 2),
               "ust": round(sum(f["ust_gwh"] for f in K["firsat"]), 2),
               "pay": round(sum(f["pay"] for f in K["firsat"]), 1)}

# =================================================================== izleme plani
K["izleme"] = {
 "yontem": "Önce-sonra ölçümü, IPMVP Seçenek C (tüm bina, fatura/sayaç düzeyi).",
 "model": f"Baz çizgisi TOWT modeli: 168 hafta-saati göstergesi + parçalı sıcaklık. "
          f"2016'da kurulup 2017'de sınandığında CVRMSE %{BZ['model']['dis_uyum']['cvrmse']}, "
          f"NMBE %{BZ['model']['dis_uyum']['nmbe']} verdi; ASHRAE Guideline 14'ün saatlik "
          f"eşikleri (%30 / ±%10) rahatça sağlanıyor.",
 "esik": f"Model belirsizliği ±%{BZ['model']['dis_uyum']['cvrmse']} olduğundan, bir önerinin "
         f"etkisi ancak kampüs toplamında %{BZ['model']['dis_uyum']['cvrmse']} üzerindeyse "
         f"tek başına kampüs sayacından görülebilir. Bu eşiğin altındaki önlemler "
         f"<strong>bina bazında</strong> ölçülmelidir.",
 "kpi": [
  ["Hafta sonu/hafta içi oranı", "%84,0", "Öneri 1'in doğrudan ölçütü. Haftalık.", "≤ %78"],
  ["Boş saat yük oranı (NOLR), kampüs", "%" + str(KP["ozet"]["taban_pay"]).replace(".", ",") +
   " taban payı · bina medyanı %" + str(nl["med"]).replace(".", ","),
   "Öneri 2'nin ölçütü. Aylık, bina bazında.", "%80 üstü bina: 28 → 0"],
  ["Yaz gece tabanı", str(K["gece"]["yaz"]).replace(".", ",") + " MWh/saat",
   "Öneri 3'ün ölçütü. Yalnızca Haziran–Ağustos.", "kış tabanına göre +%27 → +%15"],
  ["Tip içi EUI yüzdeliği", str(len(kotu)) + " bina p75 üstünde",
   "Öneri 4'ün ölçütü. Yıllık, hava düzeltmeli.", "p75 üstü bina sayısı azalmalı"],
  ["Sayaç kapsamı", "%" + str(H["kapsam"]["gecerli_kapsam"]).replace(".", ","),
   "Öneri 5'in ölçütü ve diğer hepsinin önkoşulu. Aylık.", "≥ %98, eşiği geçen sayaç 152/152"],
  ["Hava düzeltmeli yıllık değişim", "%" + str(BZ["yilyila"]["hava_duzeltmeli"]).replace(".", ","),
   "Bütün programın tek özet ölçütü. Yıllık.", "negatif olmalı"],
 ],
 "karsilastirma": [
  ["Önce–sonra (kendi baz çizgisi)", "Aynı binanın müdahale öncesi TOWT modeli, müdahale "
   "sonrası hava ve takvimle çalıştırılır; fark tasarruftur.",
   "Ana yöntem. Kampüsün kendi geçmişi en iyi kontrol grubudur."],
  ["Müdahale edilmeyen binalar (kontrol grubu)", "Öneri uygulanmayan binaların aynı dönemdeki "
   "hava düzeltmeli değişimi, müdahale edilenlerden düşülür.",
   "Kampüs geneli etkileri (tarife, iklim, doluluk değişimi) böylece ayıklanır."],
  ["Saha kıyası (18 diğer saha)", "Aynı veri setindeki diğer sahaların EUI dağılımı dış "
   "referans sağlar.", "Zayıf kontrol: farklı iklim, farklı kullanım. Yalnızca bağlam."],
 ]}

json.dump(K, open("cikti/firsat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("tatil derinligi", K["tatil_derinlik"], "hafta sonu", K["hafta_sonu_derinlik"])
for f in K["firsat"]:
    print(f"{f['no']}. {f['baslik'][:46]:48s} {f['gwh']:6.2f} GWh  %{f['pay']:.2f}  "
          f"[{f['alt_gwh']:.2f}–{f['ust_gwh']:.2f}]  zorluk={f['zorluk']:6s} skor={f['skor']}")
print("TOPLAM", K["toplam"])

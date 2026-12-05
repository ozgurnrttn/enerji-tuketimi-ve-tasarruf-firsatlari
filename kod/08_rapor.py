# -*- coding: utf-8 -*-
"""rapor.html uretimi.  python -P kod/08_rapor.py"""
import json, sys, pathlib
sys.path.insert(0, "kod")
from _mat import cevir

OUT = pathlib.Path("cikti")
HZ = json.load(open(OUT / "hazirlik.json", encoding="utf-8"))
KP = json.load(open(OUT / "kpi.json", encoding="utf-8"))
KR = json.load(open(OUT / "kirilim.json", encoding="utf-8"))
BZ = json.load(open(OUT / "baz.json", encoding="utf-8"))
FR = json.load(open(OUT / "firsat.json", encoding="utf-8"))
G = json.load(open(OUT / "grafik.json", encoding="utf-8"))
CSS = open("kod/stil.css", encoding="utf-8").read()


def tr(x, ond=0):
    return f"{x:,.{ond}f}".replace(",", " ").replace(".", ",")


def yuzde(x, ond=1):
    return "%" + tr(x, ond)


def F(s, blok=True):
    return f'<span class="formul{"" if blok else " satirici"}">{cevir(s)}</span>'


O = KP["ozet"]; C = HZ["calisma"]; T = HZ["temizlik"]
F2 = [f for f in FR["firsat"] if f["no"] == 2][0]
F3 = [f for f in FR["firsat"] if f["no"] == 3][0]
B = []


def w(s):
    B.append(s)


def tablo(bas, satir, sinif=""):
    h = "".join(f"<th>{x}</th>" for x in bas)
    g = "".join("<tr>" + "".join(f"<td{c[1]}>{c[0]}</td>" if isinstance(c, tuple)
                                 else f"<td>{c}</td>" for c in r) + "</tr>" for r in satir)
    return (f'<div class="tablo"><table class="{sinif}"><thead><tr>{h}</tr></thead>'
            f'<tbody>{g}</tbody></table></div>')


def figur(anah, not_):
    return f'<figure>{G[anah]}<figcaption class="not">{not_}</figcaption></figure>'


BOLUM = [
    ("ozet", "Yönetici özeti"), ("kaynak", "Veri kaynağı ve kapsam"),
    ("temizlik", "Temizlik ve veri kalitesi"), ("sozluk", "Veri sözlüğü"),
    ("kpi", "KPI tanımları ve formülleri"), ("zaman", "Zamana göre tüketim"),
    ("hava", "Hava koşulları ve tüketim"), ("bina", "Bina ve kullanım tipi kırılımı"),
    ("baz", "Baz çizgisi modeli"), ("anomali", "Olağandışı dönemler"),
    ("firsat", "Tasarruf fırsatları"), ("izleme", "İzleme ve karşılaştırma planı"),
    ("sinir", "Sınırlamalar"),
]

# ============================================================ KAPAK
w(f'''<header class="kapak"><div class="sar">
<span class="etiket">Enerji analitiği ve verimlilik · vaka çalışması</span>
<h1>Enerji Tüketimi ve<br><span>Tasarruf Fırsatları</span></h1>
<p class="ozet-cumle">Bir üniversite kampüsünün sayaçlı {HZ["kapsam"]["gecerli"]} binasında iki
yıl boyunca saatlik kaydedilen {tr(T["temiz_olcum"])} elektrik ölçümü. Rapor üç soruyu kovalıyor: enerji
<em>ne zaman</em> harcanıyor, bunun ne kadarı havayla ve çalışma saatiyle <em>açıklanıyor</em>,
geriye kalan ne kadarı <em>ölçülebilir</em> bir tasarruf fırsatı. Tasarruf büyüklükleri
kampüsün kendi verisinden çıkarıldı; veride enerji fiyatı olmadığı için hiçbir yerde para
tutarı yok.</p>
<dl class="kunye">
<div><dt>Veri dönemi</dt><dd>01.01.2016 – 31.12.2017<small>2 yıl · 17 544 saat · kesintisiz</small></dd></div>
<div><dt>Veri kaynağı</dt><dd><a href="https://github.com/buds-lab/building-data-genome-project-2">Building Data Genome Project 2</a>
<small>Miller ve ark., <em>Sci Data</em> 7, 368 (2020) · CC BY-SA 4.0</small></dd></div>
<div><dt>Analiz birimi</dt><dd>Tek kampüs (&ldquo;Hog&rdquo;)<small>{HZ["saha"]["bina"]} bina · {tr(HZ["kapsam"]["gecerli_sqm"])} m² · {HZ["saha"]["tz"]}</small></dd></div>
<div><dt>Kapsam</dt><dd>{HZ["kapsam"]["gecerli"]} elektrik sayacı<small>ölçüm kapsamı {yuzde(HZ["kapsam"]["gecerli_kapsam"])} · soğutma suyu ve buhar yalnızca şekil olarak</small></dd></div>
</dl></div></header>''')

w('<main class="sar">')
w('<nav class="toc"><h2>İçindekiler</h2><ol>' +
  "".join(f'<li><a href="#{a}">{b}</a></li>' for a, b in BOLUM) + '</ol></nav>')

# ============================================================ 1 OZET
w(f'''<h2 id="ozet">1 · Yönetici özeti</h2>
<p>Kampüs yılda {tr(O["gwh_2016"], 1)} GWh elektrik tüketiyor; alan başına
{tr(O["eui"], 1)} kWh/m². Bu, aynı veri setindeki {KR["kiyas_ozet"]["saha"]} sahanın
{KR["kiyas_ozet"]["hog_sira"]}. sırası ve medyanın ({tr(KR["kiyas_ozet"]["medyan_eui"], 1)})
üzerinde. Ama raporun asıl bulgusu toplam değil, <strong>tüketimin zaman içindeki
şekli</strong>.</p>

<div class="kpi">
<div><div class="d">{tr(O["taban_pay"], 1)}%</div><div class="e">Yıllık tüketimin, kampüs
boşken de akan taban yükten gelen payı</div></div>
<div><div class="d c2">{tr(KR["nolr"]["med"], 1)}%</div><div class="e">Bina medyanı boş saat
yük oranı (NOLR). İyi işletilen binada %40–50 beklenir</div></div>
<div><div class="d c3">{tr(BZ["yilyila"]["hava_duzeltmeli"], 1)}%</div><div class="e">Hava
düzeltmeli yıllık değişim. Ham değişim {tr(BZ["yilyila"]["ham_degisim"], 1)}%'di</div></div>
<div><div class="d cw">{tr(FR["toplam"]["gwh"], 1)} GWh</div><div class="e">Sayısallaştırılabilen
yıllık tasarruf ({tr(FR["toplam"]["alt"], 1)}–{tr(FR["toplam"]["ust"], 1)} GWh)</div></div>
</div>

<h3>Altı bulgu</h3>
<ul>
<li><strong>Kampüs hiç kapanmıyor.</strong> Yıllık tüketimin {yuzde(O["taban_pay"], 1)}'i,
binalar boşken de akan taban yükten geliyor. Hafta içi gece tabanı {tr(C["gece_taban"], 1)}
MWh/saat, gündüz platosu yalnızca {tr(C["gunduz_plato"], 1)} MWh/saat — tepe/taban oranı
<strong>{tr(C["tepe_gece"], 2)}</strong>. Kampüsün yük eğrisi neredeyse düz.</li>

<li><strong>2017'deki iyileşme gerçek değil, hava.</strong> Ham tüketim
{tr(BZ["yilyila"]["ham_degisim"], 1)}% düştü. Ama 2017 daha serin geçti (soğutma derece-saati
{tr(BZ["yilyila"]["cdh_2016"])} → {tr(BZ["yilyila"]["cdh_2017"])}). Hava ve takvim
düzeltildiğinde değişim <strong>{tr(BZ["yilyila"]["hava_duzeltmeli"], 1)}%</strong> — yani
kampüsün performansı <em>hiç iyileşmemiş</em>.</li>

<li><strong>En büyük &ldquo;anomaliler&rdquo; arıza değil, resmî tatil.</strong>
{BZ["donem"]["sayi"]} olağandışı dönemin {BZ["donem"]["tatil_aciklanan"]}'sı ABD resmî
tatillerine denk geliyor ve <em>hepsi</em> düşük yönlü. Modelin tatil takvimi yok; bilmediği
şeyi anomali sanıyor. Rapor bu yüzden bunlara arıza demiyor.</li>

<li><strong>Tatilde kampüs, cumartesiden daha çok harcıyor.</strong> Aynı saat ve aynı
sıcaklıktaki normal bir hafta içi gününe göre kampüs resmî tatilde yalnızca
{yuzde(FR["tatil_derinlik"]["medyan"], 1)} düşüyor; sıradan bir hafta sonunda
{yuzde(FR["hafta_sonu_derinlik"], 1)}. Bu, tatil takviminin bina otomasyonuna
tanımlanmadığını düşündürüyor.</li>

<li><strong>İki bozuk sayaç, kampüsün mevsimselliğini tersine çevirmişti.</strong> Soğutma
suyu dosyasında tek bir sayaç (<code>education_Janell</code>) toplam hacmin %69'unu
üretiyordu; Kasım'da medyanı 660 kat sıçrıyor. O ve buhardaki eşi çıkarılmadan önce soğutma
suyu Kasım'da, buhar Nisan'da zirve yapıyordu. Çıkarıldıktan sonra sıcaklık korelasyonu
soğutmada {tr(HZ["yakit"]["chilledwater"]["sic_kor_once"], 3)} →
<strong>{tr(HZ["yakit"]["chilledwater"]["sic_kor"], 3)}</strong>, buharda
{tr(HZ["yakit"]["steam"]["sic_kor_once"], 3)} →
<strong>{tr(HZ["yakit"]["steam"]["sic_kor"], 3)}</strong>.</li>

<li><strong>En büyük fırsat tek tek binalarda değil, boş saatlerde.</strong>
{KR["nolr"]["yuksek"]} binanın boş saat yük oranı %80'in üzerinde ve bunlar kampüs
tüketiminin {yuzde(KR["nolr"]["yuksek_pay"], 1)}'ini oluşturuyor. Hedefi kampüs medyanına
değil, ondan gevşek olan %70'e koyduğumda bile yılda {tr(F2["gwh"], 1)} GWh çıkıyor.</li>
</ul>

<div class="kutu dikkat"><span class="bas">Bu rapor neyi yapmıyor</span>
<p>Veride <strong>enerji fiyatı yok</strong>: hiçbir yerde ₺ veya $ tutarı verilmiyor, geri
dönüş süresi hesaplanmıyor. <strong>Alt sayaç yok</strong>: bir binanın yükünün aydınlatmadan
mı havalandırmadan mı geldiği bilinemiyor. <strong>Çalışma takvimi yok</strong>: mesai
saatleri tüketimin kendisinden türetildi. <strong>İç sıcaklık yok</strong>: bir tasarrufun
verimlilikten mi konfordan feragatten mi geleceği ayırt edilemiyor. Beş tasarruf kaleminin
ikisi bilerek kWh rakamı vermiyor — ölçülmemiş tasarruf uydurmamak için.</p></div>''')

# ============================================================ 2 KAYNAK
w(f'''<h2 id="kaynak">2 · Veri kaynağı ve kapsam</h2>
<p><strong>Building Data Genome Project 2 (BDG2)</strong>, 19 sahadaki 1 636 binadan 3 053
enerji sayacının 2016–2017 saatlik ölçümlerini içeriyor: yaklaşık 53,6 milyon ölçüm. Yanında
iki tamamlayıcı dosya var ve projeyi bu veriyle yapılabilir kılan şey bunlar: bina metaverisi
(alan, kullanım tipi, saat dilimi) ve saha bazında saatlik hava verisi.</p>

{tablo(["", "Değer"], [
    ["Yayımlayan", "Building Data Genome Project 2 · <a href='https://github.com/buds-lab/building-data-genome-project-2'>github.com/buds-lab</a>"],
    ["Künye", "Miller, C., Kathirgamanathan, A., Picchetti, B. ve ark., <em>Scientific Data</em> 7, 368 (2020) · DOI 10.1038/s41597-020-00712-x"],
    ["Lisans", "Creative Commons <strong>Attribution-ShareAlike 4.0</strong> — serbest kullanım, atıf ve aynı lisansla paylaşım şartıyla"],
    ["Kullanılan dosyalar", "<code>electricity_cleaned.csv</code> (175 MB), <code>chilledwater_cleaned.csv</code>, <code>steam_cleaned.csv</code>, <code>weather.csv</code>, <code>metadata.csv</code>"],
    ["Ham veri", "Bu raporda <strong>yeniden yayımlanmıyor</strong>. Yalnızca toplulaştırılmış sonuçlar var; tek bir ham satır bile yok."],
])}

<h3>Neden tek bir kampüs</h3>
<p>Brief &ldquo;bir bina veya işletme&rdquo; istiyor. 19 sahanın hepsini dört ölçütle taradım:
ölçüm kapsamı, çalışma saati örüntüsünün belirginliği (tepe/gece oranı), hafta sonu düşüşü ve
ek yakıt sayısı. <strong>Hog</strong> kampüsü seçildi: {HZ["saha"]["bina"]} bina,
{yuzde(HZ["kapsam"]["gecerli_kapsam"])} kapsam, tepe/gece {tr(C["tepe_gece"], 2)}, hafta sonu
oranı {yuzde(C["hafta_sonu_orani"], 1)}, ayrıca soğutma suyu ve buhar sayaçları var.</p>
<div class="kutu"><span class="bas">Elenen aday</span>
<p>İlk aday <strong>Eagle</strong> kampüsüydü (98 bina, dört yakıt tipi). Elektriği neredeyse
tamamen dış sıcaklığı izliyor; <em>ofis</em> binalarında bile çalışma saati basamağı yok
(tepe/gece {tr(HZ["secim"]["elenen_ornek"]["tepe_gece"], 2)}, sabah rampası
{tr(HZ["secim"]["elenen_ornek"]["sabah_rampa"], 2)}). Brief'in çalışma takvimi ve mesai dışı
analizi orada kurulamadığı için vazgeçildi. Eagle raporda yalnızca kıyas sahalarından biri
olarak görünüyor.</p></div>

{figur("kiyas", "Sahalar farklı iklimde ve farklı kullanım karışımına sahip; bu bir performans "
       "sıralaması değil, Hog'un nereye düştüğünü gösteren bağlamdır. Kıyas için tüm sahalarda "
       "aynı hafif kapsam filtresi kullanıldı, bu yüzden Hog'un buradaki değeri raporun geri "
       "kalanındaki tam temizlenmiş değerden binde birkaç farklı.")}''')

# ============================================================ 3 TEMIZLIK
dst = HZ["dst"]
w(f'''<h2 id="temizlik">3 · Temizlik ve veri kalitesi</h2>
<p>Brief altı kontrol istiyor: saat dilimi, eksik ölçüm, sayaç değişimi, sıfır ve negatif
değerler, yaz/kış saati. Hepsi çalıştırıldı; ikisi gerçek sorun çıkardı.</p>

<h3>Saat dilimi ve yaz saati</h3>
<p>Zaman damgası {tr(dst["damga_sayisi"])} saatlik <strong>kesintisiz ve benzersiz</strong> bir
dizi: ne ilkbaharda eksik saat var, ne sonbaharda tekrar eden saat. Oysa saha
{HZ["saha"]["tz"]} diliminde, yani yaz saati uygulayan bir bölgede. Demek ki kaynak, geçişleri
damgaya yansıtmamış.</p>
<p>Damganın yerel saati mi yoksa sabit standart saati mi izlediğini <em>ölçerek</em> test
ettim: eğer sabit standart saat olsaydı, saat ileri alındığında binanın sabah rampası damgada
bir saat erkene kayardı. Haftalık rampa orta noktasını yıl boyunca hesaplayıp dört geçişin
etrafına baktım.</p>
{tablo(["Geçiş", "Önceki 4 hafta", "Sonraki 4 hafta", "Kayma"],
       [[r["tarih"], f'{tr(r["once"], 2)}', f'{tr(r["sonra"], 2)}',
         (f'{tr(r["fark"], 2)} saat', ' class="kpi-d"')] for r in dst["gecis"]])}
<p>En büyük kayma <strong>{tr(dst["maks_kayma"], 2)} saat</strong>, yani beş dakika. Rampa
yerinde duruyor: damga yerel saati izliyor. Buna karşılık dizi kesintisiz olduğuna göre iki
geçiş saati kaynakta görünmez biçimde yamanmış. Pratik sonuç: 17 544 saatin en fazla ikisi
şüpheli ({yuzde(2 / 17544 * 100, 3)}) ve analiz bundan etkilenmiyor — ama bu veriyle saatlik
tarife analizi yapılacak olsaydı geçiş günleri ayrıca kontrol edilmeliydi.</p>

<h3>Sıfır, negatif ve donmuş okumalar</h3>
{figur("temizlik", f"Elektrikte sıfır ve negatif değer <strong>hiç yok</strong>. Çıkarılanların "
       f"tamamı donmuş sayaç ({tr(T['donuk'])} okuma, {T['donuk_sayac']} sayaçta ≥24 saat "
       f"birebir aynı değer) ve aşırı uç okuma ({tr(T['asiri_uc'])} okuma, kendi medyanının "
       f"20 katı üstü).")}
<p>Ayrıca {HZ["kapsam"]["elenen"]} sayaç %80 kapsam eşiğini geçemediği için yıllık toplam ve
EUI hesaplarından tamamen çıkarıldı; ikisi iki yıl boyunca <strong>hiç</strong> veri vermemiş.
Geriye {HZ["kapsam"]["gecerli"]} sayaç ve {tr(HZ["kapsam"]["gecerli_sqm"])} m² kalıyor.</p>

<h3>Sayaç değişimi ve seviye kırılması</h3>
<p>İki ayrı test çalıştırdım. İlki yıllar arası seviye kayması: {HZ["kayma"]["sayi"]} elektrik
sayacının 2016 ve 2017 medyanları arasında üç kattan fazla fark var; bunlar yıl-yıla
karşılaştırmadan çıkarıldı. İkincisi ve önemlisi, tek bir ayın medyanının sayacın kendi
medyanının 50 katını aşması.</p>
<div class="kutu uyari"><span class="bas">Raporun en kritik tek temizlik adımı</span>
<p>Soğutma suyu dosyasında <code>education_Janell</code> sayacı, kampüsün tüm soğutma suyu
hacminin <strong>%69'unu</strong> tek başına üretiyordu. Ocak–Ekim arası kusursuz mevsimsel
davranıyor (Ocak medyanı 237, Temmuz 9 925), sonra Kasım'da medyanı <strong>986 333</strong>'e
sıçrıyor — 660 kat. Buhar dosyasında da benzer tek bir sayaç var. Bu iki sayaç çıkarılmadan
önce kampüsün mevsimselliği <em>tersine</em> görünüyordu: soğutma suyu Kasım'da, buhar
Nisan'da zirve yapıyordu.</p></div>
{figur("yakit", "Her iki yakıttan tek bir sayaç çıkarıldıktan sonra eğriler fiziğe oturuyor: "
       "soğutma suyu Temmuz'da, buhar Aralık–Ocak'ta zirve yapıyor. 184 sayacın ikisi, bütün "
       "kampüsün mevsimsel resmini ters çeviriyordu.")}

<div class="kutu"><span class="bas">Birim kararı</span>
<p>Elektriğin yıllık yoğunluğu {tr(O["eui"], 1)} kWh/m² — bir kampüs için makul. Soğutma suyu
ve sıcak su ise m² başına yüz binlerce &ldquo;birim&rdquo; veriyor; bunlar kWh olamaz. Bu
yüzden <strong>tüm mutlak KPI'lar yalnızca elektrik üzerinden</strong> hesaplandı. Soğutma
suyu ve buhar hiçbir yerde toplanmadı, yalnızca kendi ortalamasına normalize edilmiş
<em>şekil</em> olarak kullanıldı.</p></div>''')

# ============================================================ 4 SOZLUK
w('<h2 id="sozluk">4 · Veri sözlüğü</h2>')
w(tablo(["Alan", "Rapordaki ad", "Tip", "Açıklama", "Kapsam"],
        [[f"<code>{r[0]}</code>" if not r[0].startswith("<") else r[0],
          f"<strong>{r[1]}</strong>", r[2], r[3], (r[4], ' class="kpi-d"')]
         for r in HZ["sozluk"]]))
w('<h3>Veride olmayanlar</h3><p>Bir veri sözlüğünün en işe yarar yarısı, hangi alanın '
  '<em>bulunmadığını</em> söyleyen yarısıdır. Aşağıdakilerin her biri, raporun bir şeyi '
  'yapamamasının sebebi.</p>')
w(tablo(["Eksik alan", "Analize etkisi"],
        [[f"<strong>{r[0]}</strong>", r[1]] for r in HZ["sozluk_yok"]]))

# ============================================================ 5 KPI
w('<h2 id="kpi">5 · KPI tanımları ve formülleri</h2>'
  '<p>Her KPI formülüyle birlikte veriliyor, çünkü enerji analitiğinde aynı isim farklı '
  'paydalarla farklı sayılar üretir. &ldquo;Taban yük payı&rdquo;nın hangi saatlerden '
  'hesaplandığı, sayının kendisi kadar önemli.</p>')
GRUP = {"hacim": "Hacim", "yogunluk": "Yoğunluk ve yük şekli", "calisma": "Çalışma örüntüsü",
        "hava": "Hava duyarlılığı", "bina": "Bina dağılımı"}
for g, ad in GRUP.items():
    sat = [[f"<strong>{k['ad']}</strong>", F(k["formul"], False),
            (f"{tr(k['deger'], 1) if isinstance(k['deger'], float) else k['deger']} "
             f"<small>{k['birim']}</small>", ' class="v"'), k["not"]]
           for k in KP["liste"] if k["grup"] == g]
    w(f"<h3>{ad}</h3>" + tablo(["KPI", "Formül", "Değer", "Not"], sat, "kpi-tablo"))
w('<h3>Ölçülemeyenler</h3><p>Bu altı KPI bu veriyle hesaplanamaz. Formülleri, neyin eksik '
  'olduğunu göstermek için yazıldı.</p>')
w(tablo(["KPI", "Formül", "Neden hesaplanamıyor"],
        [[f"<strong>{r[0]}</strong>", F(r[1], False), r[2]] for r in KP["olcelemez"]]))

# ============================================================ 6 ZAMAN
w(f'''<h2 id="zaman">6 · Zamana göre tüketim</h2>
{figur("ay", f"2016'da {tr(O['gwh_2016'], 1)} GWh, 2017'de {tr(O['gwh_2017'], 1)} GWh. Yaz "
       f"aylarındaki tırmanış sıcaklığı birebir izliyor; kış aylarında tüketim düşmüyor, çünkü "
       f"ısıtma elektrikle değil buharla yapılıyor.")}
{figur("saat", f"Eğrinin dibi {tr(C['gece_taban'], 1)} MWh, tepesi {tr(C['gunduz_plato'], 1)} "
       f"MWh. Bir kampüsün gece yükünün gündüzün üçte ikisinden fazla olması olağan değil; "
       f"raporun tasarruf bölümü büyük ölçüde bu boşluğu konu ediyor.")}
<p>Çalışma saatleri veride yazmıyor, <strong>ölçümden türetildi</strong>: hafta içi medyan
profilin gece tabanı ile gündüz platosu arasındaki orta noktayı geçtiği aralık —
{C["baslangic"]:02d}:00 ile {C["bitis"]:02d}:59. Bu bir çıkarımdır; akademik takvim, tatil ve
vardiya kaydı olmadığı için doğrulanamıyor.</p>
{tablo(["Gün", "Günlük medyan", "Saatlik medyan", "Hafta içine oran", "Günün tepesi"],
       [[f"<strong>{r['gun']}</strong>", f"{tr(r['gunluk_mwh'], 1)} MWh",
         f"{tr(r['medyan_mwh'], 1)} MWh", (yuzde(r["hafta_ici_yuzde"], 1), ' class="kpi-d"'),
         f"{tr(r['tepe_mwh'], 1)} MWh"] for r in KR["gun"]])}
{figur("isi", "Haftanın 168 saatinin her biri ayrı bir hücre. Hafta içi gündüzler belirgin "
       "biçimde koyu, ama hafta sonu ve geceler de hiç açılmıyor — kampüs boşken bile yük "
       "akıyor.")}
{figur("mevsim", "Yazın gündüz tepesi artıyor, bu beklenen. Asıl dikkat çeken gece tabanının "
       "da birlikte yükselmesi: kampüs boşken bile yazın belirgin biçimde fazla çekiyor.")}''')

# ============================================================ 7 HAVA
kor = [k["deger"] for k in KP["liste"] if "korelasyon" in k["ad"]][0]
isi_d = [k["deger"] for k in KP["liste"] if k["ad"].startswith("Isıtma")][0]
w(f'''<h2 id="hava">7 · Hava koşulları ve tüketim</h2>
<p>Dış sıcaklık iki yılda {tr(HZ["hava"]["min"], 1)} °C ile {tr(HZ["hava"]["maks"], 1)} °C
arasında; ortalama {tr(HZ["hava"]["ort"], 1)} °C. Sıcaklık–yük korelasyonu {tr(kor, 3)}.</p>
{figur("sicaklik", f"Mesai içi ve mesai dışı yük, sıcaklık bandına göre ayrı ayrı. İki eğrinin "
       f"arasındaki dikey mesafe çalışma saatinin katkısı, eğrilerin eğimi havanın katkısı. "
       f"Mesai dışı yük en düşük {KR['donus']['band']} °C bandında "
       f"({tr(KR['donus']['mwh'], 1)} MWh) — bu kampüsün termal denge noktası.")}
<p>Dikkat edilmesi gereken bir asimetri var: soğuk tarafta eğri neredeyse düz, sıcak tarafta
dikleşiyor. Isıtma duyarlılığı <strong>negatif</strong> ({tr(isi_d, 0)} kWh/°C·saat): hava
soğudukça elektrik <em>azalıyor</em>. Yani kampüste kayda değer elektrikli ısıtma yok; ısıtma
buharla yapılıyor. Tasarruf araması bu yüzden ısıtmaya değil, soğutmaya ve taban yüke
odaklandı.</p>''')

# ============================================================ 8 BINA
w(f'''<h2 id="bina">8 · Bina ve kullanım tipi kırılımı</h2>
<p>{KR["bina_ozet"]["sayi"]} binanın EUI'si {KR["bina_ozet"]["eui_p10"]} ile
{KR["bina_ozet"]["eui_p90"]} kWh/m² arasında (p10–p90), medyan {KR["bina_ozet"]["eui_med"]}.
Açıklığın tamamı verimsizlik değil: kullanım tipi, çalışma saati ve ekipman yoğunluğu farkları
da burada.</p>
{figur("bina", f"En büyük {KR['bina_ozet']['ilk10_sayi']} bina kampüs tüketiminin "
       f"{yuzde(KR['bina_ozet']['ilk10_pay'], 1)}'ini taşıyor. Müdahale önceliklendirmesi bu "
       f"yüzden bina sayısına değil, tüketim payına göre yapıldı.")}
{figur("tip", "Aynı kampüste eğitim binalarının medyan EUI'si ofislerin yaklaşık iki katı. Bu "
       "tek başına bir verimsizlik göstergesi değil; laboratuvar ve derslik yoğunluğunun "
       "sonucu olabilir. Bu yüzden binalar daha sonra kendi tipleri <em>içinde</em> "
       "kıyaslandı.")}
{tablo(["Kullanım tipi", "Bina", "Alan", "Yıllık", "Pay", "Medyan EUI", "Medyan NOLR"],
       [[f"<strong>{r['tip']}</strong>", r["bina"], f"{tr(r['sqm'])} m²",
         f"{tr(r['gwh'], 1)} GWh", (yuzde(r["pay"], 1), ' class="kpi-d"'),
         f"{r['eui_med']} kWh/m²", yuzde(r["nolr_med"], 1)] for r in KR["tip"]])}
{figur("nolr", f"Boş saat yük oranı: binanın boşken çektiği medyan yükün, en dolu saatlerdeki "
       f"yüke oranı. Medyan {yuzde(KR['nolr']['med'], 1)}, en iyi onda birlik dilim "
       f"{yuzde(KR['nolr']['p10'], 1)}. Dağılımın sağ ucu, raporun en somut tasarruf "
       f"hedefi.")}''')

# ============================================================ 9 BAZ
m = BZ["model"]; yy = BZ["yilyila"]
w(f'''<h2 id="baz">9 · Baz çizgisi modeli</h2>
<p>Bir tasarrufun ölçülebilmesi için &ldquo;müdahale olmasaydı ne olurdu&rdquo; sorusunun
cevabı gerekir. Brief'in 10. maddesi tam olarak bunu istiyor: hava koşullarını <em>ve</em>
çalışma saatlerini dikkate alan bir karşılaştırma. Kullandığım model, enerji yönetiminde
standart olan <strong>TOWT</strong> (Time-Of-Week and Temperature):</p>
{F(r"E_t = \sum_{w=0}^{167} a_w \cdot 1[hafta\ saati_t = w] + \sum_j b_j^{mesai} f_j(T_t) + \sum_j b_j^{boş} f_j(T_t)")}
<p>168 hafta-saati göstergesi çalışma takvimini taşıyor (her hafta saati kendi katsayısını
alıyor), parçalı doğrusal sıcaklık terimi havayı. Sıcaklık terimi mesai içi ve mesai dışı için
<em>ayrı</em> tahmin ediliyor, çünkü boş bir binanın havaya tepkisi dolu bir binanınkinden
farklı. Model 2016'da kuruldu, <strong>2017'de hiç görmediği veriyle sınandı</strong>.</p>
{tablo(["Ölçüt", "2016 (kurulum)", "2017 (sınama)", "Eşik"],
       [["CVRMSE", yuzde(m["ic_uyum"]["cvrmse"], 1),
         (yuzde(m["dis_uyum"]["cvrmse"], 1), ' class="kpi-d"'), "≤ %30"],
        ["NMBE", yuzde(m["ic_uyum"]["nmbe"], 2),
         (yuzde(m["dis_uyum"]["nmbe"], 2), ' class="kpi-d"'), "±%10"],
        ["R²", tr(m["ic_uyum"]["r2"], 3), (tr(m["dis_uyum"]["r2"], 3), ' class="kpi-d"'), "—"],
        ["Ortalama mutlak hata", f"{tr(m['ic_uyum']['mae_mwh'], 2)} MWh/saat",
         (f"{tr(m['dis_uyum']['mae_mwh'], 2)} MWh/saat", ' class="kpi-d"'), "—"]])}
<p>Eşikler ASHRAE Guideline 14'ün saatlik modeller için verdiği değerler. Model ikisini de
rahatça sağlıyor.</p>
{figur("uyum", "Modelin değeri, iki bileşeninin ayrı ayrı yapabildiğinden fazlası. Takvim tek "
       "başına %14,7, sıcaklık tek başına %14,6 hata veriyor; birlikte %6,9. Yani kampüsün "
       "yükü ne sadece takvimle ne sadece havayla açıklanıyor — ikisinin etkileşimiyle "
       "açıklanıyor.")}
{figur("hafta", "Temmuz ortasından bir hafta. Kesikli çizgi modelin tahmini, düz çizgi "
       "gerçekleşen. Hafta içi/hafta sonu geçişi ve günlük dalga doğru yakalanıyor.")}

<h3>Hava düzeltmeli yıl-yıla karşılaştırma</h3>
<p>Modelin ilk işi, 2017'nin gerçekten daha iyi geçip geçmediğini söylemek.</p>
{tablo(["", "2016", "2017", "Değişim"],
       [["Gerçekleşen tüketim", f"{tr(yy['ger_2016_gwh'], 1)} GWh",
         f"{tr(yy['ger_2017_gwh'], 1)} GWh", (yuzde(yy["ham_degisim"], 1), ' class="kpi-d"')],
        ["Ortalama dış sıcaklık", f"{tr(yy['sic_2016'], 1)} °C", f"{tr(yy['sic_2017'], 1)} °C", "—"],
        ["Soğutma derece-saati", tr(yy["cdh_2016"]), tr(yy["cdh_2017"]),
         yuzde((yy["cdh_2017"] / yy["cdh_2016"] - 1) * 100, 1)],
        ["Isıtma derece-saati", tr(yy["hdh_2016"]), tr(yy["hdh_2017"]),
         yuzde((yy["hdh_2017"] / yy["hdh_2016"] - 1) * 100, 1)],
        ["<strong>Modelin 2017 beklentisi</strong>", "—",
         f"<strong>{tr(yy['beklenen_2017_gwh'], 1)} GWh</strong>",
         (f"<strong>{yuzde(yy['hava_duzeltmeli'], 1)}</strong>", ' class="kpi-d"')]])}
<div class="kutu uyari"><span class="bas">Ham değişim yanıltıyor</span>
<p>Kampüs 2017'de {yuzde(abs(yy["ham_degisim"]), 1)} daha az elektrik kullandı. Ama 2017 daha
serin geçti: soğutma derece-saati {yuzde(abs((yy["cdh_2017"] / yy["cdh_2016"] - 1) * 100), 1)}
düştü. Model, 2017'nin havasıyla {tr(yy["beklenen_2017_gwh"], 1)} GWh bekliyordu; gerçekleşen
{tr(yy["ger_2017_gwh"], 1)} GWh. Yani hava düzeltildiğinde kampüs
<strong>{yuzde(yy["hava_duzeltmeli"], 1)}</strong> ile aynı yerde duruyor. Düşüşü bir iyileşme
olarak raporlamak hata olurdu.</p></div>''')

# ============================================================ 10 ANOMALI
d = BZ["donem"]
w(f'''<h2 id="anomali">10 · Olağandışı dönemler</h2>
<p>Model kurulduktan sonra artıklar (gerçekleşen − beklenen) olağandışı dönemleri bulmak için
kullanılabilir. Tanım: <strong>ardışık en az 6 saat boyunca aynı yönde |z| &gt; 2</strong>;
burada z, artığın 2016 standart sapmasına ({tr(BZ["artik"]["sd_mwh"], 2)} MWh) bölümü.</p>
{figur("artik", "731 günün günlük sapması. Çoğu gün ±%10 bandında; dışarı taşanlar incelendi.")}
<div class="kutu dikkat"><span class="bas">Brief madde 9: &ldquo;kanıtlanmadıkça anomali de&rdquo;</span>
<p>{d["sayi"]} dönem bulundu. Bunların <strong>{d["tatil_aciklanan"]}'si ABD resmî tatillerine
denk geliyor</strong> ve dikkat çekici biçimde <em>hepsi</em> düşük yönlü — {d["yuksek"]}
yüksek dönemin hiçbiri tatile denk gelmiyor. Model tatil takvimini bilmiyor, bu yüzden
tatilleri anomali sanıyor. Bunlar arıza değil; <strong>modelin körlüğü</strong>. Geriye
{d["aciklanamayan"]} açıklanamayan dönem kalıyor — ve veride bakım kaydı, arıza kaydı veya
etkinlik takvimi olmadığı için bunlara da &ldquo;arıza&rdquo; ya da &ldquo;israf&rdquo;
denmiyor. Sahada doğrulanacak <em>aday</em> listesidir.</p></div>
{figur("donem", "En büyük on dönem. Yeşil olanlar resmî tatil: model bilmiyor, biz biliyoruz.")}
{tablo(["Başlangıç", "Süre", "Yön", "Gerçekleşen", "Beklenen", "Sapma", "Açıklama"],
       [[r["baslangic"][:16], f"{r['saat']} saat",
         (f'<span class="pill {"kotu" if r["yon"] == "yüksek" else "iyi"}">{r["yon"]}</span>', ""),
         f"{tr(r['ger_mwh'], 1)} MWh", f"{tr(r['bek_mwh'], 1)} MWh",
         (f"{tr(r['sapma_mwh'], 0)} MWh", ' class="kpi-d"'),
         (f'<strong>{r["tatil"]}</strong>' if r["tatil"]
          else '<span class="yok">açıklanamadı</span>')] for r in d["ilk"]])}
<p>Açıklanamayan dönemlerin bir kümesi dikkat çekici: 2016 Eylül başında üç ayrı yüksek dönem
üst üste geliyor (6, 7 ve 9 Eylül), toplamda beklenenin yaklaşık 400 MWh üzerinde. Akademik
yılın başlangıcı olabilir, bir ekipman arızası da olabilir — <strong>bu veriyle ayırt
edilemez</strong>. Sahada ilk bakılacak yer burasıdır.</p>''')

# ============================================================ 11 FIRSAT
w(f'''<h2 id="firsat">11 · Tasarruf fırsatları</h2>
<p>Beş fırsat var. Her birinin tahmini, kampüsün <strong>kendi verisinde gözlenmiş bir
referansa</strong> dayanıyor; hiçbir yerde &ldquo;tipik olarak %10–15 tasarruf
sağlanır&rdquo; türü literatür katsayısı kullanılmadı. İkisi bilerek kWh rakamı vermiyor.</p>
<p>Sıralama şu çarpımla yapıldı: <em>etki payı × uygulanabilirlik × güven</em>. Güven,
alt–üst aralığının orta tahmine oranından türetildi; dar aralık yüksek güven demek.</p>
{figur("firsat", "Yatay çubuk alt–üst aralığı, dikey çizgi orta tahmin. Aralıkların genişliği "
       "bilgisizliğin dürüst ölçüsü: 3 numaralı kalemin aralığı en geniş, çünkü dayanağı en "
       "zayıf.")}''')
w('<div class="oneri-liste">')
ZR = {"düşük": "z1", "orta": "z2", "yüksek": "z3"}
for f in FR["firsat"]:
    buy = (f'<span class="f-rozet ana"><b>{tr(f["gwh"], 2)} GWh/yıl</b> · '
           f'{tr(f["alt_gwh"], 2)}–{tr(f["ust_gwh"], 2)} · {yuzde(f["pay"], 2)}</span>'
           if f["gwh"] > 0 else
           '<span class="f-rozet"><b>kWh iddia edilmiyor</b></span>')
    guv = (f'<span class="f-rozet">güven: <b>{tr(f["guven"], 2)}</b></span>'
           if f["guven"] else "")
    w(f'''<article class="firsat-kart">
<header><span class="o-no">{f["no"]}</span><h3>{f["baslik"]}</h3></header>
<div class="f-bant">{buy}
<span class="f-rozet {ZR[f["zorluk"]]}">uygulama zorluğu: <b>{f["zorluk"]}</b></span>{guv}</div>
<dl>
<div><dt>Bulgu</dt><dd>{f["bulgu"]}</dd></div>
<div><dt>Hesap</dt><dd>{F(f["yontem"])}</dd></div>
<div><dt>Belirsizlik</dt><dd class="uy">{f["belirsizlik"]}</dd></div>
<div><dt>Uygulama</dt><dd>{f["uygulama"]}</dd></div>
<div><dt>İzleme KPI'sı</dt><dd>{f["izleme"]}</dd></div>
<div><dt>İlk adım</dt><dd><strong>{f["aksiyon"]}</strong></dd></div>
</dl></article>''')
w('</div>')
w(f'''<div class="kutu"><span class="bas">Toplam ve çift sayım</span>
<p>Sayısallaştırılabilen üç kalemin toplamı <strong>{tr(FR["toplam"]["gwh"], 2)} GWh/yıl</strong>
({tr(FR["toplam"]["alt"], 2)}–{tr(FR["toplam"]["ust"], 2)} GWh), kampüs tüketiminin
{yuzde(FR["toplam"]["pay"], 1)}'i. Bu kalemler <strong>çift saymıyor</strong>: 2 ve 3 numaralı
öneriler aynı boş saatleri konu ettiği için 3 numaralı hesaptan 2 numaralı önerinin
{FR["nolr_hedef"]["bina"]} binası çıkarıldı; geriye kalan {FR["gece"]["bina"]} bina üzerinden
hesaplandı.</p>
<p>4 numaralı kalem kâğıt üzerinde {tr(FR["tip_ici"]["fark_gwh"], 0)} GWh
({yuzde(FR["tip_ici"]["fark_pay"], 0)}) gibi büyük bir fark gösteriyor, ama bu bir
<em>tasarruf tahmini değil</em>, bir üst sınır. Farkın ne kadarının verimsizlik, ne kadarının
çalışma saati ve ekipman yoğunluğu olduğu bu veriden anlaşılamıyor; bina yaşı bu sahada hiç
kayıtlı değil. Etüt yapılmadan buraya rakam yazmak, ölçülmemiş tasarruf uydurmak
olurdu.</p></div>''')

# ============================================================ 12 IZLEME
iz = FR["izleme"]
w(f'''<h2 id="izleme">12 · İzleme ve karşılaştırma planı</h2>
<p>Bir öneri uygulandıktan sonra işe yarayıp yaramadığı nasıl bilinecek? Plan
<strong>{iz["yontem"]}</strong></p>
<p>{iz["model"]}</p>
<div class="kutu uyari"><span class="bas">Ölçülebilirlik eşiği</span><p>{iz["esik"]}</p></div>
<h3>İzlenecek KPI'lar</h3>
{tablo(["KPI", "Bugünkü değer", "Ne için", "Hedef"],
       [[f"<strong>{r[0]}</strong>", (r[1], ' class="kpi-d"'), r[2], r[3]] for r in iz["kpi"]])}
<h3>Karşılaştırma tasarımı</h3>
{tablo(["Yöntem", "Nasıl", "Gücü ve sınırı"],
       [[f"<strong>{r[0]}</strong>", r[1], r[2]] for r in iz["karsilastirma"]])}
<p>Üçü birlikte kullanılmalı. Tek başına önce–sonra, kampüs genelinde o yıl olan başka bir
değişikliği (yeni bina, doluluk artışı, tarife değişimi) tasarruf sanabilir; kontrol grubu
bunu ayıklar. Saha kıyası ise yalnızca bağlam verir, kanıt vermez.</p>''')

# ============================================================ 13 SINIRLAMALAR
w(f'''<h2 id="sinir">13 · Sınırlamalar</h2>
<h3>Verinin temsiliyeti</h3>
<ul>
<li><strong>Tek kampüs, iki yıl.</strong> Bulgular bu kampüse aittir.
{KR["kiyas_ozet"]["saha"]} sahalık kıyas bağlam verir, genelleme vermez: sahaların iklimi,
kullanım karışımı ve işletme kültürü farklı.</li>
<li><strong>Sahanın nerede olduğu açıklanmamış.</strong> Yalnızca saat dilimi
({HZ["saha"]["tz"]}) biliniyor. Resmî tatil sınıflaması bu bilgiye dayanıyor; saha ABD dışında
olsaydı tatil eşleşmeleri yanlış olurdu. Eşleşmelerin {d["tatil_aciklanan"]}'sinin tutması ve
hepsinin düşük yönlü olması bu varsayımı destekliyor, ama kanıtlamıyor.</li>
<li><strong>{HZ["kapsam"]["elenen"]} sayaç analiz dışı.</strong> Kapsam eşiğini geçemeyen
binalar hem KPI'lardan hem fırsat hesaplarından düştü. Bu binalar sistematik olarak daha kötü
işletiliyorsa, rapor kampüsü olduğundan iyi gösteriyor demektir.</li>
</ul>

<h3>Binalar arası farklar</h3>
<ul>
<li><strong>Bina yaşı bu sahada hiç kayıtlı değil</strong> ({HZ["saha"]["yil_bilinen"]}/{HZ["saha"]["bina"]}
binada <code>yearbuilt</code> dolu). Doluluk da yok. Dolayısıyla iki binanın EUI farkının ne
kadarının bina kabuğundan, ne kadarının kullanımdan geldiği ayrılamıyor.</li>
<li><strong>Kullanım tipi tek sınıflama.</strong> &ldquo;Ofis&rdquo; etiketi, içinde veri
merkezi olan bir ofisle sıradan bir ofisi aynı kutuya koyuyor. Tip içi kıyas bu yüzden
hedefleme için iyi, hüküm için değil.</li>
<li><strong>Alt sayaç yok.</strong> Bir binanın yükünün hangi sistemden geldiği bilinemiyor;
fırsatlar uç kullanıma değil, zaman örüntüsüne dayandırıldı.</li>
</ul>

<h3>Metrik tanımları</h3>
<ul>
<li><strong>Çalışma saatleri ölçümden türetildi.</strong> &ldquo;Boş saat yükü&rdquo; ölçüsü bu
yüzden kısmen döngüsel: binanın boş olduğunu, tüketiminin düşmesinden anlıyoruz. Hiç kapanmayan
bir binada bu yöntem &ldquo;boş saat&rdquo;i olduğundan dar tanımlar — yani NOLR gerçekte daha
da kötü olabilir.</li>
<li><strong>Taban yük payı tanıma duyarlı.</strong> Hafta içi 00:00–04:59 yerine tüm gece
alınsaydı sayı değişirdi. Formül 5. bölümde açıkça yazılı.</li>
<li><strong>18 °C derece-saat tabanı bir seçimdir</strong>, veriden türetilmedi. Baz çizgisi
modeli bu seçime bağlı değil (parçalı sıcaklık terimi kullanıyor), ama derece-saat tablosu
bağlı.</li>
</ul>

<h3>Enerji fiyatı ve tasarruf varsayımları</h3>
<ul>
<li><strong>Veride hiçbir tarife yok.</strong> Rapor hiçbir yerde para tutarı, geri dönüş
süresi veya yatırım kararı önermiyor. kWh'ten paraya geçiş, tarifeyi bilen birinin işidir ve
tek bir birim fiyatla yapılamaz: güç bedeli, zaman kademeli tarife ve mevsimsel çarpanlar
sonucu değiştirir.</li>
<li><strong>Tepe güç (kW) ölçülemiyor.</strong> Saatlik enerji var, 15 dakikalık tepe güç yok.
Çoğu ticari tarifede faturanın önemli bir kısmı güç bedelidir; bu rapor o kısmı hiç
göremiyor.</li>
<li><strong>En zayıf tahmin 3 numaralı öneridir.</strong> Yaz boş saat fazlasının %25'inin
giderilebileceği varsayımı veriden türetilmedi. Aralığı bilerek geniş
({tr(F3["alt_gwh"], 2)}–{tr(F3["ust_gwh"], 2)} GWh) bırakıldı ve iç sıcaklık ölçümü yapılmadan
uygulanmaması önerildi.</li>
<li><strong>Konfor etkisi ölçülemiyor.</strong> İç sıcaklık ve şikâyet kaydı olmadığı için bir
tasarrufun verimlilikten mi yoksa insanları üşütmekten/terletmekten mi geldiği bu veriyle ayırt
edilemez. Her öneri bu yüzden bir geri alma koşuluyla yazıldı.</li>
</ul>''')

w('</main>')
w('''<footer class="alt"><div class="sar">
<p><strong>Veri:</strong> Building Data Genome Project 2 (Miller, C., Kathirgamanathan, A.,
Picchetti, B. ve ark., <em>Scientific Data</em> 7, 368, 2020), CC BY-SA 4.0. Ham veri bu
raporda yeniden yayımlanmamıştır; yalnızca toplulaştırılmış sonuçlar yer alır.</p>
<p><strong>Yöntem:</strong> Python, pandas, numpy. Baz çizgisi: 168 hafta-saati göstergesi +
parçalı doğrusal sıcaklık (TOWT), en küçük kareler. Grafikler elle yazılmış SVG'dir; rapor
çevrimdışı çalışır, hiçbir dış kaynağa bağlanmaz.</p>
<p>Tüm tasarruf büyüklükleri kWh cinsindendir. Veride enerji fiyatı bulunmadığı için parasal
kazanç hesaplanmamıştır.</p>
</div></footer>''')

stil = CSS if CSS.lstrip().startswith("<style>") else "<style>" + CSS + "</style>"
if stil.lstrip().startswith("<style>") and "</style>" not in stil:
    stil += "</style>"

html = f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Enerji Tüketimi ve Tasarruf Fırsatları</title>
<meta name="description" content="Bir üniversite kampüsünün iki yıllık saatlik elektrik verisiyle tüketim örüntüleri, baz çizgisi modeli ve ölçülebilir tasarruf fırsatları.">
{stil}
</head><body>
{"".join(B)}
</body></html>'''

pathlib.Path("rapor.html").write_text(html, encoding="utf-8")
print("tamam", len(html), "karakter ·", html.count("<svg"), "SVG ·",
      html.count("<table"), "tablo")

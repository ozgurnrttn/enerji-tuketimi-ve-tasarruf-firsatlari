# Enerji Tüketimi ve Tasarruf Fırsatları

Bir üniversite kampüsünün **sayaçlı 138 binasında iki yıl boyunca saatlik kaydedilen
2 491 789 elektrik ölçümünü** inceleyen vaka çalışması. Kampüste toplam 163 bina var;
152'sinde elektrik sayacı mevcut, 138'i kapsam eşiğini geçiyor. Ana çıktı tek dosyalık,
çevrimdışı çalışan **[`rapor.html`](rapor.html)**.

| | |
|---|---|
| **Veri** | [Building Data Genome Project 2](https://github.com/buds-lab/building-data-genome-project-2) · Miller ve ark., *Sci Data* 7, 368 (2020) · CC BY-SA 4.0 |
| **Kapsam** | 19 sahadan biri (&ldquo;Hog&rdquo; kampüsü) · 163 bina · 1 712 235 m² · 138 geçerli sayaç · 2016–2017 saatlik |
| **Çıktı** | `rapor.html` — ~208 KB, 13 bölüm, 16 gömülü SVG, 17 tablo, Türkçe, mobil uyumlu |
| **Araçlar** | Python · Pandas · numpy · elle yazılmış SVG · elle yazılmış LaTeX→HTML dizgisi |

<!-- ozet -->
## Özet

| | |
|---|---|
| **Sorun** | Bir üniversite kampüsünün elektrik tüketimini düşürmek için önce enerjinin ne zaman ve nerede harcandığını bilmek; tasarrufu da ölçülebilir kılmak. |
| **Yaklaşım** | Kampüsün 138 binasında iki yılda saatlik kaydedilen 2,49 milyon ölçümü inceledim; yük eğrisini taban ve tepe olarak ayırdım, yılları hava ve takvime göre düzelttim ve her tasarruf tahminini kampüsün kendi verisindeki bir referansa dayandırdım. |
| **Bulgu** | Kampüs hiç kapanmıyor: tüketimin %78,3'ü binalar boşken akan taban yükten geliyor. 2017'deki %1,0'lık düşüş hava düzeltilince +%0,3'e dönüyor. Gözlenen verilere dayanan beş fırsatın toplamı yılda 11,4 GWh, kampüs tüketiminin %3,9'u. |
| **Önerilen aksiyon** | Boş saat yükü %80'in üstündeki 36 binayı %70 hedefine çekmek (9,5 GWh), yaz boş saatlerinde soğutmayı kısmak, resmi tatil takvimini bina otomasyonuna tanımlamak; tasarrufu hava düzeltmeli olarak ölçmek ve önce sayaç altyapısını onarmak. |

Ayrıntılı anlatım: [ozgurnurettinozturk.com/projeler/enerji-tuketimi-ve-tasarruf-firsatlari](https://ozgurnurettinozturk.com/projeler/enerji-tuketimi-ve-tasarruf-firsatlari)
<!-- /ozet -->

## Rapor ne yapıyor

Üç soruyu sırayla kovalıyor:

1. **Enerji ne zaman harcanıyor?** Saat, hafta günü, mevsim, sıcaklık bandı, bina ve
   kullanım tipi kırılımları.
2. **Bunun ne kadarı açıklanıyor?** Hava koşullarını *ve* çalışma saatlerini birlikte
   modelleyen bir baz çizgisi (TOWT), 2016'da kurulup 2017'de sınandı.
3. **Geriye kalan ne kadarı ölçülebilir bir fırsat?** Beş kalem, her biri kampüsün kendi
   verisinde gözlenmiş bir referansa dayalı; ikisi bilerek kWh iddia etmiyor.

## Öne çıkan bulgular

- **Kampüs hiç kapanmıyor.** Yıllık tüketimin **%78,3'ü** binalar boşken de akan taban
  yükten geliyor. Hafta içi gece tabanı 26,0 MWh/saat, gündüz platosu 39,0 — tepe/taban
  oranı yalnızca **1,51**. Yük eğrisi neredeyse düz.
- **2017'deki iyileşme gerçek değil, hava.** Ham tüketim %1,0 düştü; ama 2017 daha serin
  geçti (soğutma derece-saati 14 805 → 13 120). Hava ve takvim düzeltildiğinde değişim
  **+%0,3** — performans hiç iyileşmemiş. Ham düşüşü başarı diye raporlamak hata olurdu.
- **En büyük &ldquo;anomaliler&rdquo; arıza değil, resmî tatil.** 51 olağandışı dönemin
  **16'sı** ABD resmî tatillerine denk geliyor ve *hepsi* düşük yönlü; 22 yüksek dönemin
  hiçbiri tatile denk gelmiyor. Model tatil takvimini bilmiyor, bilmediğini anomali
  sanıyor. Rapor bunlara arıza demiyor.
- **Tatilde kampüs, cumartesiden daha çok harcıyor.** Aynı saat ve aynı sıcaklıktaki
  normal bir hafta içi gününe göre kampüs resmî tatilde yalnızca **%6,9**, sıradan bir
  hafta sonunda **%14,0** düşüyor. Beklenen bunun tersiydi; veri aksini söyledi.
- **İki bozuk sayaç, kampüsün mevsimselliğini tersine çevirmişti.** Soğutma suyu
  dosyasında tek bir sayaç (`education_Janell`) toplam hacmin **%69'unu** üretiyordu ve
  Kasım'da medyanı 660 kat sıçrıyordu. O ve buhardaki eşi çıkarılmadan önce soğutma suyu
  Kasım'da, buhar Nisan'da zirve yapıyordu. Çıkarıldıktan sonra sıcaklık korelasyonu
  soğutmada −0,145 → **+0,821**, buharda +0,057 → **−0,819**.
- **Takvim ve hava, ayrı ayrı yetmiyor.** 2017'de sınandığında: yalnızca takvim %14,7,
  yalnızca sıcaklık %14,6 hata veriyor; ikisi birlikte **%6,9** (CVRMSE). ASHRAE
  Guideline 14'ün saatlik eşiği %30.
- **Zaman damgası testi.** 17 544 saatlik dizi kesintisiz, ama saha yaz saati uygulayan
  bir dilimde. Damganın yerel saati mi sabit standart saati mi izlediğini, binanın sabah
  rampasının dört DST geçişinde kayıp kaymadığına bakarak ölçtüm: en büyük kayma
  **0,08 saat** (beş dakika). Damga yerel saati izliyor; iki geçiş saati kaynakta
  görünmez biçimde yamanmış.

## Tasarruf fırsatları

Toplam **11,4 GWh/yıl** (4,7–12,8 GWh), kampüs tüketiminin %3,9'u. Kalemler çift
saymıyor: 2 ve 3 numaralı öneriler aynı boş saatleri konu ettiği için 3 numaralı hesaptan
2 numaralı önerinin 36 binası çıkarıldı.

| # | Fırsat | Büyüklük | Zorluk |
|---|---|---|---|
| 2 | Boş saat yükü %80 üstü 36 binayı %70 hedefine çekmek | 9,53 GWh (3,81–9,53) | orta |
| 3 | Yaz boş saatlerinde soğutmayı kısmak | 1,34 GWh (0,54–2,69) | orta |
| 1 | Resmî tatil takvimini bina otomasyonuna tanımlamak | 0,57 GWh (0,34–0,57) | düşük |
| 4 | Kendi tipinin en kötü çeyreğindeki binaları etüde almak | *kWh iddia edilmiyor* | yüksek |
| 5 | Ölçüm altyapısını onarmak | *kWh iddia edilmiyor* | düşük |

4 numaralı kalem kâğıt üzerinde 80 GWh'lik bir fark gösteriyor ama bu bir tasarruf
tahmini **değil**, bir üst sınır: farkın ne kadarının verimsizlik, ne kadarının çalışma
saati ve ekipman yoğunluğu olduğu bu veriden anlaşılamıyor (bina yaşı bu sahada hiç
kayıtlı değil, alt sayaç yok, doluluk yok). Etüt yapılmadan oraya rakam yazmak,
ölçülmemiş tasarruf uydurmak olurdu.

## Raporun açıkça ilan ettiği tercihler

- **Para yok.** Veride hiçbir tarife bilgisi bulunmuyor. Tüm büyüklükler **kWh**
  cinsinden; geri dönüş süresi, yatırım kararı veya parasal kazanç hesaplanmadı.
- **Yalnızca elektrik mutlak olarak kullanıldı.** Elektriğin yıllık yoğunluğu
  172,8 kWh/m² — makul. Soğutma suyu ve sıcak su m² başına yüz binlerce &ldquo;birim&rdquo;
  veriyor; bunlar kWh olamaz. Bu iki yakıt hiçbir yerde toplanmadı, yalnızca normalize
  edilmiş **şekil** olarak kullanıldı.
- **Çalışma saatleri ölçümden türetildi** (08:00–20:59): hafta içi medyan profilin gece
  tabanı ile gündüz platosu arasındaki orta noktayı geçtiği aralık. Bu bir çıkarımdır,
  veride yazmıyor.
- **18 °C derece-saat tabanı bir seçimdir**, veriden türetilmedi. Baz çizgisi modeli bu
  seçime bağlı değil (parçalı sıcaklık terimi kullanıyor), derece-saat tablosu bağlı.
- **Olağandışı dönemlere &ldquo;anomali&rdquo; deniyor**, arıza veya israf değil. Veride
  bakım, arıza ve etkinlik kaydı yok; sahada doğrulanacak aday listesidir.

## Neden Hog kampüsü

19 sahanın hepsi dört ölçütle tarandı: ölçüm kapsamı, çalışma saati örüntüsünün
belirginliği, hafta sonu düşüşü ve ek yakıt sayısı. İlk aday **Eagle** idi (98 bina, dört
yakıt tipi); elektriği neredeyse tamamen dış sıcaklığı izliyor, *ofis* binalarında bile
çalışma saati basamağı yok (tepe/gece 1,22, sabah rampası 1,07). Brief'in çalışma takvimi
ve mesai dışı analizi orada kurulamadığı için vazgeçildi. Eleme raporun 2. bölümünde
açıkça yazılı.

## Dosyalar

```
rapor.html              ana çıktı — tek dosya, çevrimdışı, grafikler gömülü
VERI.md                 veri kaynağı, lisans, alan sözlüğü, yapılamayanlar, tekrar üretim
kod/01_incele.py        yapı ve bütünlük raporu (19 saha, 5 yakıt tipi)
kod/02_hazirla.py       on numaralı hazırlık kararı, DST testi, seviye kırılması, türetilmiş alanlar
kod/_sozluk.py          veri sözlüğü ve "veride olmayanlar" tablosu
kod/03_kpi.py           19 KPI (formülleriyle), 6 ölçülemeyen
kod/04_kirilim.py       saat/gün/mevsim/sıcaklık/bina/tip kırılımı, 14 sahalık kıyas
kod/05_baz.py           TOWT baz çizgisi, hava düzeltmeli yıl-yıla, olağandışı dönemler, tatil sınıflaması
kod/06_firsat.py        beş fırsat, belirsizlik aralıkları, izleme planı
kod/07_grafik.py        16 SVG grafik
kod/08_rapor.py         rapor.html üretimi
kod/_mat.py             LaTeX alt kümesini çevrimdışı HTML'e çeviren dizgi (KaTeX gerekmez)
kod/stil.css            rapor stili
veri/                   ham CSV (depoya alınmaz, BDG2'den indirilir)
cikti/*.json            ara sonuçlar — rapora giren tüm sayılar
cikti/*.pkl             büyük ara dosyalar (depoya alınmaz, boru hattı yeniden üretir)
requirements.txt        gereken paketler
```

## Tekrar üretim

```
python -P kod/01_incele.py veri/acik
python -P kod/02_hazirla.py veri/acik
python -P kod/03_kpi.py
python -P kod/04_kirilim.py
python -P kod/05_baz.py
python -P kod/06_firsat.py
python -P kod/07_grafik.py
python -P kod/08_rapor.py
```

Not: kapakta **hazırlayan alanı ve rapor tarihi bilinçli olarak yok** — brief bunları
istese de, portfolyo raporlarında bu alanların kapaktan çıkarılması daha önce verilmiş bir
karardır. Kapakta proje adı, kısa açıklama, veri dönemi, veri kaynağı, analiz birimi ve
kapsam var.

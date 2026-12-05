# Veri

## Kaynak

| | |
|---|---|
| **Ad** | Building Data Genome Project 2 (BDG2) |
| **Depo** | https://github.com/buds-lab/building-data-genome-project-2 |
| **Künye** | Miller, C., Kathirgamanathan, A., Picchetti, B. ve ark., &ldquo;The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition.&rdquo; *Scientific Data* **7**, 368 (2020). DOI 10.1038/s41597-020-00712-x |
| **Kapsam** | 19 saha · 1 636 bina · 3 053 sayaç · ~53,6 milyon ölçüm |
| **Dönem** | 1 Ocak 2016 – 31 Aralık 2017, saatlik (17 544 saat) |

### Lisans

Deponun `LICENSE` dosyası **Creative Commons Attribution-ShareAlike 4.0** (CC BY-SA 4.0).
Serbest kullanım ve türetme, **atıf** ve **aynı lisansla paylaşım** şartıyla. Depoda ayrıca
bir &ldquo;Citation of BDG2 Data-Set&rdquo; bölümü var; yukarıdaki künye oradan.

Bu çalışmada:

- Kaynak hem raporun kapağında hem &ldquo;Veri kaynağı ve kapsam&rdquo; bölümünde adıyla,
  künyesiyle ve bağlantısıyla anılıyor.
- **Ham veri yeniden yayımlanmıyor.** `veri/` klasörü yereldedir; depoya veya siteye
  alınmaz. Rapora yalnızca toplulaştırılmış sonuçlar girer — tek bir ham satır bile yok.

### İndirme

Sayaç dosyaları depoda Git LFS ile tutuluyor; normal `raw.githubusercontent.com` adresi
yalnızca LFS işaretçisini verir. Gerçek içerik `media.githubusercontent.com/media/...`
altından iner:

```
https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/master/<yol>
```

| Dosya | Boyut |
|---|---|
| `data/meters/cleaned/electricity_cleaned.csv` | 175 MB |
| `data/meters/cleaned/chilledwater_cleaned.csv` | 77 MB |
| `data/meters/cleaned/steam_cleaned.csv` | 45 MB |
| `data/meters/cleaned/hotwater_cleaned.csv` | 24 MB |
| `data/meters/cleaned/gas_cleaned.csv` | 22 MB |
| `data/weather/weather.csv` | 19 MB |
| `data/metadata/metadata.csv` | 272 KB |

Sayaç dosyaları **geniş biçimde**: ilk sütun `timestamp`, kalan her sütun bir bina.

### Neden bu veri seti

Açık erişimli bina enerjisi verisi genellikle ya sentetiktir, ya yalnızca aylık faturadır,
ya da yanında hava ve alan bilgisi yoktur. BDG2 üçünü birden veriyor: **saatlik** tüketim,
**saha bazında saatlik dış sıcaklık** ve **bina başına m² + kullanım tipi**. Bu üçlü
olmadan brief'in istediği alan başına tüketim (EUI), hava düzeltmeli baz çizgisi ve
yoğunluk analizi kurulamazdı. İki tam yıl olması da baz çizgisini bir yılda kurup diğerinde
sınamayı mümkün kılıyor.

## Analiz birimi: Hog kampüsü

Brief &ldquo;bir bina veya işletme&rdquo; istiyor. 19 sahanın tamamı dört ölçütle tarandı
ve **Hog** seçildi.

| | Hog |
|---|---|
| Bina | 163 (138'i geçerli elektrik sayacına sahip) |
| Alan | 1 712 235 m² (geçerli sayaçlar) |
| Saat dilimi | US/Central |
| Ölçüm kapsamı | %99,4 |
| Tepe/gece oranı | 1,51 |
| Hafta sonu / hafta içi | %84,0 |
| Ek yakıt | soğutma suyu (87 sayaç), buhar (97 sayaç) |

Elenen başlıca aday **Eagle**'dı: 98 bina ve dört yakıt tipi vardı, ama elektriği neredeyse
tamamen dış sıcaklığı izliyordu — ofis binalarında bile çalışma saati basamağı yok
(tepe/gece 1,22, sabah rampası 1,07). Çalışma takvimi analizi orada kurulamazdı.

## Alan sözlüğü

| Ham alan | Rapordaki ad | Tip | Açıklama |
|---|---|---|---|
| `timestamp` | Tarih-saat | Saatlik damga | Kesintisiz 17 544 saat. Yaz saati geçişi damgada görünmüyor |
| `building_id` | Bina | Kod | `Saha_kullanım_ad` biçiminde takma ad; gerçek bina adı değil |
| sütun başlığı | Sayaç | Kod | Her bina için bir sütun; yakıtlar ayrı dosyalarda |
| değer | Tüketim | kWh (elektrik) | Saatlik tüketim. Diğer yakıtların birimi doğrulanamadı |
| `airTemperature` | Dış sıcaklık | °C | Saha meteoroloji istasyonu; baz çizgisinin ana değişkeni |
| `sqm` | Alan büyüklüğü | m² | Brüt kapalı alan; EUI'nin paydası. Metaveride %100 dolu |
| `primaryspaceusage` | Kullanım tipi | Kategorik | EnergyStar bina tipi; binalar arası kıyasın tek dayanağı |
| `timezone` | Saat dilimi | Metin | Saha bazında; tatil ve DST testinin dayanağı |
| *türetildi* | Çalışma takvimi | Mantıksal | Veride yok; medyan profilden çıkarıldı (08:00–20:59) |
| *türetildi* | Derece-saat | °C·saat | 18 °C tabanına göre HDH ve CDH |
| *türetildi* | Hafta saati | 0–167 | Baz çizgisi modelinin takvimi temsil etme biçimi |

Metaverideki diğer sütunlar (`lat`, `lng`, `yearbuilt`, `occupants`, `numberoffloors`,
`industry`, `heatingtype`, `energystarscore`, `leed_level` …) ya analiz dışıdır ya da
Hog sahasında tamamen boştur. Özellikle **`yearbuilt` bu sahanın 163 binasının
hiçbirinde dolu değil**.

Hava dosyasının kullanılmayan sütunları: `cloudCoverage` (%51,6 eksik),
`precipDepth1HR` (%40,2), `precipDepth6HR` (%94,5), `seaLvlPressure`, `windDirection`,
`windSpeed`. `airTemperature` yalnızca 4 saat eksikti ve doğrusal ara değerle dolduruldu.

## Veride olmayanlar

| Eksik | Sonucu |
|---|---|
| **Enerji fiyatı / tarife** | Rapor hiçbir yerde para tutarı, geri dönüş süresi veya yatırım kararı vermiyor. Tüm büyüklükler kWh |
| **Çalışma takvimi, tatil, doluluk** | Mesai saatleri tüketimin kendisinden türetildi; &ldquo;boş saat yükü&rdquo; ölçüsü kısmen döngüsel |
| **Alt sayaç / uç kullanım** | Bir binanın yükünün aydınlatmadan mı havalandırmadan mı geldiği bilinemiyor; fırsatlar zaman örüntüsüne dayandırıldı |
| **İşletme olayları** (tadilat, arıza, ayar değişikliği) | Olağandışı dönemlere &ldquo;anomali&rdquo; deniyor, &ldquo;arıza&rdquo; veya &ldquo;israf&rdquo; değil |
| **İç ortam koşulları** | Bir tasarrufun verimlilikten mi konfordan feragatten mi geldiği ayırt edilemez |
| **Sayaç kalibrasyon / değişim kaydı** | Seviye kırılmaları ancak veriden tahmin edilebildi |
| **Güç (kW) talebi** | Saatlik enerji var, 15 dakikalık tepe güç yok; güç bedeli kazancı hesaplanamaz |
| **Bina yaşı, kat sayısı, doluluk (bu sahada)** | EUI farkının ne kadarının bina kabuğundan geldiği ayrılamıyor |

## Hazırlık kararları

On karar `kod/02_hazirla.py` dosyasının başında numaralı olarak yazılıdır. Özeti:

1. **Özne** — 19 sahadan Hog seçildi (yukarıda).
2. **Birim** — Elektrik 172,8 kWh/m²·yıl, makul. Soğutma suyu ve sıcak su m² başına yüz
   binlerce birim veriyor; kWh olamaz. **Tüm mutlak KPI'lar yalnızca elektrik üzerinden.**
3. **Saat dilimi** — 17 544 saatlik damga kesintisiz ve benzersiz; DST geçişleri damgaya
   yansımamış.
4. **DST testi** — Damga sabit standart saat olsaydı, saat ileri alındığında sabah rampası
   bir saat erkene kayardı. Haftalık rampa orta noktası dört geçişin etrafında ölçüldü:

   | Geçiş | Önce | Sonra | Kayma |
   |---|---|---|---|
   | 2016-03-13 | 7,88 | 7,80 | −0,08 sa |
   | 2016-11-06 | 7,82 | 7,82 | 0,00 sa |
   | 2017-03-12 | 7,69 | 7,67 | −0,02 sa |
   | 2017-11-05 | 7,77 | 7,70 | −0,07 sa |

   En büyük kayma beş dakika → damga yerel saati izliyor; iki geçiş saati kaynakta
   görünmez biçimde yamanmış (17 544 saatin en fazla ikisi, %0,011).
5. **Sıfır** — Elektrikte sıfır fiziksel olarak mümkün değil, eksik sayılır. (Hog'da hiç
   sıfır ve hiç negatif değer çıkmadı.)
6. **Donmuş sayaç** — ≥24 saat birebir aynı değer: 28 sayaçta 6 563 okuma eksik işaretlendi.
7. **Sayaç değişimi** — 2016/2017 medyanları arasında ≥3 kat fark: 3 sayaç, yıl-yıla
   karşılaştırmadan çıkarıldı.
8. **Aşırı uç** — Kendi medyanının 20 katı üstü tek saatlik okuma: 4 343 okuma.
9. **Seviye kırılması** — Bir ayın medyanı sayacın kendi medyanının 50 katını aşıyorsa
   sayaç tamamen çıkarılır. Soğutma suyunda `education_Janell` (775 kat) ve buharda
   `education_Robert` (2 368 kat) tetikledi. **Bu iki sayaç çıkarılmadan önce kampüsün
   mevsimselliği tersine görünüyordu.**
10. **Kapsam eşiği** — Temizlik sonrası %80'in altında kalan 14 sayaç yıllık ve EUI
    hesaplarından çıkarıldı (ikisi iki yıl boyunca hiç veri vermemiş).

**Sonuç:** 152 elektrik sayacı → **138 geçerli**, 2 502 695 dolu okuma → **2 491 789**
temiz okuma (%93,4 doluluk).

## Veri kalitesi notları

- **Tek sayaç baskınlığı.** Soğutma suyu hacminin %69'u tek bir sayaçtan geliyordu. Bu tür
  bir baskınlık, toplamı o sayacın arızasına tamamen bağımlı kılar; herhangi bir toplam
  almadan önce payların kontrol edilmesi gerekiyor.
- **Mevsimsellik tersine dönmüştü.** Temizlik öncesi soğutma suyu–sıcaklık korelasyonu
  −0,145, buhar +0,057 idi; iki sayaç çıkarıldıktan sonra +0,821 ve −0,819 oldu. Fizikle
  çelişen bir işaret, veri kalitesi testi olarak kullanıldı.
- **Resmî tatil varsayımı.** Tatil sınıflaması, metaverideki `US/Central` saat dilimine
  dayanarak ABD federal tatilleri ile yapıldı. Sahanın hangi ülkede olduğu veride
  açıklanmamış. 16 eşleşmenin tutması ve hepsinin düşük yönlü olması varsayımı destekliyor,
  kanıtlamıyor.

## Tekrar üretim

```
# 1. veri/acik klasörüne BDG2 dosyalarını indir (yukarıdaki media.githubusercontent adresi)
#    electricity_cleaned.csv, chilledwater_cleaned.csv, steam_cleaned.csv,
#    hotwater_cleaned.csv, gas_cleaned.csv, weather.csv, metadata.csv
#    (hotwater ve gas yalnizca 01_incele.py'nin genel taramasi icin gerekli)
python -P kod/01_incele.py veri/acik
python -P kod/02_hazirla.py veri/acik
python -P kod/03_kpi.py
python -P kod/04_kirilim.py
python -P kod/05_baz.py
python -P kod/06_firsat.py
python -P kod/07_grafik.py
python -P kod/08_rapor.py
```

Ara sonuçlar `cikti/` altına JSON ve pickle olarak yazılır; `08_rapor.py` yalnızca bunları
okur, ham veriye dokunmaz.

Gereken paketler: `pandas`, `numpy`.

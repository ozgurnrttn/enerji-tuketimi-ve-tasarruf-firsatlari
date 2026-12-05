# -*- coding: utf-8 -*-
# 02_hazirla.py icinden exec edilir; K, MS, E, A, SAHA, GECERLI kapsamda.
K["sozluk"] = [
 ["timestamp", "Tarih-saat", "Saatlik damga",
  "2016-01-01 00:00 – 2017-12-31 23:00 arası <strong>kesintisiz 17 544 saat</strong>. "
  "Yaz saati geçişi damgada görünmüyor (karar 3–4).", "17 544 saat"],
 ["building_id", "Bina", "Kod",
  f"<code>Saha_kullanım_ad</code> biçiminde. Gerçek bina adı değil, veri setinin verdiği "
  f"takma ad. {SAHA} sahasının {len(MS)} binası var.", f"{len(MS)} bina"],
 ["sütun başlığı", "Sayaç", "Kod",
  "Her bina için bir sayaç sütunu. Elektrik, soğutma suyu ve buhar ayrı dosyalarda; "
  "bir binanın birden çok sayacı olabilir.", f"{K['temizlik']['sayac']} elektrik sayacı"],
 ["değer", "Tüketim", "kWh (elektrik)",
  "Saatlik tüketim. Soğutma suyu ve buharın birimi doğrulanamadığı için bu iki yakıt "
  "mutlak olarak kullanılmadı (karar 2).",
  "%.1f GWh/yıl" % (K["cerceve"]["kwh_2016"] / 1e6)],
 ["airTemperature", "Dış sıcaklık", "°C",
  "Sahanın meteoroloji istasyonundan saatlik dış hava sıcaklığı. Baz çizgisinin ana "
  "açıklayıcı değişkeni.", "%.1f – %.1f °C" % (K["hava"]["min"], K["hava"]["maks"])],
 ["sqm", "Alan büyüklüğü", "m²",
  "Bina brüt kapalı alanı. Alan başına tüketimin (EUI) paydası. Metaveride %100 dolu.",
  "%s m²" % f"{K['kapsam']['gecerli_sqm']:,}".replace(",", " ")],
 ["primaryspaceusage", "Kullanım tipi", "Kategorik",
  "EnergyStar bina tipi (ofis, eğitim, yurt, otopark…). Binalar arası kıyası anlamlı "
  "kılan tek sınıflama.", "%d tip" % MS.primaryspaceusage.reindex(GECERLI).nunique()],
 ["<em>türetildi</em>", "Çalışma takvimi", "Mantıksal",
  "Veride <strong>yok</strong>. Hafta içi medyan profilin gece tabanı ile gündüz platosu "
  "arasındaki orta noktayı geçtiği saat aralığından türetildi (karar 10).",
  "%02d:00 – %02d:00" % (K["calisma"]["baslangic"], K["calisma"]["bitis"])],
 ["<em>türetildi</em>", "Derece-saat", "°C·saat",
  "18 °C tabanına göre ısıtma (HDH) ve soğutma (CDH) derece-saati. Hava düzeltmeli "
  "kıyasın girdisi.", "taban 18 °C"],
 ["<em>türetildi</em>", "Hafta saati", "0–167",
  "Haftanın 168 saatinin her biri ayrı bir kimlik. Baz çizgisi modelinin çalışma "
  "takvimini temsil etme biçimi.", "168 dilim"],
]
K["sozluk_yok"] = [
 ["Enerji fiyatı / tarife",
  "<strong>Veride yok.</strong> Hiçbir birim fiyat, güç (talep) bedeli veya tarife bilgisi "
  "bulunmuyor. Bu yüzden tüm tasarruf tahminleri <strong>kWh cinsindendir</strong>; rapor "
  "hiçbir yerde para tutarı vermez."],
 ["Çalışma takvimi, tatil, doluluk",
  "<strong>Veride yok.</strong> Vardiya, akademik takvim, resmî tatil veya doluluk kaydı yok. "
  "Çalışma saatleri tüketimin kendisinden türetildi; yani 'bina boşken yanan yük' ölçüsü "
  "kısmen döngüsel bir çıkarıma dayanıyor."],
 ["Alt sayaç / uç kullanım kırılımı",
  "<strong>Veride yok.</strong> Bir binanın elektriğinin ne kadarı aydınlatma, ne kadarı "
  "havalandırma, soğutma veya sunucu, bilinemiyor. Tasarruf fırsatları bu yüzden uç kullanıma "
  "değil, <em>zaman örüntüsüne</em> dayandırıldı."],
 ["Bina işletme olayları",
  "<strong>Veride yok.</strong> Tadilat, kapanış, ekipman arızası veya kontrol ayarı değişikliği "
  "kaydı yok. Olağandışı dönemler bu yüzden <strong>anomali</strong> olarak adlandırılır; "
  "'arıza' veya 'israf' denmez."],
 ["İç ortam koşulları",
  "<strong>Veride yok.</strong> İç sıcaklık, CO₂ veya konfor şikâyeti kaydı yok. Bir düşüşün "
  "verimlilikten mi konfordan feragatten mi geldiği ayırt edilemez."],
 ["Sayaç kalibrasyon / değişim kaydı",
  "<strong>Veride yok.</strong> Seviye kaymaları ancak veriden tahmin edilebildi (karar 7); "
  "gerçekten sayaç mı değişti, bina mı değişti bilinmiyor."],
 ["Güç (kW) talebi ve güç faktörü",
  "<strong>Veride yok.</strong> Saatlik enerji var, anlık tepe güç yok. Tepe güç yönetiminden "
  "gelecek kazanç bu veriyle hesaplanamaz."],
]

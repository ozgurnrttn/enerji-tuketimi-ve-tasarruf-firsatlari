# -*- coding: utf-8 -*-
"""Cevrimdisi calisan gomulu SVG grafikler.  python -P kod/07_grafik.py"""
import json, pathlib
import pandas as pd, numpy as np

OUT = pathlib.Path("cikti")
HZ = json.load(open(OUT / "hazirlik.json", encoding="utf-8"))
KP = json.load(open(OUT / "kpi.json", encoding="utf-8"))
KR = json.load(open(OUT / "kirilim.json", encoding="utf-8"))
BZ = json.load(open(OUT / "baz.json", encoding="utf-8"))
FR = json.load(open(OUT / "firsat.json", encoding="utf-8"))

AC = "var(--ch-a,#8b5cf6)"; AC2 = "var(--ch-b,#22d3ee)"; AC3 = "var(--ch-c,#f472b6)"
WARN = "var(--ch-w,#fbbf24)"; YES = "var(--ch-g,#34d399)"; GRID = "var(--ch-grid,#2a2738)"
TXT = "var(--ch-tx,#b2bed6)"; TXT2 = "var(--ch-tx2,#8793ad)"; NOTR = "#4b5878"
W = 730

def svg(w, h, ic, aria):
    return (f'<svg class="grafik" viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{aria}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="Inter, system-ui, sans-serif">{ic}</svg>')

def yazi(x, y, t, boy=10, renk=None, hiza="start", kalin=False, dondur=None):
    r = renk or TXT2
    d = f' transform="rotate({dondur},{x:.1f},{y:.1f})"' if dondur else ""
    a = ' font-weight="600"' if kalin else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{boy}" fill="{r}" text-anchor="{hiza}"{a}{d}>{t}</text>'

def izgara(x0, x1, y0, y1, n, enb, enk=0, bicim="{:.0f}", birim="", onek=""):
    p = []
    for i in range(n + 1):
        v = enk + (enb - enk) * i / n
        y = y1 - (y1 - y0) * i / n
        p.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(yazi(x0 - 6, y + 3.2, onek + bicim.format(v).replace(".", ",") + birim, 9, TXT2, "end"))
    return "".join(p)

def tr(x, ond=0):
    return f"{x:,.{ond}f}".replace(",", " ").replace(".", ",")

def kutu(x, y, w, h, renk, rx=3, op=None):
    o = f' opacity="{op}"' if op is not None else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w,0.1):.1f}" '
            f'height="{max(h,0.1):.1f}" rx="{rx}" fill="{renk}"{o}/>')

def cizgi(pts, renk, kal=2, kesik=None):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    k = f' stroke-dasharray="{kesik}"' if kesik else ""
    return (f'<polyline points="{d}" fill="none" stroke="{renk}" stroke-width="{kal}" '
            f'stroke-linejoin="round" stroke-linecap="round"{k}/>')

def lejant(ogeler, x, y, bosluk=150):
    p = []
    for i, (ad, renk) in enumerate(ogeler):
        cx = x + i * bosluk
        p.append(kutu(cx, y - 9, 11, 11, renk, 2.5))
        p.append(yazi(cx + 16, y, ad, 10, TXT))
    return "".join(p)

G = {}
GUN_KISA = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

# ================================================================ 1) aylik tuketim + sicaklik
def g_ay():
    s = KR["ay"]; x0, x1, y0, y1 = 48, 690, 36, 250
    gw = (x1 - x0) / len(s)
    enb = max(r["gwh"] for r in s) * 1.18
    sic = [r["sic"] for r in s]
    smin, smax = min(sic) - 3, max(sic) + 3
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}", " GWh")]
    for i, r in enumerate(s):
        h = (y1 - y0) * r["gwh"] / enb
        renk = AC if r["yil"] == 2016 else AC2
        p.append(kutu(x0 + i * gw + gw * .17, y1 - h, gw * .66, h, renk, 2.5))
        if r["ayno"] in (1, 7):
            p.append(yazi(x0 + i * gw + gw / 2, y1 + 15, r["etiket"], 9, TXT2, "middle"))
    pts = [(x0 + i * gw + gw / 2, y1 - (y1 - y0) * (r["sic"] - smin) / (smax - smin))
           for i, r in enumerate(s)]
    p.append(cizgi(pts, WARN, 2))
    for i, (x, y) in enumerate(pts):
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="{WARN}"/>')
    for v in (0, 20):
        yy = y1 - (y1 - y0) * (v - smin) / (smax - smin)
        p.append(yazi(x1 + 6, yy + 3.2, f"{v} °C", 9, WARN))
    p.append(lejant([("2016", AC), ("2017", AC2), ("Ortalama dış sıcaklık (sağ eksen)", WARN)],
                    x0, y1 + 36, 100))
    p.append(yazi(x0, y0 - 12, "Aylık elektrik tüketimi ve dış sıcaklık", 11, TXT, kalin=True))
    return svg(W, 300, "".join(p), "Aylık tüketim ve sıcaklık")

# ================================================================ 2) saatlik profil
def g_saat():
    s = KR["saat"]; x0, x1, y0, y1 = 52, 640, 40, 250
    gw = (x1 - x0) / 23
    enb = max(max(r["yaz"], r["hafta_ici"]) for r in s) * 1.14
    p = [izgara(x0, x1, y0, y1, 5, enb, 0, "{:.0f}", " MWh")]
    seri = [("yaz", AC3, "Yaz, hafta içi"), ("kis", AC2, "Kış, hafta içi"),
            ("hafta_sonu", NOTR, "Hafta sonu")]
    uc = []
    for anah, renk, ad in seri:
        pts = [(x0 + i * gw, y1 - (y1 - y0) * r[anah] / enb) for i, r in enumerate(s)]
        p.append(cizgi(pts, renk, 2.2))
        uc.append([pts[-1][1], ad, renk])
    uc.sort()
    for i in range(1, len(uc)):              # etiketleri dikeyde ayir
        if uc[i][0] - uc[i - 1][0] < 13:
            uc[i][0] = uc[i - 1][0] + 13
    for yy, ad, renk in uc:
        p.append(yazi(x1 + 7, yy + 3.2, ad, 9.5, renk))
    for i in range(0, 24, 3):
        p.append(yazi(x0 + i * gw, y1 + 15, f"{i:02d}", 9, TXT2, "middle"))
    cb, ce = HZ["calisma"]["baslangic"], HZ["calisma"]["bitis"]
    p.insert(1, kutu(x0 + cb * gw, y0, (ce - cb) * gw, y1 - y0, AC, 0, 0.07))
    p.append(yazi(x0 + (cb + ce) / 2 * gw, y0 + 13,
                  f"türetilmiş çalışma saatleri {cb:02d}–{ce:02d}", 9, TXT2, "middle"))
    p.append(yazi(x0, y0 - 14, "Günün saatine göre medyan yük", 11, TXT, kalin=True))
    p.append(yazi(x0, y1 + 34, "Gece tabanı yıllık tüketimin %" +
                  tr(KP["ozet"]["taban_pay"], 1) + "'ini oluşturuyor: eğri hiç dibe inmiyor.",
                  10, TXT2))
    return svg(W, 290, "".join(p), "Saatlik yük profili")

# ================================================================ 3) 168 saatlik isi haritasi
def g_isi():
    d = KR["isi"]["deger"]; x0, y0 = 54, 48
    hw, hh = 26, 25
    enk, enb = KR["isi"]["min"], KR["isi"]["maks"]
    p = []
    for g in range(7):
        p.append(yazi(x0 - 8, y0 + g * hh + hh / 2 + 3.5, GUN_KISA[g], 9.5, TXT2, "end"))
        for s in range(24):
            v = d[g * 24 + s]
            t = (v - enk) / (enb - enk)
            p.append(f'<rect x="{x0+s*hw:.1f}" y="{y0+g*hh:.1f}" width="{hw-1.5}" '
                     f'height="{hh-1.5}" rx="2.5" fill="{AC}" opacity="{0.10+0.90*t:.3f}"/>')
    for s in range(0, 24, 2):
        p.append(yazi(x0 + s * hw + hw / 2, y0 - 8, f"{s:02d}", 9, TXT2, "middle"))
    ly = y0 + 7 * hh + 24
    for i in range(34):
        p.append(f'<rect x="{x0+i*7:.1f}" y="{ly}" width="7" height="10" fill="{AC}" '
                 f'opacity="{0.10+0.90*i/33:.3f}"/>')
    p.append(yazi(x0 - 8, ly + 9, tr(enk, 1), 9, TXT2, "end"))
    p.append(yazi(x0 + 34 * 7 + 7, ly + 9, tr(enb, 1) + " MWh/saat", 9, TXT2))
    p.append(yazi(x0, 22, "Haftanın 168 saati — medyan yük", 11, TXT, kalin=True))
    return svg(W, ly + 34, "".join(p), "Haftalık ısı haritası")

# ================================================================ 4) sicaklik bantlari
def g_sicaklik():
    s = KR["sicaklik"]; x0, x1, y0, y1 = 52, 600, 40, 250
    gw = (x1 - x0) / len(s)
    enb = max(r["mesai_mwh"] or 0 for r in s) * 1.16
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}", " MWh")]
    for i, r in enumerate(s):
        cx = x0 + i * gw
        for j, (anah, renk) in enumerate([("mesai_mwh", AC), ("dmesai_mwh", AC2)]):
            v = r[anah]
            if v is None: continue
            h = (y1 - y0) * v / enb
            p.append(kutu(cx + gw * (.12 + j * .40), y1 - h, gw * .36, h, renk, 2.5))
        p.append(yazi(cx + gw / 2, y1 + 14, r["band"], 8.5, TXT2, "middle"))
        p.append(yazi(cx + gw / 2, y1 + 25, f"%{tr(r['pay'],1)}", 8, NOTR, "middle"))
    d = KR["donus"]
    i = [j for j, r in enumerate(s) if r["band"] == d["band"]][0]
    p.append(f'<line x1="{x0+i*gw+gw/2:.1f}" y1="{y0-6}" x2="{x0+i*gw+gw/2:.1f}" '
             f'y2="{y1}" stroke="{WARN}" stroke-width="1.4" stroke-dasharray="4 3"/>')
    p.append(yazi(x0 + i * gw + gw / 2 + 6, y0 - 1, "en düşük mesai dışı yük", 9, WARN))
    p.append(lejant([("Mesai içi", AC), ("Mesai dışı", AC2)], x0, y1 + 46, 110))
    p.append(yazi(x0, y0 - 16, "Dış sıcaklık bandına göre ortalama yük (°C)", 11, TXT, kalin=True))
    p.append(yazi(x0 + 250, y1 + 46, "altta: o bandın yıl içindeki saat payı", 9, NOTR))
    return svg(W, 300, "".join(p), "Sıcaklık bantlarına göre yük")

# ================================================================ 5) yakit mevsimselligi (once/sonra)
def g_yakit():
    y = HZ["yakit"]; x0, x1, y0, y1 = 52, 620, 44, 210
    gw = (x1 - x0) / 12
    p = []
    seri = [("chilledwater", "Soğutma suyu", AC2), ("steam", "Buhar", AC3)]
    enb = max(max(y[k]["aylik"]) for k, _, _ in seri) * 1.15
    p.append(izgara(x0, x1, y0, y1, 3, enb, 0, "{:.1f}", "×"))
    for k, ad, renk in seri:
        pts = [(x0 + i * gw + gw / 2, y1 - (y1 - y0) * v / enb) for i, v in enumerate(y[k]["aylik"])]
        p.append(cizgi(pts, renk, 2.3))
        p.append(yazi(pts[-1][0] + 7, pts[-1][1] + 3.2, ad, 9.5, renk))
    for i, ad in enumerate(["O", "Ş", "M", "N", "M", "H", "T", "A", "E", "E", "K", "A"]):
        p.append(yazi(x0 + i * gw + gw / 2, y1 + 15, ad, 9, TXT2, "middle"))
    p.append(yazi(x0, y0 - 16, "Soğutma ve buharın aylık şekli — iki bozuk sayaç çıkarıldıktan sonra",
                  11, TXT, kalin=True))
    k1 = y["chilledwater"]; k2 = y["steam"]
    p.append(yazi(x0, y1 + 36, "Sıcaklıkla korelasyon — soğutma suyu: " +
                  f"{tr(k1['sic_kor_once'],3)} → {tr(k1['sic_kor'],3)}   ·   buhar: " +
                  f"{tr(k2['sic_kor_once'],3)} → {tr(k2['sic_kor'],3)}", 10, TXT))
    p.append(yazi(x0, y1 + 52, "Her dosyadan tek bir sayaç çıkarıldı. Öncesinde kampüsün "
                  "mevsimselliği tersine görünüyordu.", 10, WARN))
    return svg(W, 275, "".join(p), "Yakıt mevsimselliği")

# ================================================================ 6) model karsilastirma
def g_uyum():
    n = BZ["naif"]; m = BZ["model"]["dis_uyum"]
    s = [("Sabit ortalama", n["sabit"]["cvrmse"], NOTR),
         ("Yalnızca takvim", n["sadece_takvim"]["cvrmse"], AC3),
         ("Yalnızca sıcaklık", n["sadece_sicaklik"]["cvrmse"], WARN),
         ("Takvim + sıcaklık (TOWT)", m["cvrmse"], YES)]
    x0, y0 = 210, 46; bw = 440; bh = 30
    enb = max(v for _, v, _ in s) * 1.22
    p = []
    for i, (ad, v, renk) in enumerate(s):
        yy = y0 + i * (bh + 15)
        p.append(kutu(x0, yy, bw * v / enb, bh, renk, 3))
        p.append(yazi(x0 - 10, yy + bh / 2 + 4, ad, 10.5, TXT, "end"))
        p.append(yazi(x0 + bw * v / enb + 8, yy + bh / 2 + 4, f"%{tr(v,1)}", 10.5, renk, kalin=True))
    ye = y0 + 4 * (bh + 15)
    xe = x0 + bw * 30 / enb
    p.append(f'<line x1="{xe:.1f}" y1="{y0-10}" x2="{xe:.1f}" y2="{ye-6}" stroke="{AC3}" '
             f'stroke-width="1.4" stroke-dasharray="4 3"/>')
    p.append(yazi(xe - 6, y0 - 14, "ASHRAE G14 eşiği %30", 9, AC3, "end"))
    p.append(yazi(20, 24, "2017'de sınandığında hata (CVRMSE, düşük iyi)", 11, TXT, kalin=True))
    p.append(yazi(20, ye + 16, "Takvim ve sıcaklık birlikte, tek başına her birinin "
                  "hatasını yarıdan fazla düşürüyor.", 10, TXT2))
    return svg(W, ye + 32, "".join(p), "Model karşılaştırması")

# ================================================================ 7) gunluk sapma serisi
def g_artik():
    s = BZ["gunluk"]; x0, x1, y0, y1 = 48, 700, 40, 220
    gw = (x1 - x0) / len(s)
    enb = max(20, max(abs(r["sapma"]) for r in s))
    orta = (y0 + y1) / 2
    p = []
    for v in (-20, -10, 0, 10, 20):
        if abs(v) > enb: continue
        yy = orta - (y1 - y0) / 2 * v / enb
        p.append(f'<line x1="{x0}" y1="{yy:.1f}" x2="{x1}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(yazi(x0 - 6, yy + 3.2, f"%{v:+d}" if v else "0", 9, TXT2, "end"))
    for i, r in enumerate(s):
        v = r["sapma"]
        h = (y1 - y0) / 2 * abs(v) / enb
        renk = AC3 if v > 15 else (AC2 if v < -15 else NOTR)
        p.append(kutu(x0 + i * gw, orta - h if v > 0 else orta, max(gw, .9), h, renk, 0))
    for yil, i in [("2016", 0), ("2017", 366)]:
        p.append(yazi(x0 + i * gw + 4, y1 + 15, yil, 9.5, TXT2))
    p.append(f'<line x1="{x0+366*gw:.1f}" y1="{y0}" x2="{x0+366*gw:.1f}" y2="{y1}" '
             f'stroke="{GRID}" stroke-width="1.5" stroke-dasharray="3 3"/>')
    p.append(yazi(x0, y0 - 14, "Günlük tüketimin baz çizgisinden sapması", 11, TXT, kalin=True))
    o = BZ["gunluk_ozet"]
    p.append(yazi(x0, y1 + 34, f"731 günün {o['asiri_gun']}'ü ±%15 bandının dışında. "
                  f"Günlerin %90'ı %{tr(o['p5'],1)} ile %{tr(o['p95'],1)} arasında.", 10, TXT2))
    return svg(W, 275, "".join(p), "Günlük baz çizgisi sapması")

# ================================================================ 8) olagandisi donemler
def g_donem():
    s = BZ["donem"]["ilk"][:10]
    x0, y0 = 250, 46; bw = 400; bh = 24
    enb = max(abs(r["sapma_mwh"]) for r in s) * 1.18
    p = []
    for i, r in enumerate(s):
        yy = y0 + i * (bh + 11)
        v = abs(r["sapma_mwh"]); w = bw * v / enb
        renk = YES if r["tatil"] else (AC3 if r["yon"] == "yüksek" else AC2)
        p.append(kutu(x0, yy, w, bh, renk, 3))
        et = r["baslangic"][:10] + f"  ({r['saat']} sa)"
        p.append(yazi(x0 - 10, yy + bh / 2 + 4, et, 9.5, TXT, "end"))
        lbl = r["tatil"] if r["tatil"] else ("açıklanamayan" if r["yon"] == "yüksek" else "açıklanamayan")
        p.append(yazi(x0 + w + 8, yy + bh / 2 + 4, f"{tr(v,0)} MWh · {lbl}", 9.5, renk))
    ye = y0 + len(s) * (bh + 11)
    p.append(yazi(20, 24, "En büyük on olağandışı dönem", 11, TXT, kalin=True))
    d = BZ["donem"]
    p.append(lejant([("Resmî tatil", YES), ("Beklenenden yüksek", AC3), ("Beklenenden düşük", AC2)],
                    20, ye + 18, 150))
    p.append(yazi(20, ye + 40, f"{d['sayi']} dönemin {d['tatil_aciklanan']}'sı resmî tatille "
                  f"açıklanıyor ve hepsi düşük yönlü; {d['yuksek']} yüksek dönemin hiçbiri tatile "
                  f"denk gelmiyor.", 10, TXT2))
    return svg(W, ye + 54, "".join(p), "Olağandışı dönemler")

# ================================================================ 9) bina dagilimi
def g_bina():
    s = KR["bina"][:14]
    x0, y0 = 196, 44; bw = 400; bh = 22
    enb = max(r["gwh"] for r in s) * 1.2
    p = []
    for i, r in enumerate(s):
        yy = y0 + i * (bh + 9)
        w = bw * r["gwh"] / enb
        renk = AC3 if (r["nolr"] or 0) > 80 else AC
        p.append(kutu(x0, yy, w, bh, renk, 3))
        p.append(yazi(x0 - 10, yy + bh / 2 + 4, r["ad"][:26], 9.5, TXT, "end"))
        p.append(yazi(x0 + w + 8, yy + bh / 2 + 4,
                      f"{tr(r['gwh'],1)} GWh · %{tr(r['pay'],1)} · NOLR %{tr(r['nolr'] or 0,0)}",
                      9, TXT2))
    ye = y0 + len(s) * (bh + 9)
    o = KR["bina_ozet"]
    p.append(yazi(20, 24, "En çok tüketen 14 bina", 11, TXT, kalin=True))
    p.append(yazi(20, ye + 16, f"En büyük {o['ilk10_sayi']} bina ({len(KR['bina'])//1} değil, "
                  f"{o['sayi']} binanın {o['ilk10_sayi']}'i) kampüs tüketiminin "
                  f"%{tr(o['ilk10_pay'],1)}'ini taşıyor.", 10, TXT2))
    p.append(yazi(20, ye + 32, "Pembe: boş saat yük oranı %80'in üzerinde.", 10, AC3))
    return svg(W, ye + 46, "".join(p), "Bina bazında tüketim")

# ================================================================ 10) kullanim tipi EUI
def g_tip():
    s = [r for r in KR["tip"] if r["bina"] >= 3][:9]
    x0, x1, y0, y1 = 150, 620, 44, 300
    bh = (y1 - y0) / len(s)
    enb = max(r["eui_med"] for r in s) * 1.2
    p = []
    for i, r in enumerate(s):
        yy = y0 + i * bh + 4
        w = (x1 - x0) * r["eui_med"] / enb
        p.append(kutu(x0, yy, w, bh - 12, AC, 3))
        ad = r["tip"].replace("Entertainment/public assembly", "Etkinlik/toplanma") \
                     .replace("Lodging/residential", "Yurt/konut") \
                     .replace("Manufacturing/industrial", "Üretim/sanayi") \
                     .replace("Public services", "Kamu hizmeti").replace("Office", "Ofis") \
                     .replace("Education", "Eğitim").replace("Healthcare", "Sağlık") \
                     .replace("Parking", "Otopark").replace("Services", "Hizmet")
        p.append(yazi(x0 - 10, yy + (bh - 12) / 2 + 4, f"{ad} ({r['bina']})", 9.5, TXT, "end"))
        p.append(yazi(x0 + w + 8, yy + (bh - 12) / 2 + 4,
                      f"{r['eui_med']} kWh/m² · %{tr(r['pay'],1)} pay · NOLR %{tr(r['nolr_med'],0)}",
                      9, TXT2))
    p.append(yazi(20, 24, "Kullanım tipine göre medyan EUI", 11, TXT, kalin=True))
    p.append(yazi(20, y1 + 14, "Parantez içinde bina sayısı. Üçten az binası olan tipler çıkarıldı.",
                  9.5, NOTR))
    return svg(W, y1 + 28, "".join(p), "Kullanım tipine göre EUI")

# ================================================================ 11) NOLR dagilimi
def g_nolr():
    import math
    B = KR["nolr"]; x0, x1, y0, y1 = 56, 660, 44, 250
    # dagilim histogrami
    kes = list(range(0, 110, 10))
    say = [0] * (len(kes) - 1)
    for r in KR["bina"]:
        pass
    # tum binalar icin yeniden: kirilim.json'da yalnizca ilk 15 var -> pickle'dan
    S = pd.read_pickle(OUT / "sayac.pkl")
    gunduz = S[(S.index.hour.isin(range(11, 16))) & (S.index.dayofweek < 5)].median()
    bos = S[(S.index.hour <= 4) | (S.index.hour >= 22) | (S.index.dayofweek >= 5)].median()
    nl = (bos / gunduz * 100).dropna()
    for v in nl:
        i = min(int(v // 10), len(say) - 1)
        if i >= 0: say[i] += 1
    gw = (x1 - x0) / len(say)
    enb = max(say) * 1.2
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}", " bina")]
    for i, v in enumerate(say):
        h = (y1 - y0) * v / enb
        renk = AC3 if kes[i] >= 80 else AC
        p.append(kutu(x0 + i * gw + gw * .14, y1 - h, gw * .72, h, renk, 2.5))
        if v: p.append(yazi(x0 + i * gw + gw / 2, y1 - h - 5, str(v), 9, TXT2, "middle"))
        p.append(yazi(x0 + i * gw + gw / 2, y1 + 15, f"{kes[i]}", 9, TXT2, "middle"))
    for v, ad, renk in [(B["med"], f"medyan %{tr(B['med'],1)}", WARN), (70, "hedef %70", YES)]:
        xx = x0 + (x1 - x0) * v / 100
        p.append(f'<line x1="{xx:.1f}" y1="{y0-4}" x2="{xx:.1f}" y2="{y1}" stroke="{renk}" '
                 f'stroke-width="1.4" stroke-dasharray="4 3"/>')
        p.append(yazi(xx, y0 - 9, ad, 9, renk, "middle"))
    p.append(yazi(20, 24, "Boş saat yük oranı (NOLR) dağılımı", 11, TXT, kalin=True))
    p.append(yazi(20, y1 + 34, f"Pembe: %80 üzerindeki {B['yuksek']} bina. Bunlar kampüs "
                  f"tüketiminin %{tr(B['yuksek_pay'],1)}'ini oluşturuyor.", 10, TXT2))
    return svg(W, y1 + 48, "".join(p), "NOLR dağılımı")

# ================================================================ 12) saha kiyasi
def g_kiyas():
    s = KR["kiyas"]; x0, y0 = 110, 44; bw = 420; bh = 19
    enb = max(r["eui"] for r in s) * 1.2
    p = []
    for i, r in enumerate(s):
        yy = y0 + i * (bh + 7)
        w = bw * r["eui"] / enb
        vur = r["saha"] == "Hog"
        p.append(kutu(x0, yy, w, bh, AC if vur else NOTR, 3))
        p.append(yazi(x0 - 10, yy + bh / 2 + 4, r["saha"], 9.5, TXT if vur else TXT2, "end", vur))
        p.append(yazi(x0 + w + 8, yy + bh / 2 + 4,
                      f"{tr(r['eui'],1)} kWh/m² · {r['bina']} bina", 9, AC if vur else TXT2))
    ye = y0 + len(s) * (bh + 7)
    o = KR["kiyas_ozet"]
    p.append(yazi(20, 24, "Aynı veri setindeki 14 sahanın EUI'si", 11, TXT, kalin=True))
    p.append(yazi(20, ye + 16, f"Hog, {o['saha']} sahanın {o['hog_sira']}. sırasında; "
                  f"medyan {tr(o['medyan_eui'],1)} kWh/m². Sahalar farklı iklim ve kullanım "
                  f"karışımına sahip: bu bir sıralama değil, bağlamdır.", 10, TXT2))
    return svg(W, ye + 30, "".join(p), "Saha karşılaştırması")

# ================================================================ 13) firsatlar
def g_firsat():
    s = [f for f in FR["firsat"] if f["gwh"] > 0]
    x0, y0 = 230, 48; bw = 380; bh = 26
    enb = max(f["ust_gwh"] for f in s) * 1.25
    p = []
    for i, f in enumerate(s):
        yy = y0 + i * (bh + 20)
        xa = x0 + bw * f["alt_gwh"] / enb
        xu = x0 + bw * f["ust_gwh"] / enb
        xm = x0 + bw * f["gwh"] / enb
        p.append(kutu(xa, yy + bh / 2 - 4, max(xu - xa, 1), 8, AC2, 4, 0.33))
        p.append(f'<line x1="{xm:.1f}" y1="{yy+2}" x2="{xm:.1f}" y2="{yy+bh-2}" '
                 f'stroke="{AC2}" stroke-width="3"/>')
        p.append(yazi(x0 - 10, yy + bh / 2 + 4, f"{f['no']}. " + f["baslik"][:30], 9.5, TXT, "end"))
        p.append(yazi(x0 + bw + 10, yy + bh / 2 + 4,
                      f"{tr(f['gwh'],2)} GWh · %{tr(f['pay'],2)}", 9.5, AC2))
        p.append(yazi(x0 - 10, yy + bh / 2 + 16, f"zorluk: {f['zorluk']}", 8.5, NOTR, "end"))
    ye = y0 + len(s) * (bh + 20)
    t = FR["toplam"]
    p.append(yazi(20, 26, "Sayısallaştırılabilen tasarruf fırsatları", 11, TXT, kalin=True))
    p.append(yazi(20, ye + 12, f"Toplam {tr(t['gwh'],2)} GWh/yıl "
                  f"({tr(t['alt'],2)}–{tr(t['ust'],2)} GWh), kampüs tüketiminin "
                  f"%{tr(t['pay'],1)}'i. Çubuk alt–üst aralığı, dikey çizgi orta tahmindir.",
                  10, TXT2))
    p.append(yazi(20, ye + 28, "4 ve 5 numaralı kalemler bilerek kWh iddia etmiyor; "
                  "bu grafikte yer almıyorlar.", 10, WARN))
    return svg(W, ye + 42, "".join(p), "Tasarruf fırsatları")

# ================================================================ 14) ornek hafta (baz cizgisi)
def g_hafta():
    R = pd.read_pickle(OUT / "artik.pkl")
    d = R.loc["2017-07-10":"2017-07-16"]
    x0, x1, y0, y1 = 52, 660, 44, 230
    n = len(d); gw = (x1 - x0) / max(n - 1, 1)
    enb = float(max(d.kwh.max(), d.beklenen.max())) / 1000 * 1.14
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}", " MWh")]
    for anah, renk, ad, kal in [("beklenen", WARN, "Baz çizgisi tahmini", 1.8),
                                ("kwh", AC2, "Gerçekleşen", 2.2)]:
        pts = [(x0 + i * gw, y1 - (y1 - y0) * (v / 1000) / enb)
               for i, v in enumerate(d[anah].values)]
        p.append(cizgi(pts, renk, kal, "5 3" if anah == "beklenen" else None))
    for g in range(7):
        xx = x0 + g * 24 * gw
        if g: p.append(f'<line x1="{xx:.1f}" y1="{y0}" x2="{xx:.1f}" y2="{y1}" '
                       f'stroke="{GRID}" stroke-width="1"/>')
        p.append(yazi(xx + 12 * gw, y1 + 15, GUN_KISA[g], 9, TXT2, "middle"))
    p.append(lejant([("Gerçekleşen", AC2), ("Baz çizgisi tahmini", WARN)], x0, y1 + 38, 140))
    p.append(yazi(x0, y0 - 14, "Örnek hafta: 10–16 Temmuz 2017", 11, TXT, kalin=True))
    return svg(W, y1 + 54, "".join(p), "Örnek hafta baz çizgisi")

# ================================================================ 15) mevsim taban/tepe
def g_mevsim():
    s = KR["mevsim"]; x0, x1, y0, y1 = 56, 560, 44, 230
    gw = (x1 - x0) / len(s)
    enb = max(r["tepe_mwh"] for r in s) * 1.2
    p = [izgara(x0, x1, y0, y1, 4, enb, 0, "{:.0f}", " MWh")]
    for i, r in enumerate(s):
        cx = x0 + i * gw
        for j, (anah, renk, ad) in enumerate([("taban_mwh", AC2, "Gece tabanı"),
                                              ("tepe_mwh", AC, "Gündüz tepesi")]):
            h = (y1 - y0) * r[anah] / enb
            p.append(kutu(cx + gw * (.14 + j * .38), y1 - h, gw * .34, h, renk, 2.5))
            p.append(yazi(cx + gw * (.31 + j * .38), y1 - h - 5, tr(r[anah], 1), 9, renk, "middle"))
        p.append(yazi(cx + gw / 2, y1 + 15, r["mevsim"], 10, TXT, "middle"))
        p.append(yazi(cx + gw / 2, y1 + 28, f"{tr(r['ort_sic'],1)} °C · %{tr(r['pay'],1)}",
                      8.5, NOTR, "middle"))
    p.append(lejant([("Gece tabanı (hafta içi 00–04)", AC2), ("Gündüz tepesi", AC)],
                    x0, y1 + 50, 210))
    p.append(yazi(x0, y0 - 14, "Mevsime göre taban ve tepe yük", 11, TXT, kalin=True))
    k = [r for r in s if r["mevsim"] == "Kış"][0]; y = [r for r in s if r["mevsim"] == "Yaz"][0]
    p.append(yazi(x1 + 14, y0 + 20, "Yazın gece tabanı", 9.5, WARN))
    p.append(yazi(x1 + 14, y0 + 34, f"kışa göre %{tr((y['taban_mwh']/k['taban_mwh']-1)*100,0)}", 9.5, WARN))
    p.append(yazi(x1 + 14, y0 + 48, "daha yüksek.", 9.5, WARN))
    return svg(W, y1 + 66, "".join(p), "Mevsimsel taban ve tepe")

# ================================================================ 16) temizlik akisi
def g_temizlik():
    t = HZ["temizlik"]; x0, x1, y0 = 20, 700, 40
    adim = [("Ham hücre (152 sayaç × 17 544 saat)", t["hucre"], NOTR),
            ("Dosyada dolu ölçüm", t["ham_olcum"], AC),
            ("Donmuş sayaç okuması çıkarıldı", t["ham_olcum"] - t["donuk"], AC),
            ("Aşırı uç okuma çıkarıldı", t["temiz_olcum"], AC2)]
    enb = adim[0][1]; bh = 30
    p = []
    for i, (ad, v, renk) in enumerate(adim):
        yy = y0 + i * (bh + 16)
        w = (x1 - x0 - 370) * v / enb
        p.append(kutu(x0 + 230, yy, w, bh, renk, 3))
        p.append(yazi(x0 + 222, yy + bh / 2 + 4, ad, 9.5, TXT, "end"))
        p.append(yazi(x0 + 230 + w + 8, yy + bh / 2 + 4,
                      f"{tr(v,0)}  (%{tr(v/enb*100,1)})", 9.5, renk))
    ye = y0 + len(adim) * (bh + 16)
    p.append(yazi(x0, 24, "Temizlik adımları", 11, TXT, kalin=True))
    p.append(yazi(x0, ye + 10, f"Toplam {tr(t['cikarilan'],0)} ölçüm çıkarıldı "
                  f"(dolu ölçümlerin %{tr(t['cikarilan']/t['ham_olcum']*100,2)}'i). "
                  f"Elektrikte sıfır ve negatif değer hiç yok.", 10, TXT2))
    p.append(yazi(x0, ye + 26, f"Ayrıca {HZ['kapsam']['elenen']} sayaç %80 kapsam eşiğini "
                  f"geçemediği için yıllık hesaplardan tamamen çıkarıldı.", 10, TXT2))
    return svg(W, ye + 40, "".join(p), "Temizlik akışı")

for ad, fn in [("ay", g_ay), ("saat", g_saat), ("isi", g_isi), ("sicaklik", g_sicaklik),
               ("yakit", g_yakit), ("uyum", g_uyum), ("artik", g_artik), ("donem", g_donem),
               ("bina", g_bina), ("tip", g_tip), ("nolr", g_nolr), ("kiyas", g_kiyas),
               ("firsat", g_firsat), ("hafta", g_hafta), ("mevsim", g_mevsim),
               ("temizlik", g_temizlik)]:
    G[ad] = fn()

json.dump(G, open(OUT / "grafik.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok", len(G), "grafik")

# -*- coding: utf-8 -*-
"""Kullandigim LaTeX alt kumesini cevrimdisi HTML'e cevirir (KaTeX gerekmez)."""
import re

SEMBOL = {
    r"\beta": "β", r"\rho": "ρ", r"\Delta": "Δ", r"\partial": "∂", r"\alpha": "α",
    r"\times": " × ", r"\in": " ∈ ", r"\cdot": "·", r"\pm": "±", r"\leq": " ≤ ",
    r"\geq": " ≥ ", r"\approx": " ≈ ", r"\sigma": "σ",
}

def _kume(s, i):
    """s[i] == '{' kabul eder; eslesen kapanisa kadar iceri dondurur, yeni indeksle."""
    assert s[i] == "{"
    d = 0
    for j in range(i, len(s)):
        if s[j] == "{": d += 1
        elif s[j] == "}":
            d -= 1
            if d == 0:
                return s[i + 1:j], j + 1
    return s[i + 1:], len(s)

def cevir(s):
    out = []
    i = 0
    while i < len(s):
        if s.startswith(r"\dfrac", i) or s.startswith(r"\frac", i):
            i += 6 if s.startswith(r"\dfrac", i) else 5
            while i < len(s) and s[i] == " ": i += 1
            pay, i = _kume(s, i)
            while i < len(s) and s[i] == " ": i += 1
            payda, i = _kume(s, i)
            out.append(f'<span class="kesir"><span class="pay">{cevir(pay)}</span>'
                       f'<span class="payda">{cevir(payda)}</span></span>')
            continue
        if s.startswith(r"\sum", i):
            i += 4
            alt = ust = ""
            if i < len(s) and s[i] == "_":
                i += 1
                if s[i] == "{": alt, i = _kume(s, i)
                else: alt, i = s[i], i + 1
            if i < len(s) and s[i] == "^":
                i += 1
                if s[i] == "{": ust, i = _kume(s, i)
                else: ust, i = s[i], i + 1
            out.append(f'<span class="toplam"><span class="ust">{cevir(ust)}</span>'
                       f'<span class="sig">∑</span>'
                       f'<span class="alt">{cevir(alt)}</span></span>')
            continue
        for kom, etiket in ((r"\mathrm", None), (r"\text", None), (r"\operatorname", None)):
            if s.startswith(kom, i):
                i += len(kom)
                ic, i = _kume(s, i)
                out.append(f'<span class="duz">{cevir(ic)}</span>')
                break
        else:
            if s.startswith(r"\left", i): i += 5; continue
            if s.startswith(r"\right", i): i += 6; continue
            if s.startswith(r"\quad", i): out.append("&nbsp;&nbsp;&nbsp;"); i += 5; continue
            if s.startswith(r"\;", i): out.append("&nbsp;"); i += 2; continue
            if s.startswith(r"\,", i): out.append("&thinsp;"); i += 2; continue
            if s.startswith(r"\max", i): out.append('<span class="duz">maks</span>'); i += 4; continue
            if s.startswith(r"\min", i): out.append('<span class="duz">min</span>'); i += 4; continue
            if s.startswith(r"\bar", i):
                i += 4; ic, i = _kume(s, i)
                out.append(f'<span class="ustcizgi">{cevir(ic)}</span>'); continue
            bulundu = False
            for k, v in SEMBOL.items():
                if s.startswith(k, i):
                    out.append(v); i += len(k); bulundu = True; break
            if bulundu: continue
            c = s[i]
            if c == "_":
                i += 1
                if i < len(s) and s[i] == "{": ic, i = _kume(s, i)
                else: ic, i = s[i], i + 1
                out.append(f"<sub>{cevir(ic)}</sub>"); continue
            if c == "^":
                i += 1
                if i < len(s) and s[i] == "{": ic, i = _kume(s, i)
                else: ic, i = s[i], i + 1
                out.append(f"<sup>{cevir(ic)}</sup>"); continue
            if c == "{" :
                ic, i = _kume(s, i); out.append(cevir(ic)); continue
            if c == "}":
                i += 1; continue
            if c == "\\":
                i += 1; continue
            out.append("−" if c == "-" else c); i += 1
    return "".join(out)

def formul(s, blok=True):
    h = cevir(s)
    k = "formul" if blok else "formul satirici"
    return f'<span class="{k}">{h}</span>'

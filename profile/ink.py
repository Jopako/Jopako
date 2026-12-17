"""Paleta, letras e ferramentas de desenho usadas pelos dois geradores.

As letras viram contornos (glyphs.json), entao o resultado e igual em qualquer
computador ou celular, sem depender das fontes instaladas.
"""
import json
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
GLYPHS = json.loads((OUT / "glyphs.json").read_text(encoding="utf-8"))

INK = "#10243E"     # azul-tinta, fundo dos cards
DEEP = "#081226"    # mar a noite
SUN = "#FFBF1F"     # sol
SAND = "#FFF3D1"    # texto sobre azul
SEA = "#2E9CBA"     # mar de dia
EMBER = "#F0603A"   # brasa, fim de tarde
MIST = "#A9BDCF"    # texto secundario
LINE = "#2B4565"    # divisorias

# fontes: "d" = titulo, "t" = texto, "b" = negrito, "m" = codigo
def measure(s, size, font="t", ls=0):
    g = GLYPHS[font]
    return sum(g[c][0] * size / 1000 + ls for c in s if c in g)


def wrap(s, size, width, font="t", max_lines=None):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and measure(trial, size, font) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = fit(lines[-1] + " ...", size, width, font)
    return lines


def fit(s, size, width, font="t"):
    """Corta o texto com reticencias se nao couber."""
    if measure(s, size, font) <= width:
        return s
    s = s.removesuffix("...").rstrip()
    while s and measure(s + "...", size, font) > width:
        s = s[:-1].rstrip()
    return s + "..."


class Canvas:
    def __init__(self, w, h, title, radius=16):
        self.w, self.h, self.title, self.radius = w, h, title, radius
        self.body, self.defs, self.used, self.css = [], [], set(), []

    def add(self, *parts):
        self.body.extend(parts)

    def rect(self, x, y, w, h, fill, rx=0, extra=""):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" {extra}/>')

    def text(self, x, y, s, size, fill=SAND, font="t", anchor="start", ls=0):
        self.add(self.text_svg(x, y, s, size, fill, font, anchor, ls))

    def text_svg(self, x, y, s, size, fill=SAND, font="t", anchor="start", ls=0):
        g, k = GLYPHS[font], size / 1000
        w = measure(s, size, font, ls) - ls
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        pen, uses = 0, []
        for c in s:
            if c not in g:
                continue   # emoji e afins
            adv, path = g[c]
            if path:
                self.used.add((font, c))
                uses.append(f'<use href="#{font}{ord(c)}" x="{pen:.0f}"/>')
            pen += adv + ls / k
        return f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({k:.4f} {-k:.4f})">{"".join(uses)}</g>'

    def save(self, name):
        glyphs = "".join(f'<path id="{f}{ord(c)}" d="{GLYPHS[f][c][1]}"/>' for f, c in sorted(self.used))
        css = "".join(self.css)
        if css:
            css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
            f'height="{self.h}" role="img"><title>{escape(self.title)}</title>{css}<defs>'
            f'<clipPath id="frame"><rect width="{self.w}" height="{self.h}" rx="{self.radius}"/></clipPath>'
            f'{"".join(self.defs)}{glyphs}</defs><g clip-path="url(#frame)">\n' + "\n".join(self.body)
            + "\n</g></svg>\n", encoding="utf-8")

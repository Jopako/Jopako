"""Planetas, estrelas e foguete: as pecas do tema espacial."""
import math
import random

from ink import DEEP, EMBER, MIST, SAND, SUN

SKY = "#8FD0DE"


def stars(c, n, w, h, skip=lambda x, y: False):
    """Estrelas em posicoes fixas; uma em cada cinco cintila."""
    c.css.append("@keyframes tw{50%{opacity:.15}}.tw{animation:tw 4s ease-in-out infinite}")
    rnd = random.Random(c.title)      # mesmo titulo, mesmo ceu
    for i in range(n):
        x, y = rnd.uniform(6, w - 6), rnd.uniform(6, h - 6)
        if skip(x, y):
            continue
        tw = f'class="tw" style="animation-delay:-{i % 7 * .6:.1f}s"' if i % 5 == 0 else ""
        c.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{1 + i % 4 * .4:.1f}" fill="{SAND}" '
              f'opacity="{.4 + i % 4 * .18:.2f}" {tw}/>')


def planet(kind, x, y, r, base, mark, uid="p"):
    """kind: bands (gasoso), craters (rochoso), ring (com anel) ou land (continentes)."""
    k = r / 100
    inside = {
        "bands": '<path d="M-100 -52Q0 -34 100 -56V-30Q0 -8 -100 -28Z"/><path d="M-100 6Q0 26 100 2V14Q0 40 -100 20Z"/>'
                 '<path d="M-100 52Q0 74 100 50V100H-100Z"/><ellipse cx="34" cy="-4" rx="17" ry="8"/>',
        "craters": '<circle cx="-34" cy="-30" r="22"/><circle cx="30" cy="-52" r="11"/><circle cx="26" cy="18" r="28"/>'
                   '<circle cx="-44" cy="34" r="12"/><circle cx="-8" cy="66" r="15"/><circle cx="72" cy="-18" r="9"/>',
        "land": '<path d="M-100 -40Q-70 -84 -22 -80Q2 -62 -20 -44Q-8 -22 -38 -14Q-46 12 -66 2Q-92 -8 -100 -40Z"/>'
                '<path d="M12 -18Q40 -44 82 -30Q110 0 84 36Q62 74 40 60Q42 30 22 22Q4 6 12 -18Z"/>'
                '<path d="M-52 40Q-26 24 -10 46Q-14 78 -34 86Q-56 70 -52 40Z"/>',
        "ring": '<path d="M-100 -66H100V-52H-100Z" opacity=".55"/><path d="M-100 62H100V74H-100Z" opacity=".55"/>',
    }[kind]
    ring = ""
    if kind == "ring":   # a metade de cima passa por tras do planeta
        arc = '<path d="M-176 0A176 44 0 0 {s} 176 0" fill="none" stroke="{c}" stroke-width="16"/>'
        ring = (arc.format(s=1, c=mark), arc.format(s=0, c=mark))
    back, front = ring or ("", "")
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({-16 if kind != "land" else 0}) scale({k:.3f})">{back}'
            f'<clipPath id="{uid}"><circle r="100"/></clipPath><circle r="100" fill="{base}"/>'
            f'<g clip-path="url(#{uid})" fill="{mark}">{inside}</g>{front}</g>')


def rays(n, r, share=.5):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        b = a + 2 * math.pi / n * share
        out.append(f"M0 0L{r*math.cos(a):.0f} {r*math.sin(a):.0f}L{r*math.cos(b):.0f} {r*math.sin(b):.0f}Z")
    return "".join(out)


def rocket(x, y, k, angle, flame=True):
    """Aponta para cima quando angle = 0; (x, y) e a base."""
    fire = (f'<g class="fire"><path d="M-13 0Q-16 26 0 52Q16 26 13 0Z" fill="{EMBER}"/>'
            f'<path d="M-6 0Q-8 14 0 28Q8 14 6 0Z" fill="{SUN}"/></g>') if flame else ""
    return (f'<g transform="translate({x} {y}) rotate({angle}) scale({k})">{fire}'
            f'<path d="M-18 -44L-40 -12V10L-14 -4ZM18 -44L40 -12V10L14 -4Z" fill="{EMBER}"/>'
            f'<path d="M0 -118Q30 -84 22 -34L15 0H-15L-22 -34Q-30 -84 0 -118Z" fill="{SAND}"/>'
            f'<path d="M0 -118Q15 -101 21 -82H-21Q-15 -101 0 -118Z" fill="{EMBER}"/>'
            f'<circle cy="-56" r="10" fill="{DEEP}"/><circle cy="-56" r="6" fill="{SKY}"/></g>')


FIRE = "@keyframes fire{50%{transform:scaleY(.7)}}.fire{animation:fire .35s ease-in-out infinite}"

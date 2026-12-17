"""Desenha a parte fixa do perfil: banner, titulos, sobre, tecnologias e rodape.

Uso: python profile/gen_assets.py
"""
import math

from config import ABOUT, FACTS, MOTTO, NAME, ROLES, STACK
from ink import DEEP, EMBER, INK, LINE, MIST, SAND, SEA, SUN, Canvas, measure, wrap
from space import FIRE, SKY, planet, rays, rocket, stars

FULL = " ".join(NAME)


def header():
    c = Canvas(1200, 420, f"{FULL}. {ROLES}", 18)
    c.css.append("@keyframes turn{to{transform:rotate(360deg)}}.o{animation:turn 90s linear infinite}" + FIRE)
    c.rect(0, 0, 1200, 420, DEEP)
    sx, sy = 1000, 206
    c.add(f'<path transform="translate({sx} {sy})" d="{rays(28, 1150)}" fill="{INK}"/>')
    # sem estrelas atras do texto nem do sol
    stars(c, 130, 1200, 420, lambda x, y: (40 < x < 700 and 30 < y < 330) or math.hypot(x - sx, y - sy) < 130)
    orbits = [(166, 40, "craters", 13, "#F79A35", EMBER, 205), (222, 70, "land", 21, SEA, SAND, 325),
              (298, 130, "ring", 23, "#F79A35", SUN, 148), (385, 0, None, 0, "", "", 0), (490, 0, None, 0, "", "", 0)]
    c.add(f'<g transform="translate({sx} {sy})">')
    for i, (r, *_rest) in enumerate(orbits):
        c.add(f'<circle r="{r}" fill="none" stroke="{SEA}" stroke-opacity="{.6 - i*.1:.1f}" stroke-width="1.5" '
              f'stroke-dasharray="2 7" stroke-linecap="round"/>')
    c.add(f'<circle r="112" fill="{SUN}"/><circle r="126" fill="none" stroke="{SUN}" stroke-width="4"/>')
    for i, (r, secs, kind, size, base, mark, start) in enumerate(orbits):
        if kind:
            c.add(f'<g transform="rotate({start})"><g class="o" style="animation-duration:{secs}s">'
                  + planet(kind, r, 0, size, base, mark, f"h{i}") + "</g></g>")
    c.add("</g>")
    c.text(60, 66, ROLES, 19, SUN, "b")
    c.text(56, 164, NAME[0], 92, SAND, "d")
    c.text(56, 258, NAME[1], 92, SAND, "d")
    c.text(60, 308, MOTTO, 22, SAND, "b")
    c.add(f'<path d="M-20 392Q300 412 520 356" fill="none" stroke="{SAND}" stroke-width="3" stroke-linecap="round" '
          f'stroke-dasharray="1 11"/>', rocket(556, 344, .62, 68))
    c.save("header.svg")


# Cada secao e um astro: (nome, tipo, cor, detalhe)
WORLDS = {
    "about": ("About me", "land", SEA, SAND),
    "stack": ("Tech stack", "ring", "#F79A35", SUN),
    "projects": ("Projects", "craters", EMBER, "#C9432A"),
    "year": ("My year in the sun", "sun", SUN, "#F79A35"),
    "contact": ("Contact", "bands", SKY, SEA),
}


def titles():
    for slug, (label, kind, base, mark) in WORLDS.items():
        c = Canvas(880, 84, label, 14)
        c.rect(0, 0, 880, 84, DEEP)
        end = 60 + measure(label, 34, "d")
        stars(c, 60, 880, 84, lambda x, y: x < end or math.hypot(x - 770, y - 70) < 80)
        if kind == "sun":
            c.add(f'<g transform="translate(770 84)"><path d="{rays(24, 104)}" fill="{mark}"/>'
                  f'<circle r="74" fill="{DEEP}"/><circle r="66" fill="{base}"/></g>')
        else:
            c.add(planet(kind, 770, *((46, 34) if kind == "ring" else (74, 60)), base, mark))
        c.add(f'<rect x="1" y="1" width="878" height="82" rx="13" fill="none" stroke="{LINE}" stroke-width="2"/>')
        c.text(28, 55, label, 34, SAND, "d")
        c.save(f"title-{slug}.svg")


def about():
    lines = wrap(ABOUT, 25, 800, "b")
    top = 62 + len(lines) * 34
    c = Canvas(880, top + len(FACTS) * 46 + 4, f"About {FULL}: {ABOUT}")
    c.rect(0, 0, 880, c.h, INK)
    for i, ln in enumerate(lines):
        c.text(36, 60 + i * 34, ln, 25, SAND, "b")
    for i, (k, v) in enumerate(FACTS):
        y = top + i * 46
        c.rect(36, y - 14, 808, 1, LINE)
        c.text(36, y + 16, k, 18, SUN, "b")
        c.text(190, y + 16, v, 18, SAND)
    c.save("about.svg")


def stack():
    rows = []
    for name, items in STACK:                 # quebra os itens em linhas
        x, line, lines = 0, [], []
        for it in items:
            w = measure(it, 24, "d") + 30
            if line and x + w - 30 > 608:
                lines.append(line)
                x, line = 0, []
            line.append((x, it))
            x += w
        rows.append((name, lines + [line]))
    c = Canvas(880, 30 + sum(34 + 40 * len(l) for _, l in rows), "; ".join(f"{n}: {', '.join(i)}" for n, i in STACK))
    c.rect(0, 0, 880, c.h, INK)
    y = 30
    for j, (name, lines) in enumerate(rows):
        if j:
            c.rect(36, y - 8, 808, 1, LINE)
        for i, ln in enumerate(wrap(name, 18, 160, "b")):
            c.text(36, y + 32 + i * 22, ln, 18, SUN, "b")
        for i, line in enumerate(lines):
            for x, it in line:
                c.text(236 + x, y + 34 + i * 40, it, 24, SAND, "d")
        y += 34 + 40 * len(lines)
    c.save("stack.svg")


def buttons():
    for slug, label, fill, ink in [("email", "Email", SUN, INK), ("linkedin", "LinkedIn", EMBER, DEEP)]:
        w = round(measure(label, 20, "d")) + 56
        c = Canvas(w, 48, label, 24)
        c.rect(0, 0, w, 48, fill)
        c.text(w / 2, 31, label, 20, ink, "d", "middle")
        c.save(f"btn-{slug}.svg")


def footer():
    """Nascer da Terra visto da Lua, com o foguete do banner ja pousado."""
    c = Canvas(1200, 200, "Earthrise over the Moon, with the rocket landed", 18)
    c.rect(0, 0, 1200, 200, DEEP)
    stars(c, 90, 1200, 140, lambda x, y: math.hypot(x - 880, y - 112) < 84)
    c.add(planet("land", 880, 112, 72, SEA, SAND))
    c.add(f'<path d="M0 158Q300 116 620 134T1200 146V200H0Z" fill="{MIST}"/>')
    for x, y, r in [(90, 176, 26), (420, 158, 30), (560, 184, 16), (730, 168, 22), (1010, 176, 34), (1130, 166, 12)]:
        c.add(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.28:.1f}" fill="#7F97AD"/>')
    c.add(rocket(262, 132, .78, 0, flame=False))
    c.save("footer.svg")


if __name__ == "__main__":
    header(), titles(), about(), stack(), buttons(), footer()
    print("ok")

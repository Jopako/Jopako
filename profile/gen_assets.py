"""Desenha a parte fixa do perfil: banner, titulos, sobre, tecnologias e botoes.

Uso: python profile/gen_assets.py
"""
import math

from config import ABOUT, FACTS, MOTTO, NAME, ROLES, STACK
from ink import DEEP, INK, LINE, MIST, OUT, SAND, SUN, Canvas, measure, wrap
from space import solar_system, stars

FULL = " ".join(NAME)


def code(c, x, y, size):
    """O lema em forma de codigo: um laco que nunca termina, como as orbitas."""
    for part, color in MOTTO:
        c.text(x, y, part, size, color, "m")
        x += measure(part, size, "m")
    c.css.append("@keyframes cur{50%{opacity:0}}.cur{animation:cur 1.1s steps(1) infinite}")
    c.rect(x + 6, y - size * .82, size * .5, size * 1.08, SUN, 0, 'class="cur"')


def header():
    c = Canvas(1200, 420, f"{FULL}. {ROLES}", 18)
    c.rect(0, 0, 1200, 420, DEEP)
    cx, cy = 872, 210
    stars(c, 190, 1200, 420, lambda x, y: (40 < x < 570 and 80 < y < 335) or math.hypot(x - cx, y - cy) < 60)
    solar_system(c, cx, cy)
    size = min(82, 82 * 500 / max(measure(n, 82, "d") for n in NAME))
    c.text(60, 128, ROLES, 18, MIST, "b")
    c.text(57, 128 + size * 1.15, NAME[0], size, SAND, "d")
    c.text(57, 128 + size * 2.2, NAME[1], size, SAND, "d")
    code(c, 60, 128 + size * 2.2 + 58, 20)
    c.save("header.svg")


TITLES = {"about": "About me", "stack": "Tech stack", "projects": "Projects",
          "year": "My year in the sun", "contact": "Contact"}


def titles():
    for slug, label in TITLES.items():
        c = Canvas(880, 72, label, 14)
        c.rect(0, 0, 880, 72, DEEP)
        end = 60 + measure(label, 28, "d")
        stars(c, 80, 880, 72, lambda x, y: x < end)
        c.rect(.5, .5, 879, 71, "none", 13.5, f'stroke="{LINE}"')
        c.text(36, 46, label, 28, SAND, "d")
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
            w = measure(it, 22, "d") + 32
            if line and x + w - 32 > 608:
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
                c.text(236 + x, y + 34 + i * 40, it, 22, SAND, "d")
        y += 34 + 40 * len(lines)
    c.save("stack.svg")


def buttons():
    for slug, label, fill, ink in [("email", "Email", SUN, INK), ("linkedin", "LinkedIn", SAND, INK)]:
        w = round(measure(label, 20, "d")) + 56
        c = Canvas(w, 48, label, 10)
        c.rect(0, 0, w, 48, fill)
        c.text(w / 2, 31, label, 20, ink, "d", "middle")
        c.save(f"btn-{slug}.svg")


if __name__ == "__main__":
    (OUT / "footer.svg").unlink(missing_ok=True)   # rodape da versao anterior
    header(), titles(), about(), stack(), buttons()
    print("ok")

"""O sistema solar do banner: oito planetas em orbita, na ordem real."""
import math
import random

from ink import SAND, SUN

TILT = -14        # inclinacao do plano das orbitas, em graus
FLAT = .5         # achatamento: 1 = visto de cima

# nome, raio da orbita, raio do planeta, cor clara, cor escura, volta (s), posicao inicial (0 a 1)
# Tamanhos e periodos sao comprimidos, mas a ordem entre eles e a verdadeira.
PLANETS = [
    ("Mercury", 64, 4, "#C9BFB2", "#7D746A", 14, .62),
    ("Venus", 91, 7, "#F0D9A0", "#B98B45", 22, .12),
    ("Earth", 119, 7.5, "#6FB6E0", "#1F5F96", 30, .83),
    ("Mars", 146, 5.5, "#E5875C", "#A2452A", 42, .40),
    ("Jupiter", 186, 17, "#E9CDA6", "#B07C52", 80, .07),
    ("Saturn", 229, 13, "#EBD59C", "#B2915A", 115, .56),
    ("Uranus", 266, 10, "#B4E1E4", "#5FA3B0", 160, .90),
    ("Neptune", 298, 9.5, "#6C8FE8", "#2F4CA6", 210, .30),
]


def stars(c, n, w, h, skip=lambda x, y: False):
    c.css.append("@keyframes tw{50%{opacity:.15}}.tw{animation:tw 5s ease-in-out infinite}")
    rnd = random.Random(c.title)      # mesmo titulo, mesmo ceu
    for i in range(n):
        x, y = rnd.uniform(6, w - 6), rnd.uniform(6, h - 6)
        if skip(x, y):
            continue
        tw = f'class="tw" style="animation-delay:-{i % 7 * .7:.1f}s"' if i % 6 == 0 else ""
        c.add(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{.7 + i % 4 * .25:.2f}" fill="{SAND}" '
              f'opacity="{.25 + i % 4 * .16:.2f}" {tw}/>')


def ellipse(r):
    """Orbita ja inclinada, percorrida no sentido horario."""
    a = math.radians(TILT)
    x, y = r * math.cos(a), r * math.sin(a)
    return (f"M{x:.1f} {y:.1f}A{r} {r*FLAT:.1f} {TILT} 0 1 {-x:.1f} {-y:.1f}"
            f"A{r} {r*FLAT:.1f} {TILT} 0 1 {x:.1f} {y:.1f}Z")


def solar_system(c, cx, cy):
    c.defs.append(
        f'<radialGradient id="glow"><stop offset="0" stop-color="{SUN}" stop-opacity=".55"/>'
        f'<stop offset=".3" stop-color="#F08A2C" stop-opacity=".1"/><stop offset="1" stop-color="#F08A2C" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="sun"><stop offset="0" stop-color="#FFF6DC"/><stop offset=".55" stop-color="#FFD257"/>'
        '<stop offset="1" stop-color="#F79A2B"/></radialGradient>'
        # sombra: clara do lado que olha para o sol (embaixo, no eixo do movimento)
        '<linearGradient id="night" x1="0" y1="1" x2="0" y2="0"><stop offset=".35" stop-color="#050B18" stop-opacity="0"/>'
        '<stop offset=".8" stop-color="#050B18" stop-opacity=".8"/></linearGradient>')
    c.add(f'<g transform="translate({cx} {cy})"><circle r="200" fill="url(#glow)"/>')
    for name, r, *_ in PLANETS:
        c.add(f'<path d="{ellipse(r)}" fill="none" stroke="{SAND}" stroke-opacity=".2"/>')
    c.add('<circle r="25" fill="url(#sun)"/>')
    for name, r, size, light, dark, secs, start in PLANETS:
        def moving(body, rotate="0"):
            return (f'<g>{body}<animateMotion dur="{secs}s" begin="-{secs*start:.2f}s" repeatCount="indefinite" '
                    f'rotate="{rotate}" path="{ellipse(r)}"/></g>')
        c.defs.append(f'<radialGradient id="{name}"><stop offset=".3" stop-color="{light}"/>'
                      f'<stop offset="1" stop-color="{dark}"/></radialGradient>')
        body = f'<circle r="{size}" fill="url(#{name})"/>'
        front = ""
        if name == "Jupiter":
            c.defs.append(f'<clipPath id="jup"><circle r="{size}"/></clipPath>')
            body += ('<g clip-path="url(#jup)" fill="#8E5A3A" opacity=".55"><path d="M-20 -8H20V-4.500H-20Z"/>'
                     '<path d="M-20 2H20V6.500H-20Z"/><path d="M-20 11H20V13H-20Z"/></g><ellipse cx="6" cy="4.500" rx="3.600" ry="2" fill="#B4472B"/>')
        if name == "Saturn":
            arc = ('<path transform="rotate(-18)" d="M-27 0A27 8 0 0 {} 27 0" fill="none" stroke="#D9C08A" stroke-width="5"/>'
                   '<path transform="rotate(-18)" d="M-27 0A27 8 0 0 {} 27 0" fill="none" stroke="#6E5836" stroke-width=".9"/>')
            body, front = arc.format(1, 1) + body, arc.format(0, 0)
        c.add(moving(body) + moving(f'<circle r="{size+.3}" fill="url(#night)"/>', "auto") + (moving(front) if front else ""))
    c.add("</g>")

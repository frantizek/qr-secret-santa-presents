"""Siluetas navideñas (máscaras vectoriales).

Cada función dibuja sobre una máscara cuadrada de lado L (px).
El fondo es 0 (fuera) y la forma es 255 (dentro).
"""

import math


def _circulo(d, L, cx, cy, r):
    d.ellipse([(cx - r) * L, (cy - r) * L, (cx + r) * L, (cy + r) * L], fill=255)


def arbol(d, L):
    d.polygon([(0.16 * L, 0.78 * L), (0.84 * L, 0.78 * L), (0.50 * L, 0.50 * L)], fill=255)
    d.polygon([(0.23 * L, 0.60 * L), (0.77 * L, 0.60 * L), (0.50 * L, 0.34 * L)], fill=255)
    d.polygon([(0.30 * L, 0.42 * L), (0.70 * L, 0.42 * L), (0.50 * L, 0.16 * L)], fill=255)
    d.rectangle([0.44 * L, 0.78 * L, 0.56 * L, 0.90 * L], fill=255)
    _circulo(d, L, 0.50, 0.10, 0.055)


def estrella(d, L):
    cx, cy = 0.5 * L, 0.54 * L
    R, r = 0.38 * L, 0.16 * L
    puntos = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        radio = R if i % 2 == 0 else r
        puntos.append((cx + radio * math.cos(ang), cy + radio * math.sin(ang)))
    d.polygon(puntos, fill=255)


def campana(d, L):
    _circulo(d, L, 0.50, 0.24, 0.07)
    d.rectangle([0.44 * L, 0.24 * L, 0.56 * L, 0.34 * L], fill=255)
    d.polygon(
        [(0.34 * L, 0.30 * L), (0.66 * L, 0.30 * L), (0.78 * L, 0.70 * L), (0.22 * L, 0.70 * L)],
        fill=255,
    )
    d.ellipse([0.22 * L, 0.58 * L, 0.78 * L, 0.82 * L], fill=255)
    _circulo(d, L, 0.50, 0.86, 0.06)


def corazon(d, L):
    _circulo(d, L, 0.36, 0.38, 0.19)
    _circulo(d, L, 0.64, 0.38, 0.19)
    d.polygon([(0.17 * L, 0.44 * L), (0.83 * L, 0.44 * L), (0.50 * L, 0.88 * L)], fill=255)


def regalo(d, L):
    d.rounded_rectangle([0.18 * L, 0.36 * L, 0.82 * L, 0.88 * L], radius=0.06 * L, fill=255)
    _circulo(d, L, 0.40, 0.26, 0.10)
    _circulo(d, L, 0.60, 0.26, 0.10)


def media(d, L):
    d.polygon(
        [
            (0.34 * L, 0.16 * L),
            (0.62 * L, 0.16 * L),
            (0.62 * L, 0.58 * L),
            (0.84 * L, 0.66 * L),
            (0.84 * L, 0.84 * L),
            (0.34 * L, 0.84 * L),
        ],
        fill=255,
    )
    d.rectangle([0.30 * L, 0.14 * L, 0.66 * L, 0.26 * L], fill=255)


def esfera(d, L):
    _circulo(d, L, 0.50, 0.56, 0.31)
    d.rectangle([0.44 * L, 0.20 * L, 0.56 * L, 0.28 * L], fill=255)
    d.ellipse([0.45 * L, 0.08 * L, 0.55 * L, 0.20 * L], outline=255, width=int(0.035 * L))


def reno(d, L):
    d.ellipse([0.28 * L, 0.40 * L, 0.72 * L, 0.88 * L], fill=255)
    w = int(0.045 * L)
    d.line([(0.40 * L, 0.40 * L), (0.22 * L, 0.14 * L), (0.10 * L, 0.10 * L)], fill=255, width=w)
    d.line([(0.60 * L, 0.40 * L), (0.78 * L, 0.14 * L), (0.90 * L, 0.10 * L)], fill=255, width=w)
    d.line([(0.16 * L, 0.16 * L), (0.30 * L, 0.14 * L)], fill=255, width=w)
    d.line([(0.84 * L, 0.16 * L), (0.70 * L, 0.14 * L)], fill=255, width=w)


def gorro(d, L):
    d.polygon([(0.16 * L, 0.70 * L), (0.84 * L, 0.70 * L), (0.50 * L, 0.14 * L)], fill=255)
    d.rounded_rectangle([0.14 * L, 0.68 * L, 0.86 * L, 0.82 * L], radius=0.05 * L, fill=255)
    _circulo(d, L, 0.24, 0.16, 0.09)


def vela(d, L):
    d.rounded_rectangle([0.38 * L, 0.42 * L, 0.62 * L, 0.88 * L], radius=0.03 * L, fill=255)
    d.ellipse([0.36 * L, 0.38 * L, 0.64 * L, 0.46 * L], fill=255)
    d.line([(0.50 * L, 0.38 * L), (0.50 * L, 0.32 * L)], fill=255, width=int(0.03 * L))
    d.ellipse([0.43 * L, 0.14 * L, 0.57 * L, 0.32 * L], fill=255)


def corona(d, L):
    d.ellipse([0.14 * L, 0.14 * L, 0.86 * L, 0.86 * L], outline=255, width=int(0.20 * L))


def acebo(d, L):
    d.ellipse([0.10 * L, 0.18 * L, 0.52 * L, 0.50 * L], fill=255)
    d.ellipse([0.48 * L, 0.18 * L, 0.90 * L, 0.50 * L], fill=255)
    d.ellipse([0.26 * L, 0.36 * L, 0.74 * L, 0.78 * L], fill=255)
    _circulo(d, L, 0.36, 0.62, 0.05)
    _circulo(d, L, 0.52, 0.68, 0.05)
    _circulo(d, L, 0.66, 0.60, 0.05)


def angel(d, L):
    d.ellipse([0.38 * L, 0.06 * L, 0.62 * L, 0.18 * L], outline=255, width=int(0.035 * L))
    _circulo(d, L, 0.50, 0.30, 0.11)
    d.polygon(
        [(0.36 * L, 0.42 * L), (0.64 * L, 0.42 * L), (0.72 * L, 0.88 * L), (0.28 * L, 0.88 * L)],
        fill=255,
    )
    d.ellipse([0.06 * L, 0.34 * L, 0.40 * L, 0.62 * L], fill=255)
    d.ellipse([0.60 * L, 0.34 * L, 0.94 * L, 0.62 * L], fill=255)


def copo(d, L):
    w = int(0.05 * L)
    cx, cy = 0.5 * L, 0.5 * L
    for i in range(6):
        ang = i * math.pi / 3
        x, y = cx + 0.40 * L * math.cos(ang), cy + 0.40 * L * math.sin(ang)
        d.line([(cx, cy), (x, y)], fill=255, width=w)
        for t in (0.55, 0.78):
            bx = cx + 0.40 * L * t * math.cos(ang)
            by = cy + 0.40 * L * t * math.sin(ang)
            for signo in (-1, 1):
                b = ang + signo * math.pi / 4
                d.line(
                    [(bx, by), (bx + 0.10 * L * math.cos(b), by + 0.10 * L * math.sin(b))],
                    fill=255,
                    width=w,
                )


def caramelo(d, L):
    w = int(0.14 * L)
    d.arc([0.32 * L, 0.10 * L, 0.96 * L, 0.60 * L], start=180, end=360, fill=255, width=w)
    d.line([(0.39 * L, 0.32 * L), (0.39 * L, 0.90 * L)], fill=255, width=w)


def galleta(d, L):
    _circulo(d, L, 0.50, 0.22, 0.13)
    d.rounded_rectangle([0.32 * L, 0.34 * L, 0.68 * L, 0.66 * L], radius=0.08 * L, fill=255)
    d.rounded_rectangle([0.12 * L, 0.38 * L, 0.34 * L, 0.46 * L], radius=0.04 * L, fill=255)
    d.rounded_rectangle([0.66 * L, 0.38 * L, 0.88 * L, 0.46 * L], radius=0.04 * L, fill=255)
    d.rounded_rectangle([0.34 * L, 0.62 * L, 0.46 * L, 0.90 * L], radius=0.05 * L, fill=255)
    d.rounded_rectangle([0.54 * L, 0.62 * L, 0.66 * L, 0.90 * L], radius=0.05 * L, fill=255)


def muneco(d, L):
    d.rounded_rectangle([0.36 * L, 0.04 * L, 0.64 * L, 0.16 * L], radius=0.02 * L, fill=255)
    d.rectangle([0.30 * L, 0.14 * L, 0.70 * L, 0.20 * L], fill=255)
    _circulo(d, L, 0.50, 0.28, 0.13)
    _circulo(d, L, 0.50, 0.52, 0.19)
    _circulo(d, L, 0.50, 0.79, 0.22)


FORMAS = {
    "arbol": arbol,
    "estrella": estrella,
    "campana": campana,
    "corazon": corazon,
    "regalo": regalo,
    "media": media,
    "esfera": esfera,
    "reno": reno,
    "gorro": gorro,
    "vela": vela,
    "corona": corona,
    "acebo": acebo,
    "angel": angel,
    "copo": copo,
    "caramelo": caramelo,
    "galleta": galleta,
    "muneco": muneco,
}

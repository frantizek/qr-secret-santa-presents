"""Hoja A4 con las etiquetas para imprimir y recortar (sin nombres)."""

from pathlib import Path

from PIL import Image, ImageDraw

from .qr_generator import COLOR_FORMA, COLOR_QR, fuente

A4_300DPI = (2480, 3508)


def _discontinua(dibujar, x0, y0, x1, y1, color="#C9C2B4", paso=16):
    largo = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if not largo:
        return
    ux, uy = (x1 - x0) / largo, (y1 - y0) / largo
    t = 0
    while t < largo:
        t2 = min(t + paso * 0.6, largo)
        dibujar.line(
            [(x0 + ux * t, y0 + uy * t), (x0 + ux * t2, y0 + uy * t2)],
            fill=color,
            width=3,
        )
        t += paso


def _celda(persona, imagen_qr, caja):
    x0, y0, x1, y1 = caja
    hoja = Image.new("RGB", (960, 1100), "#FFFFFF")
    dibujar = ImageDraw.Draw(hoja)

    # QR
    qr = imagen_qr.copy()
    qr.thumbnail((820, 820), Image.LANCZOS)
    hoja.paste(qr, ((hoja.width - qr.width) // 2, 20))

    # Código y forma
    texto_codigo = persona["codigo"]
    texto_forma = " + ".join(persona["formas"])
    dibujar.text(
        (hoja.width / 2, 900),
        texto_codigo,
        font=fuente(92),
        fill=COLOR_QR,
        anchor="mm",
    )
    dibujar.text(
        (hoja.width / 2, 985),
        texto_forma,
        font=fuente(40),
        fill=COLOR_FORMA,
        anchor="mm",
    )
    dibujar.text(
        (hoja.width / 2, 1055),
        "Escanea el 24 de diciembre",
        font=fuente(30),
        fill="#8A8378",
        anchor="mm",
    )
    return hoja.resize((x1 - x0, y1 - y0), Image.LANCZOS)


def crear_pdf(personas, imagenes, ruta, columnas=3, filas=4):
    """`imagenes` es un dict codigo -> PIL.Image del QR."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    margen = 100
    separacion = 36
    alto_encabezado = 240
    ancho_celda = (A4_300DPI[0] - 2 * margen - (columnas - 1) * separacion) // columnas
    alto_celda = (
        A4_300DPI[1] - alto_encabezado - margen - (filas - 1) * separacion
    ) // filas

    por_pagina = columnas * filas
    paginas = []

    for inicio in range(0, len(personas), por_pagina):
        hoja = Image.new("RGB", A4_300DPI, "#FFFFFF")
        dibujar = ImageDraw.Draw(hoja)
        pagina = inicio // por_pagina + 1
        total = -(-len(personas) // por_pagina)

        dibujar.text(
            (margen, 110),
            "Regalos de Navidad — etiquetas",
            font=fuente(64),
            fill=COLOR_FORMA,
        )
        dibujar.text(
            (A4_300DPI[0] - margen, 118),
            f"página {pagina} de {total}",
            font=fuente(34),
            fill="#8A8378",
            anchor="ra",
        )
        _discontinua(dibujar, margen, 160, A4_300DPI[0] - margen, 160, color="#E3DCCB")

        for indice, persona in enumerate(personas[inicio : inicio + por_pagina]):
            col, fil = indice % columnas, indice // columnas
            x0 = margen + col * (ancho_celda + separacion)
            y0 = alto_encabezado + fil * (alto_celda + separacion)
            caja = (x0, y0, x0 + ancho_celda, y0 + alto_celda)
            hoja.paste(_celda(persona, imagenes[persona["codigo"]], caja), (x0, y0))
            _discontinua(dibujar, x0, y0, x0 + ancho_celda, y0)
            _discontinua(dibujar, x0, y0 + alto_celda, x0 + ancho_celda, y0 + alto_celda)
            _discontinua(dibujar, x0, y0, x0, y0 + alto_celda)
            _discontinua(dibujar, x0 + ancho_celda, y0, x0 + ancho_celda, y0 + alto_celda)

        paginas.append(hoja)

    if not paginas:
        raise ValueError("No hay personas para imprimir.")

    paginas[0].save(
        ruta,
        "PDF",
        resolution=300.0,
        save_all=True,
        append_images=paginas[1:],
    )
    return ruta

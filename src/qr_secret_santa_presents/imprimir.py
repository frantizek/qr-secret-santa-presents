"""Hoja A4 con las etiquetas para imprimir y recortar (sin nombres)."""

from pathlib import Path

from PIL import Image, ImageDraw

from .qr_generator import COLOR_QR, fuente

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
    ancho = max(x1 - x0, 1)
    alto = max(y1 - y0, 1)
    hoja = Image.new("RGB", (ancho, alto), "#FFFFFF")
    dibujar = ImageDraw.Draw(hoja)

    # QR
    margen = max(18, ancho // 20)
    lado_qr = min(ancho - 2 * margen, alto - margen * 2 - max(48, alto // 5))
    lado_qr = max(lado_qr, 1)
    qr = imagen_qr.resize((lado_qr, lado_qr), Image.NEAREST)
    y_qr = margen
    hoja.paste(qr, ((ancho - qr.width) // 2, y_qr))

    # Código (sin nombre)
    texto_codigo = persona["codigo"]
    y_codigo = y_qr + qr.height + (alto - (y_qr + qr.height)) // 2
    dibujar.text(
        (ancho / 2, y_codigo),
        texto_codigo,
        font=fuente(max(28, alto // 9)),
        fill=COLOR_QR,
        anchor="mm",
    )
    return hoja


def crear_pdf(personas, imagenes, ruta, columnas=6, filas=8):
    """`imagenes` es un dict codigo -> PIL.Image del QR."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    margen = 100
    separacion = 18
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
            fill=COLOR_QR,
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

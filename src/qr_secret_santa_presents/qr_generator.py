"""Generador de QRs para los regalos.

La matriz del QR no se modifica: los módulos oscuros siguen siendo oscuros y se
dibuja con un solo color de alto contraste. Siempre se conserva la zona de
silencio blanca alrededor.
"""

from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont


COLOR_QR = "#A31621"  # rojo oscuro (alto contraste sobre blanco)
COLOR_BLANCO = "#FFFFFF"

FUENTES = (
    "C:/Windows/Fonts/consola.ttf",
    "C:/Windows/Fonts/cour.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "DejaVuSansMono.ttf",
    "consola.ttf",
)


def fuente(tamano):
    for ruta in FUENTES:
        try:
            return ImageFont.truetype(ruta, tamano)
        except OSError:
            continue
    return ImageFont.load_default()


class QRNavideno:
    """QR en un solo color de alto contraste, sin modificar la matriz."""

    def __init__(self, url, error_correction=qrcode.constants.ERROR_CORRECT_H):
        self.url = url
        self.error_correction = error_correction
        self.matriz = self._generar_matriz()
        self.version = (len(self.matriz) - 17) // 4

    def _generar_matriz(self):
        qr = qrcode.QRCode(
            version=None,
            error_correction=self.error_correction,
            box_size=1,
            border=0,
        )
        qr.add_data(self.url)
        qr.make(fit=True)
        return qr.get_matrix()

    @property
    def modulos(self):
        return len(self.matriz)

    def generar(
        self,
        nombre_archivo=None,
        color_qr=COLOR_QR,
        modulo_size=24,
        borde=4,
    ):
        """
        Args:
            nombre_archivo: ruta opcional donde guardar la imagen
            color_qr: color de los módulos oscuros
            modulo_size: píxeles por módulo
            borde: margen blanco en módulos (zona de silencio)
        """
        n = self.modulos
        lado_px = (n + 2 * borde) * modulo_size
        img = Image.new("RGB", (lado_px, lado_px), COLOR_BLANCO)
        dibujar = ImageDraw.Draw(img)

        for y, fila in enumerate(self.matriz):
            for x, valor in enumerate(fila):
                if not valor:
                    continue  # blanco puro: no hace falta dibujar
                dibujar.rectangle(
                    [
                        (x + borde) * modulo_size,
                        (y + borde) * modulo_size,
                        (x + borde + 1) * modulo_size,
                        (y + borde + 1) * modulo_size,
                    ],
                    fill=color_qr,
                )

        if nombre_archivo:
            Path(nombre_archivo).parent.mkdir(parents=True, exist_ok=True)
            img.save(nombre_archivo)
        return img


# Compatibilidad: conservamos utilidades usadas por imprimir.py.
__all__ = ["QRNavideno", "COLOR_QR", "COLOR_BLANCO", "fuente"]

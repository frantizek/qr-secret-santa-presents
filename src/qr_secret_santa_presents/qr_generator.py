"""Generador de QRs navideños con formas dibujadas en dos tonos.

Cada módulo oscuro del QR conserva su posición y su luminosidad, así que el
código sigue siendo válido; lo que cambia es el color de cada módulo según la
forma geométrica que queremos dibujar. Los dos tonos son igual de oscuros
(contraste alto contra el fondo blanco), por eso los lectores los interpretan
como "negro" y el patrón de datos no se altera.

Se pueden combinar varias formas: la máscara es la unión de las siluetas.
"""

from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

from .formas import FORMAS


COLOR_FORMA = "#14532D"  # verde pino (dentro de la forma)
COLOR_QR = "#A31621"  # rojo cereza (fuera de la forma)
COLOR_CLARO = "#FFF4E2"  # crema tenue dentro de la forma
COLOR_BLANCO = "#FFFFFF"

FUENTES = (
    "C:/Windows/Fonts/consola.ttf",
    "C:/Windows/Fonts/cour.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "DejaVuSansMono.ttf",
    "consola.ttf",
)

# Combinaciones listas para "mix and match"
MEZCLAS = {
    "arbol_estrella": ["arbol", "estrella"],
    "muneco_gorro": ["muneco", "gorro"],
    "regalo_acebo": ["regalo", "acebo"],
    "campana_copo": ["campana", "copo"],
    "galleta_caramelo": ["galleta", "caramelo"],
    "corazon_vela": ["corazon", "vela"],
    "reno_media": ["reno", "media"],
    "esfera_corona": ["esfera", "corona"],
}


def fuente(tamano):
    for ruta in FUENTES:
        try:
            return ImageFont.truetype(ruta, tamano)
        except OSError:
            continue
    return ImageFont.load_default()


class QRNavideno:
    """QR donde los módulos oscuros se colorean en dos tonos para dibujar
    una silueta navideña, sin romper el patrón de datos."""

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

    def _mascara(self, formas):
        """Máscara (L) del tamaño del QR; 255 = dentro de la forma."""
        if isinstance(formas, str):
            formas = [formas]
        n = self.modulos
        escala = 6
        lado = n * escala
        mascara = Image.new("L", (lado, lado), 0)
        dibujar = ImageDraw.Draw(mascara)
        for tipo in formas:
            forma = FORMAS.get(tipo)
            if forma:
                forma(dibujar, lado)
        return mascara.resize((n, n), Image.LANCZOS)

    def generar(
        self,
        formas="arbol",
        nombre_archivo=None,
        color_forma=COLOR_FORMA,
        color_qr=COLOR_QR,
        color_claro=COLOR_CLARO,
        modulo_size=24,
        borde=4,
        con_forma=True,
    ):
        """
        Args:
            formas: nombre o lista de nombres de formas (se combinan)
            color_forma: tono oscuro para los módulos dentro de la forma
            color_qr: tono oscuro para los módulos fuera de la forma
            color_claro: tinte de los módulos blancos dentro de la forma
            modulo_size: píxeles por módulo
            borde: margen blanco en módulos (zona de silencio)
        """
        n = self.modulos
        lado_px = (n + 2 * borde) * modulo_size
        img = Image.new("RGB", (lado_px, lado_px), COLOR_BLANCO)
        dibujar = ImageDraw.Draw(img)
        mascara = self._mascara(formas) if con_forma else None

        for y, fila in enumerate(self.matriz):
            for x, valor in enumerate(fila):
                dentro = bool(mascara.getpixel((x, y)) > 127) if mascara else False
                if valor:
                    color = color_forma if dentro else color_qr
                else:
                    if not dentro:
                        continue  # blanco puro: no hace falta dibujar
                    color = color_claro
                dibujar.rectangle(
                    [
                        (x + borde) * modulo_size,
                        (y + borde) * modulo_size,
                        (x + borde + 1) * modulo_size,
                        (y + borde + 1) * modulo_size,
                    ],
                    fill=color,
                )

        if nombre_archivo:
            Path(nombre_archivo).parent.mkdir(parents=True, exist_ok=True)
            img.save(nombre_archivo)
        return img


def crear_galeria(imagenes, ruta, columnas=4, lado=280, margen=16):
    filas = -(-len(imagenes) // columnas)
    ancho = columnas * lado + margen * (columnas + 1)
    alto = filas * (lado + 34) + margen * (filas + 1)

    hoja = Image.new("RGB", (ancho, alto), COLOR_BLANCO)
    dibujar = ImageDraw.Draw(hoja)
    f = fuente(18)

    for i, (nombre, img) in enumerate(imagenes.items()):
        col, fil = i % columnas, i // columnas
        x = margen + col * (lado + margen)
        y = margen + fil * (lado + 34 + margen)
        miniatura = img.copy()
        miniatura.thumbnail((lado, lado), Image.LANCZOS)
        hoja.paste(miniatura, (x + (lado - miniatura.width) // 2, y))
        dibujar.text((x + lado / 2, y + lado + 17), nombre, font=f, fill=COLOR_QR, anchor="mm")

    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    hoja.save(ruta)
    return hoja


def demo(salida: Path, url="https://ejemplo.github.io/regalos/p/?c=X7K2A"):
    """Galería con todas las formas y algunas combinaciones."""
    qr = QRNavideno(url)
    imagenes = {}
    for nombre in FORMAS:
        imagenes[nombre] = qr.generar(nombre, modulo_size=16)
    for nombre, combinacion in MEZCLAS.items():
        imagenes[nombre] = qr.generar(combinacion, modulo_size=16)
    crear_galeria(imagenes, salida / "galeria_formas.png")
    return imagenes

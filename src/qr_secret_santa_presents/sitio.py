"""Construye el sitio estático que se publica en GitHub Pages.

El sitio nunca contiene nombres: únicamente el código de cada regalo. Los
nombres llegan al archivo datos/nombres.json cuando el workflow de GitHub
Actions se ejecuta el 24 de diciembre.
"""

import json
from pathlib import Path

INDEX = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Regalos de Navidad</title>
<style>
  :root { --verde:#14532D; --rojo:#A31621; --crema:#FFF6E7; --dorado:#D8A21E; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 24px;
    font-family: Georgia, "Times New Roman", serif;
    background: radial-gradient(circle at 20% 10%, #1B4432, #08140E 65%);
  }
  main {
    background: var(--crema); border: 10px solid var(--rojo); border-radius: 28px;
    padding: 48px 36px; max-width: 520px; width: 100%; text-align: center;
    box-shadow: 0 30px 60px rgba(0,0,0,.45);
  }
  .icono { font-size: 64px; line-height: 1; }
  h1 { color: var(--verde); font-size: clamp(26px, 6vw, 40px); margin: 16px 0 8px; }
  p { color: #3F3A34; line-height: 1.55; margin: 10px 0; }
  .nota { font-family: ui-monospace, Consolas, monospace; font-size: 13px;
          letter-spacing: .12em; text-transform: uppercase; color: var(--rojo); }
  .linea { height: 3px; width: 64px; background: var(--dorado); margin: 22px auto; border-radius: 2px; }
</style>
</head>
<body>
  <main>
    <div class="icono">🎄</div>
    <h1>Regalos de Navidad</h1>
    <div class="linea"></div>
    <p>Este año cada regalo esconde un código QR.</p>
    <p>El <strong>24 de diciembre</strong> escanea el tuyo para descubrir
       para quién es.</p>
    <p class="nota">Hasta entonces, el nombre es secreto.</p>
  </main>
</body>
</html>
"""

PAGINA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Tu regalo</title>
<style>
  :root { --verde:#14532D; --rojo:#A31621; --crema:#FFF6E7; --dorado:#D8A21E; }
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: grid; place-items: center; padding: 24px;
    font-family: Georgia, "Times New Roman", serif;
    background: radial-gradient(circle at 20% 10%, #1B4432, #08140E 65%);
  }
  main {
    background: var(--crema); border: 10px solid var(--rojo); border-radius: 28px;
    padding: 44px 32px; max-width: 520px; width: 100%; text-align: center;
    box-shadow: 0 30px 60px rgba(0,0,0,.45);
  }
  .icono { font-size: 64px; line-height: 1; }
  .etiqueta {
    font-family: ui-monospace, Consolas, monospace; font-size: 12px;
    letter-spacing: .22em; text-transform: uppercase; color: var(--rojo); margin: 20px 0 6px;
  }
  #nombre {
    display: none; font-size: clamp(38px, 11vw, 66px); color: var(--verde);
    margin: 4px 0 10px; line-height: 1.1;
  }
  body.revelado #nombre { display: block; }
  .detalle { color: #3F3A34; line-height: 1.55; margin: 8px 0; }
  .linea { height: 3px; width: 64px; background: var(--dorado); margin: 22px auto; border-radius: 2px; }
  .codigo {
    font-family: ui-monospace, Consolas, monospace; font-size: 17px;
    letter-spacing: .35em; color: #8A8378; margin-top: 26px; text-transform: uppercase;
  }
</style>
</head>
<body>
  <main>
    <div class="icono">🎁</div>
    <p class="etiqueta" id="estado">Cargando…</p>
    <h1 id="nombre"></h1>
    <p class="detalle" id="detalle"></p>
    <div class="linea"></div>
    <p class="codigo" id="codigo"></p>
  </main>
<script>
  const codigo = (new URLSearchParams(location.search).get("c") || "").trim().toUpperCase();
  const estado = document.getElementById("estado");
  const detalle = document.getElementById("detalle");
  const etiquetaCodigo = document.getElementById("codigo");

  function esperar() {
    estado.textContent = "Todavía no es Navidad";
    detalle.textContent = "Vuelve el 24 de diciembre para descubrir el nombre.";
  }

  if (codigo) {
    etiquetaCodigo.textContent = "Regalo " + codigo;
    fetch("../datos/nombres.json?t=" + Date.now(), { cache: "no-store" })
      .then(function (r) { return r.ok ? r.json() : { nombres: {} }; })
      .then(function (datos) {
        const nombre = datos && datos.nombres ? datos.nombres[codigo] : null;
        if (nombre) {
          document.body.classList.add("revelado");
          estado.textContent = "Este regalo es para";
          document.getElementById("nombre").textContent = nombre;
          detalle.textContent = "¡Feliz Navidad!";
        } else {
          esperar();
        }
      })
      .catch(esperar);
  } else {
    estado.textContent = "Falta el código";
    detalle.textContent = "Escanea el QR que viene pegado en tu regalo.";
  }
</script>
</body>
</html>
"""


def construir(destino, personas, url_base):
    """Escribe el sitio. `personas` no se usa para no filtrar nombres;
    se recibe solo para mantener la firma clara."""
    destino = Path(destino)
    (destino / "p").mkdir(parents=True, exist_ok=True)
    (destino / "datos").mkdir(parents=True, exist_ok=True)

    (destino / "index.html").write_text(INDEX, encoding="utf-8")
    (destino / "p" / "index.html").write_text(PAGINA, encoding="utf-8")

    # No borrar nombres si ya fueron revelados por el workflow (por ejemplo,
    # al republicar después del 24 de diciembre).
    nombres = destino / "datos" / "nombres.json"
    ya_revelado = False
    if nombres.exists():
        try:
            contenido = json.loads(nombres.read_text(encoding="utf-8"))
            ya_revelado = bool(contenido.get("reveladoEn") and contenido.get("nombres"))
        except (json.JSONDecodeError, AttributeError):
            ya_revelado = False
    if not ya_revelado:
        nombres.write_text(
            json.dumps({"nombres": {}}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    # Marca de construcción (sin nombres)
    (destino / "datos" / "sitio.json").write_text(
        json.dumps({"url": url_base, "regalos": len(personas)}, ensure_ascii=False, indent=2)
        + "\n",
        encoding="utf-8",
    )
    return destino

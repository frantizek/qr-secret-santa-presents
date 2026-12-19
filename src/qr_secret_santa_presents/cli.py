"""Interfaz de línea de comandos.

    uv run qr-navidad generar [--base-url URL]
    uv run qr-navidad servir [--puerto 8000]
    uv run qr-navidad simular [--ocultar]
    uv run qr-navidad publicar [--repo NOMBRE]
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from . import datos, imprimir, sitio
from .qr_generator import QRNavideno

RAIZ = Path.cwd()
SALIDA = RAIZ / "output"
DOCS = RAIZ / "docs"
REPO_POR_DEFECTO = "qr-secret-santa-presents"
NOMBRE_SECRETO = "PERSONAS"


# ------------------------------------------------------------ utilidades ----


def _ejecutar(comando, check=True, entrada=None):
    resultado = subprocess.run(
        comando,
        text=True,
        capture_output=True,
        input=entrada,
        errors="replace",
    )
    if check and resultado.returncode != 0:
        detalle = (resultado.stderr or resultado.stdout or "").strip()
        raise SystemExit(f"Falló: {' '.join(comando)}\n{detalle}")
    return resultado


def _git(*args, check=True):
    return _ejecutar(["git", *args], check=check)


def _gh(*args, check=True, entrada=None):
    return _ejecutar(["gh", *args], check=check, entrada=entrada)


def _remoto():
    """(owner, repo) del remoto origin, si existe."""
    resultado = _git("remote", "get-url", "origin", check=False)
    if resultado.returncode != 0:
        return None
    url = resultado.stdout.strip()
    coincidencia = re.search(
        r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/]+?)(?:\.git)?$", url
    )
    if not coincidencia:
        return None
    return coincidencia.group("owner"), coincidencia.group("repo")


def _url_pages(owner, repo):
    if repo.lower() == f"{owner.lower()}.github.io":
        return f"https://{owner}.github.io"
    return f"https://{owner}.github.io/{repo}"


def _base_url(argumento=None):
    if argumento:
        return argumento.rstrip("/")
    remoto = _remoto()
    if remoto:
        return _url_pages(*remoto)
    return f"https://ejemplo.github.io/{REPO_POR_DEFECTO}"


# -------------------------------------------------------------- construcción ----


def construir(url_base):
    """Genera QR, PDF de etiquetas y sitio. Devuelve (personas, imágenes).

    Solo se generan artefactos para personas con regalos > 0. Cada persona
    recibe un solo código/QR; el PDF repite la etiqueta según la cantidad de
    regalos.
    """
    personas = datos.asignar_codigos(datos.cargar())
    datos.guardar(personas)
    personas_activas = datos.activos(personas)
    if not personas_activas:
        raise SystemExit("No hay personas con regalos > 0 en people.json.")

    imagenes = {}
    for persona in personas_activas:
        url = f"{url_base}/p/?c={persona['codigo']}"
        imagen = QRNavideno(url).generar()
        destino = SALIDA / f"qr_{persona['codigo']}.png"
        destino.parent.mkdir(parents=True, exist_ok=True)
        imagen.save(destino)
        imagenes[persona["codigo"]] = imagen

    etiquetas = []
    for persona in personas_activas:
        etiquetas.extend([persona] * persona.get("regalos", 1))
    imprimir.crear_pdf(etiquetas, imagenes, SALIDA / "etiquetas.pdf")
    sitio.construir(DOCS, personas_activas, url_base)

    # Archivo local con nombres: se sube como secreto y no se versiona.
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "_personas.json").write_text(
        json.dumps(datos.secreto(personas), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return personas_activas, imagenes


# ---------------------------------------------------------------- comandos ----


def cmd_demo(_args):
    raise SystemExit(
        "El comando 'demo' ya no está disponible: los QR se generan sin formas."
    )


def _personas_con_codigos():
    personas = datos.asignar_codigos(datos.cargar())
    datos.guardar(personas)
    return datos.activos(personas)


def cmd_servir(args):
    """Sirve docs/ por HTTP para probar el sitio (y escanear desde el teléfono)."""
    import http.server
    import socket

    if not (DOCS / "index.html").exists():
        raise SystemExit("Primero ejecuta: uv run qr-navidad generar")

    personas = _personas_con_codigos()
    ip = "127.0.0.1"
    sondeo = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sondeo.connect(("8.8.8.8", 80))
        ip = sondeo.getsockname()[0]
    except OSError:
        pass
    finally:
        sondeo.close()

    class Manejador(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(DOCS), **kwargs)

        def log_message(self, formato, *args):
            print(f"  {self.address_string()} {formato % args}")

    print(f"Sirviendo {DOCS}")
    print(f"  computadora: http://localhost:{args.puerto}/")
    print(f"  teléfono:    http://{ip}:{args.puerto}/  (misma red Wi-Fi)")
    for persona in personas:
        print(f"  {persona['codigo']}: http://{ip}:{args.puerto}/p/?c={persona['codigo']}")
    print("Ctrl+C para detener.")
    try:
        http.server.ThreadingHTTPServer(("0.0.0.0", args.puerto), Manejador).serve_forever()
    except KeyboardInterrupt:
        print("\nDetenido.")


def cmd_simular(args):
    """Revela los nombres solo en docs/ local, sin tocar GitHub."""
    if not (DOCS / "p" / "index.html").exists():
        raise SystemExit("Primero ejecuta: uv run qr-navidad generar")

    personas = _personas_con_codigos()
    if args.ocultar:
        contenido = {"nombres": {}}
        print("Nombres ocultos otra vez (solo en local).")
    else:
        contenido = {"nombres": {p["codigo"]: p["nombre"] for p in personas}}
        print("Nombres revelados solo en local (no se suben a GitHub).")

    (DOCS / "datos" / "nombres.json").write_text(
        json.dumps(contenido, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("Con 'servir' activo, abre:")
    for persona in personas:
        print(f"  http://localhost:{args.puerto}/p/?c={persona['codigo']}")
    if not args.ocultar:
        print("Si ya estaba abierta la página, recárgala.")


def cmd_generar(args):
    importar = _base_url(args.base_url)
    personas, _ = construir(importar)
    etiquetas = sum(p.get("regalos", 1) for p in personas)
    print(f"URL base:  {importar}")
    print(f"Personas:  {len(personas)}")
    print(f"Etiquetas: {etiquetas} (misma persona = mismo QR)")
    print(f"QRs:       {SALIDA}")
    print(f"PDF:       {SALIDA / 'etiquetas.pdf'}")
    print(f"Sitio:     {DOCS}")
    if "ejemplo.github.io" in importar:
        print(
            "\nAVISO: los QR apuntan a una URL de ejemplo.\n"
            "Ejecuta 'publicar' o pasa --base-url para usar la URL real."
        )


def cmd_publicar(args):
    if _gh("auth", "status", check=False).returncode != 0:
        raise SystemExit("gh no está autenticado. Ejecuta: gh auth login")

    remoto = _remoto()
    owner = args.owner or (remoto[0] if remoto else _gh("api", "user", "--jq", ".login").stdout.strip())
    repo = args.repo or (remoto[1] if remoto else REPO_POR_DEFECTO)
    url_base = _url_pages(owner, repo)
    nombre_completo = f"{owner}/{repo}"

    print(f"Repositorio: {nombre_completo}")
    personas, _ = construir(url_base)

    # Repositorio local listo para publicar
    if not (RAIZ / ".git").exists():
        _git("init", "-b", "main")

    _git("add", "-A")
    _git("commit", "-m", "Regalos de Navidad", check=False)  # sin cambios = ok

    existe = _gh("repo", "view", nombre_completo, check=False).returncode == 0
    if existe:
        if _git("remote", "get-url", "origin", check=False).returncode != 0:
            _git("remote", "add", "origin", f"https://github.com/{nombre_completo}.git")
        _git("push", "-u", "origin", "HEAD:main")
    else:
        _gh(
            "repo",
            "create",
            nombre_completo,
            "--public",
            "--source",
            ".",
            "--push",
            "--description",
            "QRs navideños que revelan el nombre del regalo el 24 de diciembre",
        )

    # Secreto con los nombres (solo código y nombre).
    # Se escapa a ASCII: evita problemas de codificación al enviarlo por stdin.
    personas_json = json.loads((SALIDA / "_personas.json").read_text(encoding="utf-8"))
    secreto = json.dumps(personas_json, ensure_ascii=True)
    _gh("secret", "set", NOMBRE_SECRETO, "--repo", nombre_completo, entrada=secreto)

    # GitHub Pages: publicar con GitHub Actions desde /docs
    cuerpo_pages = json.dumps(
        {"build_type": "workflow", "source": {"branch": "main", "path": "/docs"}}
    )
    activado = _gh(
        "api",
        "-X",
        "POST",
        f"repos/{nombre_completo}/pages",
        "--input",
        "-",
        entrada=cuerpo_pages,
        check=False,
    )
    if activado.returncode != 0:
        _gh(
            "api",
            "-X",
            "PUT",
            f"repos/{nombre_completo}/pages",
            "--input",
            "-",
            entrada=cuerpo_pages,
            check=False,
        )

    print("\nPublicado.")
    print(f"Sitio:      {url_base}/")
    print(f"Ejemplo:    {url_base}/p/?c={personas[0]['codigo']}")
    print(f"Etiquetas:  {SALIDA / 'etiquetas.pdf'}")
    print(f"Acciones:   https://github.com/{nombre_completo}/actions")


def main():
    analizador = argparse.ArgumentParser(prog="qr-navidad", description=__doc__)
    comandos = analizador.add_subparsers(dest="comando", required=True)

    p_demo = comandos.add_parser("demo", help="(desactivado)")
    p_demo.set_defaults(func=cmd_demo)

    p_generar = comandos.add_parser("generar", help="Genera QRs, PDF y sitio")
    p_generar.add_argument("--base-url", help="URL pública del sitio")
    p_generar.set_defaults(func=cmd_generar)

    p_servir = comandos.add_parser(
        "servir", help="Sirve docs/ para probar en el navegador o el teléfono"
    )
    p_servir.add_argument("--puerto", type=int, default=8000, help="Puerto (default: 8000)")
    p_servir.set_defaults(func=cmd_servir)

    p_simular = comandos.add_parser(
        "simular", help="Revela u oculta los nombres solo en local"
    )
    p_simular.add_argument(
        "--ocultar", action="store_true", help="Vuelve a dejar los nombres ocultos"
    )
    p_simular.add_argument(
        "--puerto", type=int, default=8000, help="Puerto de 'servir' (default: 8000)"
    )
    p_simular.set_defaults(func=cmd_simular)

    p_publicar = comandos.add_parser("publicar", help="Publica en GitHub Pages")
    p_publicar.add_argument("--repo", help=f"Nombre del repo (default: {REPO_POR_DEFECTO})")
    p_publicar.add_argument("--owner", help="Usuario u organización")
    p_publicar.set_defaults(func=cmd_publicar)

    args = analizador.parse_args()
    args.func(args)

"""Interfaz de línea de comandos.

    uv run qr-navidad demo
    uv run qr-navidad generar [--base-url URL]
    uv run qr-navidad publicar [--repo NOMBRE]
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from . import datos, imprimir, sitio
from .formas import FORMAS
from .qr_generator import QRNavideno, demo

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
    """Genera QR, PDF de etiquetas y sitio. Devuelve (personas, imágenes)."""
    personas = datos.asignar_codigos(datos.cargar())
    datos.guardar(personas)

    imagenes = {}
    for persona in personas:
        url = f"{url_base}/p/?c={persona['codigo']}"
        imagen = QRNavideno(url).generar(persona["formas"])
        destino = SALIDA / f"qr_{persona['codigo']}.png"
        destino.parent.mkdir(parents=True, exist_ok=True)
        imagen.save(destino)
        imagenes[persona["codigo"]] = imagen

    imprimir.crear_pdf(personas, imagenes, SALIDA / "etiquetas.pdf")
    sitio.construir(DOCS, personas, url_base)

    # Archivo local con nombres: se sube como secreto y no se versiona.
    (SALIDA / "_personas.json").write_text(
        json.dumps(datos.secreto(personas), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return personas, imagenes


# ---------------------------------------------------------------- comandos ----


def cmd_demo(_args):
    demo(SALIDA)
    print(f"Galería con formas y mezclas: {SALIDA / 'galeria_formas.png'}")


def cmd_generar(args):
    importar = _base_url(args.base_url)
    personas, _ = construir(importar)
    print(f"URL base: {importar}")
    print(f"Personas: {len(personas)}")
    print(f"QRs:      {SALIDA}")
    print(f"Etiquetas:{SALIDA / 'etiquetas.pdf'}")
    print(f"Sitio:    {DOCS}")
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

    p_demo = comandos.add_parser("demo", help="Galería de formas y mezclas")
    p_demo.set_defaults(func=cmd_demo)

    p_generar = comandos.add_parser("generar", help="Genera QRs, PDF y sitio")
    p_generar.add_argument("--base-url", help="URL pública del sitio")
    p_generar.set_defaults(func=cmd_generar)

    p_publicar = comandos.add_parser("publicar", help="Publica en GitHub Pages")
    p_publicar.add_argument("--repo", help=f"Nombre del repo (default: {REPO_POR_DEFECTO})")
    p_publicar.add_argument("--owner", help="Usuario u organización")
    p_publicar.set_defaults(func=cmd_publicar)

    args = analizador.parse_args()
    args.func(args)

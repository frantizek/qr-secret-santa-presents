"""Fallar si los nombres se publican antes del 24 de diciembre.

Lo usan los workflows de CI y de publicación. Solo lee el archivo generado y la
lista de archivos rastreados; nunca imprime nombres, códigos ni contenido.
"""

import datetime as dt
import json
import pathlib
import subprocess
import sys

ARCHIVO = pathlib.Path("docs/datos/nombres.json")
PRIVADOS = ("people.json", "output", ".env")


def archivos_privados_rastreados() -> list[str]:
    salida = subprocess.run(
        ["git", "ls-files", *PRIVADOS],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return [linea for linea in salida.splitlines() if linea.strip()]


def main() -> int:
    privados = archivos_privados_rastreados()
    if privados:
        print("::error::Datos privados rastreados por git: " + ", ".join(privados))
        return 1

    if not ARCHIVO.exists():
        print(f"Guardia de privacidad OK: no existe {ARCHIVO}")
        return 0

    datos = json.loads(ARCHIVO.read_text(encoding="utf-8"))
    nombres = datos.get("nombres") or {}
    if not nombres:
        print("Guardia de privacidad OK: 0 nombres publicados")
        return 0

    revelado = datos.get("reveladoEn")
    if not revelado:
        print(f"::error::{len(nombres)} nombres publicados sin fecha de revelación")
        return 1

    try:
        fecha = dt.datetime.fromisoformat(str(revelado).replace("Z", "+00:00"))
    except ValueError:
        print(f"::error::Fecha de revelación inválida: {revelado!r}")
        return 1
    if fecha.tzinfo is None:
        fecha = fecha.replace(tzinfo=dt.timezone.utc)

    limite = dt.datetime(fecha.year, 12, 24, tzinfo=dt.timezone.utc)
    if fecha < limite:
        print(
            "::error::"
            f"Revelación del {fecha.date().isoformat()} anterior al 24 de diciembre"
        )
        return 1

    print(
        "Guardia de privacidad OK: "
        f"{len(nombres)} nombres revelados el {fecha.date().isoformat()}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

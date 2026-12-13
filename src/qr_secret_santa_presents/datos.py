"""Personas, códigos únicos y archivo de secretos."""

import json
import secrets
from pathlib import Path

from .formas import FORMAS

ALFABETO = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"  # sin 0/O, 1/I/L
LARGO_CODIGO = 5

RUTA_PERSONAS = Path("people.json")
RUTA_EJEMPLO = Path("people.ejemplo.json")


def cargar(ruta=RUTA_PERSONAS):
    ruta = Path(ruta)
    if not ruta.exists():
        raise SystemExit(
            f"No encuentro {ruta}.\n"
            f"Copia {RUTA_EJEMPLO} a {ruta} y edita los nombres."
        )
    try:
        personas = json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"{ruta} no es JSON válido: {error}") from error

    if not isinstance(personas, list) or not personas:
        raise SystemExit(f"{ruta} debe ser una lista con al menos una persona.")
    for persona in personas:
        if not str(persona.get("nombre", "")).strip():
            raise SystemExit(f"Cada persona necesita un 'nombre' en {ruta}.")
    return personas


def _nuevo_codigo(usados):
    while True:
        codigo = "".join(secrets.choice(ALFABETO) for _ in range(LARGO_CODIGO))
        if codigo not in usados:
            return codigo


def asignar_codigos(personas):
    """Asigna códigos y formas que falten. Devuelve la lista modificada."""
    usados = {str(p["codigo"]).upper() for p in personas if p.get("codigo")}
    for persona in personas:
        if persona.get("codigo"):
            persona["codigo"] = str(persona["codigo"]).strip().upper()
        else:
            persona["codigo"] = _nuevo_codigo(usados)

        formas = persona.get("formas")
        if not formas:
            formas = [secrets.choice(list(FORMAS))]
        if isinstance(formas, str):
            formas = [formas]
        desconocidas = [f for f in formas if f not in FORMAS]
        if desconocidas:
            raise SystemExit(
                f"Forma desconocida {desconocidas} para {persona['nombre']}. "
                f"Opciones: {', '.join(FORMAS)}"
            )
        persona["formas"] = formas

    codigos = [p["codigo"] for p in personas]
    if len(codigos) != len(set(codigos)):
        raise SystemExit("Hay códigos repetidos en people.json.")
    return personas


def guardar(personas, ruta=RUTA_PERSONAS):
    ruta = Path(ruta)
    ruta.write_text(
        json.dumps(personas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def secreto(personas):
    """Solo código y nombre: esto es lo único que se sube como secreto."""
    return [{"codigo": p["codigo"], "nombre": p["nombre"]} for p in personas]

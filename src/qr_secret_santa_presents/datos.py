"""Personas, códigos únicos y archivo de secretos."""

import json
import secrets
from pathlib import Path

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
    for indice, persona in enumerate(personas, start=1):
        if not isinstance(persona, dict):
            raise SystemExit(f"Cada entrada de {ruta} debe ser un objeto (fila {indice}).")
        nombre = str(persona.get("nombre", "")).strip()
        if not nombre:
            raise SystemExit(f"Cada persona necesita un 'nombre' en {ruta} (fila {indice}).")
        persona["nombre"] = nombre

        regalos = persona.get("regalos", 1)
        if isinstance(regalos, bool) or not isinstance(regalos, int):
            raise SystemExit(
                f"El valor 'regalos' de la fila {indice} debe ser un número entero (0 o más)."
            )
        if regalos < 0:
            raise SystemExit(
                f"El valor 'regalos' de la fila {indice} no puede ser negativo."
            )
        persona["regalos"] = regalos

    vistos = set()
    for persona in personas:
        clave = " ".join(persona["nombre"].casefold().split())
        if clave in vistos:
            raise SystemExit(
                f"Hay nombres repetidos en {ruta}. "
                "Usa un alias para distinguir a cada persona (por ejemplo, agrega "
                "un apellido o apodo)."
            )
        vistos.add(clave)
    return personas


def _nuevo_codigo(usados):
    while True:
        codigo = "".join(secrets.choice(ALFABETO) for _ in range(LARGO_CODIGO))
        if codigo not in usados:
            return codigo


def asignar_codigos(personas):
    """Asigna códigos que falten. Devuelve la lista modificada.

    Las personas con regalos == 0 se conservan en la lista pero no reciben
    código ni generan artefactos. Los códigos existentes se conservan.
    """
    usados = {
        str(p["codigo"]).strip().upper()
        for p in personas
        if p.get("codigo")
    }
    for persona in activos(personas):
        if persona.get("codigo"):
            persona["codigo"] = str(persona["codigo"]).strip().upper()
        else:
            persona["codigo"] = _nuevo_codigo(usados)
            usados.add(persona["codigo"])

    codigos = [str(p["codigo"]).strip().upper() for p in personas if p.get("codigo")]
    if len(codigos) != len(set(codigos)):
        raise SystemExit("Hay códigos repetidos en people.json.")
    return personas


def guardar(personas, ruta=RUTA_PERSONAS):
    ruta = Path(ruta)
    ruta.write_text(
        json.dumps(personas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def activos(personas):
    """Personas que sí tienen regalos (regalos > 0)."""
    return [p for p in personas if p.get("regalos", 1) > 0]


def secreto(personas):
    """Solo código y nombre: esto es lo único que se sube como secreto."""
    return [
        {"codigo": p["codigo"], "nombre": p["nombre"]}
        for p in activos(personas)
    ]

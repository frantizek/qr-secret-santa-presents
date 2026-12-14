"""Pruebas de datos: carga, validación y códigos."""

import json
import tempfile
import unittest
from pathlib import Path

from qr_secret_santa_presents import datos


class DatosTests(unittest.TestCase):
    def _ruta(self, contenido):
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        json.dump(contenido, tmp, ensure_ascii=False)
        tmp.close()
        self.addCleanup(lambda: Path(tmp.name).unlink(missing_ok=True))
        return Path(tmp.name)

    def test_cargar_regalos_por_defecto(self):
        ruta = self._ruta([{"nombre": "Ana"}])
        personas = datos.cargar(ruta)
        self.assertEqual(personas[0]["regalos"], 1)

    def test_cargar_rechaza_nombre_duplicado(self):
        ruta = self._ruta([{"nombre": "Ana"}, {"nombre": " ana "}])
        with self.assertRaises(SystemExit) as ctx:
            datos.cargar(ruta)
        self.assertIn("repetidos", str(ctx.exception))
        self.assertNotIn("Ana", str(ctx.exception))

    def test_cargar_rechaza_regalos_invalidos(self):
        ruta = self._ruta([{"nombre": "Ana", "regalos": -1}])
        with self.assertRaises(SystemExit) as ctx:
            datos.cargar(ruta)
        self.assertNotIn("Ana", str(ctx.exception))
        ruta = self._ruta([{"nombre": "Ana", "regalos": "dos"}])
        with self.assertRaises(SystemExit):
            datos.cargar(ruta)
        ruta = self._ruta([{"nombre": "Ana", "regalos": True}])
        with self.assertRaises(SystemExit):
            datos.cargar(ruta)

    def test_cargar_rechaza_entrada_invalida_o_sin_nombre(self):
        ruta = self._ruta(["no-es-objeto"])
        with self.assertRaises(SystemExit):
            datos.cargar(ruta)
        ruta = self._ruta([{"nombre": "   "}])
        with self.assertRaises(SystemExit):
            datos.cargar(ruta)

    def test_asignar_codigos_preserva_existente_y_omite_cero(self):
        personas = [
            {"nombre": "Ana", "regalos": 1, "codigo": "abc12"},
            {"nombre": "Beto", "regalos": 0},
            {"nombre": "Caro", "regalos": 2},
        ]
        resultado = datos.asignar_codigos(personas)
        self.assertEqual(resultado[0]["codigo"], "ABC12")
        self.assertNotIn("codigo", resultado[1])
        self.assertIn("codigo", resultado[2])
        self.assertEqual(len(resultado[2]["codigo"]), datos.LARGO_CODIGO)

    def test_asignar_codigos_rechaza_duplicados(self):
        personas = [
            {"nombre": "Ana", "regalos": 1, "codigo": "ABC12"},
            {"nombre": "Beto", "regalos": 1, "codigo": "abc12"},
        ]
        with self.assertRaises(SystemExit):
            datos.asignar_codigos(personas)

    def test_secreto_solo_activos(self):
        personas = [
            {"nombre": "Ana", "regalos": 1, "codigo": "AAA11"},
            {"nombre": "Beto", "regalos": 0},
            {"nombre": "Caro", "regalos": 3, "codigo": "BBB22"},
        ]
        self.assertEqual(
            datos.secreto(personas),
            [
                {"codigo": "AAA11", "nombre": "Ana"},
                {"codigo": "BBB22", "nombre": "Caro"},
            ],
        )


if __name__ == "__main__":
    unittest.main()

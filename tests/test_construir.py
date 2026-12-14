"""Pruebas de construcción de artefactos."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from qr_secret_santa_presents import cli


class ConstruirTests(unittest.TestCase):
    def test_construir_expande_etiquetas_y_omite_cero(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            salida = base / "output"
            docs = base / "docs"
            personas = [
                {"nombre": "Ana", "regalos": 2, "codigo": "AAA11"},
                {"nombre": "Beto", "regalos": 0},
                {"nombre": "Caro", "regalos": 1, "codigo": "BBB22"},
            ]
            with patch.object(cli, "SALIDA", salida), patch.object(cli, "DOCS", docs), patch.object(
                cli.datos, "cargar", return_value=personas
            ), patch.object(cli.datos, "guardar") as guardar:
                activas, imagenes = cli.construir("https://example.test")

            self.assertEqual([p["codigo"] for p in activas], ["AAA11", "BBB22"])
            self.assertEqual(set(imagenes.keys()), {"AAA11", "BBB22"})
            self.assertTrue((salida / "qr_AAA11.png").exists())
            self.assertTrue((salida / "qr_BBB22.png").exists())
            self.assertFalse((salida / "qr_.png").exists())
            self.assertTrue((salida / "etiquetas.pdf").exists())
            guardar.assert_called_once()
            guardadas = guardar.call_args.args[0]
            self.assertEqual(guardadas[1]["nombre"], "Beto")
            self.assertNotIn("codigo", guardadas[1])

            secreto = json.loads((salida / "_personas.json").read_text(encoding="utf-8"))
            self.assertEqual(
                secreto,
                [
                    {"codigo": "AAA11", "nombre": "Ana"},
                    {"codigo": "BBB22", "nombre": "Caro"},
                ],
            )

            sitio = json.loads((docs / "datos" / "sitio.json").read_text(encoding="utf-8"))
            self.assertEqual(sitio["regalos"], 2)
            nombres = json.loads((docs / "datos" / "nombres.json").read_text(encoding="utf-8"))
            self.assertEqual(nombres, {"nombres": {}})


if __name__ == "__main__":
    unittest.main()

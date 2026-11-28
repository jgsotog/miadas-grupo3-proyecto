import sys
import tempfile
import unittest
import re
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as presentation


class PresentationTests(unittest.TestCase):
    def setUp(self):
        self.client = presentation.app.test_client()

    def test_slide_page_and_fragments(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(len(re.findall(r'<section class="slide[^"]*" id="slide-\d+"', page.get_data(as_text=True))), 8)
        for name in presentation.FRAGMENTS:
            with self.subTest(fragment=name):
                response = self.client.get(f"/api/fragmentos/{name}")
                self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
                self.assertTrue(response.get_json()["code"])

    def test_real_data_demonstrations(self):
        expected_samples = {"5": 373, "3": 985, "2": 2021}
        for margin, sample in expected_samples.items():
            with self.subTest(margin=margin):
                response = self.client.get(f"/api/demostraciones/muestreo?margen={margin}")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.get_json()["rows"][0], [12726, f"{margin} %", sample])

        missing = self.client.get("/api/demostraciones/faltantes").get_json()
        self.assertEqual(missing["rows"][0], ["Ingreso laboral del hogar", 1200, 9.4])
        self.assertEqual(missing["rows"][2], ["Autoconsumo alimentario", 9093, 71.5])
        incomes = self.client.get("/api/demostraciones/ingresos").get_json()
        self.assertEqual(incomes["rows"][0], ["Rural", 3115, 1948.5, 975.0])
        self.assertEqual(incomes["rows"][1], ["Urbana", 9611, 4325.77, 1634.0])
        normalized = self.client.get("/api/demostraciones/normalizacion").get_json()
        self.assertEqual(normalized["rows"], [["Original", 3.35], ["log1p", -1.11]])

    def test_invalid_requests_and_missing_data_are_explicit(self):
        self.assertEqual(self.client.get("/api/demostraciones/ejecutar").status_code, 404)
        self.assertEqual(self.client.get("/api/fragmentos/no-existe").status_code, 404)
        self.assertEqual(self.client.get("/api/demostraciones/muestreo?margen=99").status_code, 400)
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(presentation, "DATA_PATH", Path(temp_dir) / "inexistente.csv"):
                response = self.client.get("/api/demostraciones/ingresos")
                self.assertEqual(response.status_code, 500)
                self.assertIn("No se encontró", response.get_json()["error"])
            duplicate_data = Path(temp_dir) / "duplicados.csv"
            duplicate_data.write_text("folio\nhogar-1\nhogar-1\n", encoding="utf-8")
            with patch.object(presentation, "DATA_PATH", duplicate_data):
                response = self.client.get("/api/demostraciones/muestreo")
                self.assertEqual(response.status_code, 500)
                self.assertIn("folio único", response.get_json()["error"])


if __name__ == "__main__":
    unittest.main()

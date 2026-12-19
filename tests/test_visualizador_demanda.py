from datetime import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from cargador_modelos import _leer_archivo_modelo
from gestor_demanda import crear_ventana_temporal, generar_demanda_prevista
from visualizador_demanda import agregar_por_granularidad


class TestVisualizadorDemanda(unittest.TestCase):
    def setUp(self):
        self.fechas = [
            datetime(2026, 12, 19, 10, 0),
            datetime(2026, 12, 19, 10, 30),
            datetime(2026, 12, 19, 11, 0),
        ]
        self.valores = [100.0, 200.0, 300.0]

    def test_ventana_temporal(self):
        ventana = crear_ventana_temporal({"fechas": self.fechas})
        self.assertEqual(ventana["total_pasos"], 3)
        self.assertEqual(ventana["inicio"], self.fechas[0])
        self.assertEqual(ventana["fin"], self.fechas[-1])

    def test_generar_demanda_prevista(self):
        ruta_modelo = os.path.join(os.path.dirname(__file__), "modelo_serie_temporal.joblib")
        paquete = _leer_archivo_modelo(ruta_modelo)
        ventana = crear_ventana_temporal({"fechas": self.fechas})
        res = generar_demanda_prevista(ventana, paquete)
        self.assertIsNotNone(res)
        self.assertEqual(len(res["demanda_prevista"]), 3)

    def test_granularidad_horaria(self):
        f_agr, v_agr = agregar_por_granularidad(self.fechas, self.valores, "Por hora")
        self.assertEqual(len(f_agr), 2)
        self.assertAlmostEqual(v_agr[0], 150.0)
        self.assertAlmostEqual(v_agr[1], 300.0)


if __name__ == "__main__":
    unittest.main()
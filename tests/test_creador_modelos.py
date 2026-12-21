"""Comprueba la persistencia real de los dos modelos sin escribir en src/modelos/."""
from datetime import datetime, timedelta
from importlib import import_module
from pathlib import Path

import numpy as np
import pytest
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression

from src.cargador_modelos import _leer_archivo_modelo


@pytest.fixture
def creador(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "src"))
    modulo = import_module("creador_modelos")
    monkeypatch.setattr(modulo, "__file__", str(tmp_path / "creador_modelos.py"))
    return modulo


@pytest.fixture
def modelos_guardados(creador, monkeypatch, tmp_path):
    filas = [
        [datetime(2026, 12, 14) + timedelta(hours=i),
         float(27000 + 1000 * np.sin(i * np.pi / 12) + 2 * i)]
        for i in range(96)
    ]
    train, test = filas[:72], filas[72:]
    serie = [fila[1] for fila in filas]
    entradas_test = np.array([serie[i - 24:i] for i in range(72, 96)])
    predicciones_originales = {}
    guardar = creador.joblib.dump

    def guardar_y_recordar(paquete, ruta):
        predicciones_originales[Path(ruta).name] = (
            paquete["modelo"].predict(entradas_test).copy()
        )
        return guardar(paquete, ruta)

    monkeypatch.setattr(creador.joblib, "dump", guardar_y_recordar)
    mejor = creador.crear_modelos_cli(
        {"indice": {"fecha": 0, "demanda_real": 1}, "filas": filas},
        (train, test),
    )
    return tmp_path / "modelos", entradas_test, predicciones_originales, mejor


@pytest.mark.parametrize("archivo,tipo", [
    ("regresion_lineal.joblib", LinearRegression),
    ("random_forest.joblib", RandomForestRegressor),
])
def test_guardado_y_recuperacion_conservan_predicciones(modelos_guardados, archivo, tipo):
    carpeta, entradas, originales, _ = modelos_guardados
    ruta = carpeta / archivo
    assert ruta.is_file()
    recuperado = _leer_archivo_modelo(str(ruta))

    assert isinstance(recuperado["modelo"], tipo)
    assert recuperado["variable"] == "demanda_real"
    assert recuperado["columna_entrada"] == "demanda_real"
    assert recuperado["paso_temporal"] == "1:00:00"
    assert recuperado["hiperparametros"]["n_lags"] == 24
    assert set(recuperado["metricas"]) == {"MAE", "RMSE", "MAPE"}
    assert all(np.isfinite(v) and v >= 0 for v in recuperado["metricas"].values())
    np.testing.assert_array_equal(
        recuperado["modelo"].predict(entradas), originales[archivo]
    )


def test_selecciona_el_modelo_con_menor_rmse(modelos_guardados):
    carpeta, _, _, mejor = modelos_guardados
    paquetes = [_leer_archivo_modelo(str(ruta)) for ruta in carpeta.glob("*.joblib")]
    assert len(paquetes) == 2
    assert mejor["metricas"]["RMSE"] == min(p["metricas"]["RMSE"] for p in paquetes)


def test_datos_insuficientes_no_guardan_modelos(creador, tmp_path, capsys):
    filas = [[datetime(2026, 12, 14) + timedelta(hours=i), float(i + 1)] for i in range(30)]
    resultado = creador.crear_modelos_cli(
        {"indice": {"fecha": 0, "demanda_real": 1}, "filas": filas},
        (filas[:25], filas[25:]),
    )
    assert resultado is None
    assert "[ERROR]" in capsys.readouterr().out
    assert not (tmp_path / "modelos").exists()

from datetime import datetime
import inspect
import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from cargador_modelos import _leer_archivo_modelo
from entrada_datos import converter_valor
from gestor_demanda import crear_ventana_temporal, generar_demanda_prevista
from visualizador_demanda import agregar_por_granularidad, lanzar_visualizador


def test_converter_valor():
    assert converter_valor(" 42.5 ") == 42.5
    assert converter_valor("") is None
    assert converter_valor("2026-12-19 10:00:00") == datetime(2026, 12, 19, 10, 0)


def test_cargar_modelo_valido():
    ruta = os.path.join(os.path.dirname(__file__), "modelo_serie_temporal.joblib")
    paquete = _leer_archivo_modelo(ruta)
    assert paquete["metodo"] == "RandomForestRegressor"
    assert "modelo" in paquete


def test_cargar_modelo_inexistente():
    ruta_inexistente = os.path.join(os.path.dirname(__file__), "archivo_que_no_existe.joblib")
    with pytest.raises(FileNotFoundError):
        _leer_archivo_modelo(ruta_inexistente)


def test_ventana_temporal_y_prediccion():
    fechas = [
        datetime(2026, 12, 19, 10, 0),
        datetime(2026, 12, 19, 10, 30),
        datetime(2026, 12, 19, 11, 0),
    ]
    ventana = crear_ventana_temporal({"fechas": fechas})
    assert ventana["total_pasos"] == 3
    assert ventana["inicio"] == fechas[0]
    assert ventana["fin"] == fechas[-1]

    ruta = os.path.join(os.path.dirname(__file__), "modelo_serie_temporal.joblib")
    paquete = _leer_archivo_modelo(ruta)
    res = generar_demanda_prevista(ventana, paquete)
    assert res is not None
    assert len(res["demanda_prevista"]) == 3

    ventana["demanda_real"] = [100.0, 110.0, 120.0]
    res_lags = generar_demanda_prevista(ventana, paquete)
    assert res_lags is not None
    assert len(res_lags["demanda_prevista"]) == 3


def test_granularidad_temporal():
    fechas = [
        datetime(2026, 12, 19, 10, 0),
        datetime(2026, 12, 19, 10, 30),
        datetime(2026, 12, 19, 11, 0),
    ]
    valores = [100.0, 200.0, 300.0]
    f_agr, v_agr = agregar_por_granularidad(fechas, valores, "Por hora")
    assert len(f_agr) == 2
    assert v_agr == [150.0, 300.0]


def test_firma_lanzar_visualizador():
    params = inspect.signature(lanzar_visualizador).parameters
    assert "datos_iniciales" in params
    assert "paquete_modelo_inicial" in params
import numpy as np
import pytest

from src.entrenamiento import (
    preparar_datos,
    entrenar_modelo,
    evaluar_modelo,
)


def test_separacion_temporal():
    serie = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28]

    X_train, X_test, y_train, y_test = preparar_datos(serie)

    assert X_train.tolist() == [
        [10, 12, 14],
        [12, 14, 16],
        [14, 16, 18],
        [16, 18, 20],
        [18, 20, 22],
    ]
    assert y_train.tolist() == [16, 18, 20, 22, 24]
    assert X_test.tolist() == [[20, 22, 24], [22, 24, 26]]
    assert y_test.tolist() == [26, 28]


def test_entrenamiento_rechaza_muestras_desemparejadas():
    with pytest.raises(ValueError, match="una salida"):
        entrenar_modelo([[1, 2], [2, 3]], [3])


def test_entrenamiento_rechaza_valores_no_finitos():
    with pytest.raises(ValueError, match="vacíos o infinitos"):
        entrenar_modelo([[1, np.nan]], [3])


def test_serie_demasiado_corta():
    with pytest.raises(ValueError, match="Faltan datos"):
        preparar_datos([10, 12, 14, 16])


def test_evaluacion_calcula_metricas_sin_entrenar():
    class ModeloDePrueba:
        def fit(self, entradas, salidas):
            raise AssertionError("La evaluación no debe entrenar.")

        def predict(self, entradas):
            return np.array([12, 16])

    metricas = evaluar_modelo(
        ModeloDePrueba(),
        [[1], [2]],
        [10, 20],
    )

    assert metricas["MAE"] == pytest.approx(3)
    assert metricas["RMSE"] == pytest.approx(np.sqrt(10))


def test_entrenamiento_no_modifica_datos():
    entradas = np.array([[1, 2], [2, 3], [3, 4]])
    salidas = np.array([3, 4, 5])
    copia_entradas = entradas.copy()
    copia_salidas = salidas.copy()

    modelo = entrenar_modelo(entradas, salidas)

    np.testing.assert_array_equal(entradas, copia_entradas)
    np.testing.assert_array_equal(salidas, copia_salidas)
    assert np.isfinite(modelo.predict([[4, 5]])).all()


def test_prediccion_utiliza_retardos_de_demanda_real():
    from datetime import datetime, timedelta
    from src.gestor_demanda import (
        crear_ventana_temporal,
        generar_demanda_prevista,
    )

    class ModeloDePrueba:
        n_features_in_ = 3

        def predict(self, entradas):
            self.entradas_recibidas = entradas.copy()
            return np.zeros(len(entradas))

    modelo = ModeloDePrueba()
    fechas = [
        datetime(2026, 12, 20) + timedelta(hours=i)
        for i in range(5)
    ]

    ventana = crear_ventana_temporal({
        "fechas": fechas,
        "demanda_real": [10, 20, 30, 40, 50],
    })

    generar_demanda_prevista(
        ventana,
        {"modelo": modelo, "metodo": "ModeloDePrueba"},
    )

    np.testing.assert_array_equal(
        modelo.entradas_recibidas,
        [
            [10, 10, 10],
            [10, 10, 10],
            [10, 10, 20],
            [10, 20, 30],
            [20, 30, 40],
        ],
    )


def test_columnas_distintas_para_entrada_y_salida():
    X_train, X_test, y_train, y_test = preparar_datos(
        [1, 2, 3, 4, 5, 6, 7, 8],
        serie_salida=[10, 20, 30, 40, 50, 60, 70, 80],
    )

    assert X_train.tolist() == [
        [1, 2, 3],
        [2, 3, 4],
        [3, 4, 5],
        [4, 5, 6],
    ]
    assert y_train.tolist() == [40, 50, 60, 70]
    assert X_test.tolist() == [[5, 6, 7]]
    assert y_test.tolist() == [80]


def test_preprocesado_ordena_y_descarta_filas_incompletas(tmp_path):
    from src.entrada_datos import (
        leer_csv_para_modelo,
        preprocesar_datos_modelo,
    )

    ruta = tmp_path / "ejemplo.csv"
    ruta.write_text(
        "fecha,entrada,salida\n"
        "2026-12-20 04:00:00,4,40\n"
        "2026-12-20 02:00:00,2,20\n"
        "2026-12-20 01:00:00,1,10\n"
        "2026-12-20 03:00:00,3,30\n"
        "2026-12-20 05:00:00,5,50\n"
        "2026-12-20 06:00:00,,60\n",
        encoding="utf-8",
    )

    datos = leer_csv_para_modelo(ruta)
    limpios = preprocesar_datos_modelo(
        datos,
        {"fecha": "fecha", "entrada": "entrada", "salida": "salida"},
    )

    assert limpios["entrada"] == [1, 2, 3, 4, 5]
    assert limpios["salida"] == [10, 20, 30, 40, 50]
    assert limpios["fechas"] == sorted(limpios["fechas"])
    assert limpios["descartadas"] == 1


def test_csv_rechaza_columnas_repetidas(tmp_path):
    from src.entrada_datos import leer_csv_para_modelo

    ruta = tmp_path / "repetidas.csv"
    ruta.write_text("fecha,valor,valor\n2026-12-20,1,2\n")

    with pytest.raises(ValueError, match="repetidos"):
        leer_csv_para_modelo(ruta)


def test_prediccion_utiliza_columna_programada_seleccionada():
    from datetime import datetime, timedelta
    from src.gestor_demanda import (
        crear_ventana_temporal,
        generar_demanda_prevista,
    )

    class ModeloDePrueba:
        n_features_in_ = 3

        def predict(self, entradas):
            self.entradas_recibidas = entradas.copy()
            return np.zeros(len(entradas))

    modelo = ModeloDePrueba()

    ventana = crear_ventana_temporal({
        "fechas": [
            datetime(2026, 12, 20) + timedelta(hours=i)
            for i in range(5)
        ],
        "demanda_real": [100, 200, 300, 400, 500],
        "demanda_programada": [10, 20, 30, 40, 50],
    })

    generar_demanda_prevista(
        ventana,
        {
            "modelo": modelo,
            "metodo": "ModeloDePrueba",
            "columna_entrada": "demanda_programada",
        },
    )

    np.testing.assert_array_equal(
        modelo.entradas_recibidas[-2:],
        [[10, 20, 30], [20, 30, 40]],
    )
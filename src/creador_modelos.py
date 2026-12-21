import os
from datetime import datetime

import joblib
import numpy as np
from sklearn.linear_model import LinearRegression
from entrenamiento import entrenar_modelo, evaluar_modelo

def _lags(serie, n):
    X = [serie[i - n:i] for i in range(n, len(serie))]
    return np.array(X, dtype=float), np.array(serie[n:], dtype=float)


def crear_modelo_cli(datos: dict, n_lags: int = 24, pct_test: float = 0.2) -> dict | None:
    """Treina regressão linear com retardos sobre demanda_real e guarda o .joblib."""
    idx = datos["indice"]
    if "demanda_real" not in idx:
        print("[ERROR] Falta a columna 'demanda_real'.")
        return None

    serie = [f[idx["demanda_real"]] for f in datos["filas"]]
    serie = [v for v in serie if isinstance(v, float)]
    corte = int(len(serie) * (1 - pct_test))
    if corte <= n_lags + 1 or len(serie) - corte <= n_lags:
        print("[ERROR] Non hai datos suficientes para separar entrenamento/test.")
        return None

    train, test = serie[:corte], serie[corte - n_lags:]
    X_tr, y_tr = _lags(train, n_lags)
    X_te, y_te = _lags(test, n_lags)

    modelo = LinearRegression().fit(X_tr, y_tr)
    pred = modelo.predict(X_te)

    mae = float(np.mean(np.abs(y_te - pred)))
    rmse = float(np.sqrt(np.mean((y_te - pred) ** 2)))
    mask = y_te != 0
    mape = float(np.mean(np.abs((y_te[mask] - pred[mask]) / y_te[mask])) * 100)

    paso = "No determinado"
    if "fecha" in idx:
        fechas = [f[idx["fecha"]] for f in datos["filas"]]
        if len(fechas) > 1 and isinstance(fechas[0], datetime) and isinstance(fechas[1], datetime):
            paso = str(fechas[1] - fechas[0])

    paquete = {
        "modelo": modelo,
        "paso_temporal": paso,
        "variable": "demanda_real",
        "metodo": "Regresión lineal con retardos",
        "hiperparametros": {"n_lags": n_lags, "pct_test": pct_test},
        "metricas": {"MAE": mae, "RMSE": rmse, "MAPE": mape},
        "fecha_entrenamiento": datetime.now().isoformat(timespec="seconds"),
    }

    print(f"[OK] Entrenamento: {len(y_tr)} filas | Test: {len(y_te)} filas")
    print(f"[OK] MAE={mae:.2f}  RMSE={rmse:.2f}  MAPE={mape:.2f}%")

    ruta = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "tests", "modelo_creado.joblib")
    joblib.dump(paquete, ruta)
    print(f"[OK] Modelo gardado en {os.path.normpath(ruta)}")
    return paquete

def _lags(serie, n):
    X = [serie[i - n:i] for i in range(n, len(serie))]
    return np.array(X, dtype=float), np.array(serie[n:], dtype=float)


def _metricas(modelo, X, y):
    m = evaluar_modelo(modelo, X, y)
    mask = y != 0
    if mask.any():
        erro = np.abs((y[mask] - modelo.predict(X[mask])) / y[mask])
        m["MAPE"] = float(erro.mean() * 100)
    return m


def crear_modelos_cli(datos: dict, separacion: tuple, n_lags: int = 24) -> dict | None:
    """Treina os dous modelos, garda ambos e devolve o de menor RMSE."""
    idx = datos["indice"]
    cf, cd = idx["fecha"], idx["demanda_real"]
    train, test = separacion
    serie_tr = [f[cd] for f in train]
    serie_te = [f[cd] for f in test]
    if len(serie_tr) <= n_lags + 1:
        print(f"[ERROR] O entrenamento necesita máis de {n_lags + 1} filas.")
        return None

    X_tr, y_tr = _lags(serie_tr, n_lags)
    X_te, y_te = _lags(serie_tr[-n_lags:] + serie_te, n_lags)

    candidatos = [
        (tipo, metodo, entrenar_modelo(X_tr, y_tr, tipo))
        for tipo, metodo in (
            ("regresion_lineal", "Regresión lineal con retardos"),
            ("random_forest", "Random Forest con retardos"),
        )
    ]
    carpeta = os.path.join(os.path.dirname(os.path.realpath(__file__)), "modelos")
    os.makedirs(carpeta, exist_ok=True)

    paquetes = []
    for nome, metodo, modelo in candidatos:
        paquete = {
            "modelo": modelo,
            "paso_temporal": str(train[1][cf] - train[0][cf]),
            "variable": "demanda_real",
            "columna_entrada": "demanda_real",
            "metodo": metodo,
            "hiperparametros": {"n_lags": n_lags, **modelo.get_params()},
            "metricas": _metricas(modelo, X_te, y_te),
            "metricas_entrenamiento": _metricas(modelo, X_tr, y_tr),
        }
        for etiqueta, clave in (("treino", "metricas_entrenamiento"), ("test", "metricas")):
            texto = "  ".join(f"{k}={v:.2f}" for k, v in paquete[clave].items())
            print(f"[{metodo}] {etiqueta}: {texto}")
        joblib.dump(paquete, os.path.join(carpeta, f"{nome}.joblib"))
        paquetes.append(paquete)

    mellor = min(paquetes, key=lambda p: p["metricas"]["RMSE"])
    print(f"[OK] Modelos gardados en {carpeta}. Mellor: {mellor['metodo']}")
    return mellor
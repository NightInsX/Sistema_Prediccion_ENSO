import numpy as np
from sklearn.ensemble import RandomForestRegressor


def entrenar_modelo(X_entrenamiento, y_entrenamiento):
    """Entrena un modelo utilizando solo el conjunto de entrenamiento."""
    try:
        entradas = np.asarray(X_entrenamiento, dtype=float)
        salidas = np.asarray(y_entrenamiento, dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError("Los datos deben ser numéricos.") from error

    if entradas.ndim != 2:
        raise ValueError("Las entradas deben ser una matriz de filas y columnas.")

    if salidas.ndim != 1:
        raise ValueError("Las salidas deben ser una lista de valores.")

    if entradas.shape[0] == 0 or entradas.shape[1] == 0:
        raise ValueError("No hay suficientes datos para entrenar.")

    if entradas.shape[0] != salidas.shape[0]:
        raise ValueError("Debe haber una salida por cada fila de entrada.")

    if not np.isfinite(entradas).all() or not np.isfinite(salidas).all():
        raise ValueError("Los datos contienen valores vacíos o infinitos.")

    modelo = RandomForestRegressor(
        n_estimators=50,
        max_depth=5,
        random_state=42,
    )
    modelo.fit(entradas, salidas)

    return modelo
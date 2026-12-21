import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression


def entrenar_modelo(X_entrenamiento, y_entrenamiento, tipo="random_forest"):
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

    if tipo == "random_forest":
        modelo = RandomForestRegressor(n_estimators=50, max_depth=5, random_state=42)
    elif tipo == "regresion_lineal":
        modelo = LinearRegression()
    else:
        raise ValueError(f"Tipo de modelo desconocido: {tipo}")

    modelo.fit(entradas, salidas)
    return modelo


def preparar_datos(
    serie,
    retardos=3,
    proporcion_entrenamiento=0.8,
    serie_salida=None,):
    """Prepara entradas temporales y separa entrenamiento y test."""
    valores = np.asarray(serie, dtype=float)

    if valores.ndim != 1 or not np.isfinite(valores).all():
        raise ValueError("La serie debe contener valores numéricos finitos.")
    
    if serie_salida is None:
        objetivos = valores
    else:
        objetivos = np.asarray(serie_salida, dtype=float)

    if objetivos.ndim != 1 or len(objetivos) != len(valores):
        raise ValueError("Entrada y salida deben tener la misma longitud.")

    if not np.isfinite(objetivos).all():
        raise ValueError("La salida contiene valores no válidos.")

    if not isinstance(retardos, int) or retardos < 1:
        raise ValueError("El número de retardos debe ser un entero positivo.")

    if not 0 < proporcion_entrenamiento < 1:
        raise ValueError("La proporción de entrenamiento debe estar entre 0 y 1.")

    if len(valores) < retardos + 2:
        raise ValueError("Faltan datos para crear entrenamiento y test.")

    entradas = []
    salidas = []

    for posicion in range(retardos, len(valores)):
        entradas.append(valores[posicion - retardos:posicion])
        salidas.append(objetivos[posicion])

    entradas = np.asarray(entradas)
    salidas = np.asarray(salidas)

    corte = int(len(entradas) * proporcion_entrenamiento)

    if corte == 0 or corte == len(entradas):
        raise ValueError("La separación debe dejar datos en ambos conjuntos.")

    return (
        entradas[:corte],
        entradas[corte:],
        salidas[:corte],
        salidas[corte:],
    )


def evaluar_modelo(modelo, X_test, y_test):
    """Calcula los errores usando exclusivamente el conjunto de test."""
    entradas = np.asarray(X_test, dtype=float)
    reales = np.asarray(y_test, dtype=float)

    if entradas.ndim != 2 or reales.ndim != 1:
        raise ValueError("El formato de los datos de test es incorrecto.")

    if len(reales) == 0 or len(entradas) != len(reales):
        raise ValueError("El test debe contener entradas y salidas emparejadas.")

    if not np.isfinite(entradas).all() or not np.isfinite(reales).all():
        raise ValueError("Los datos de test contienen valores no válidos.")

    predicciones = np.asarray(modelo.predict(entradas), dtype=float)

    if predicciones.shape != reales.shape:
        raise ValueError("Las predicciones no tienen el tamaño esperado.")

    if not np.isfinite(predicciones).all():
        raise ValueError("El modelo ha generado predicciones no válidas.")

    errores = reales - predicciones

    return {
        "MAE": float(np.mean(np.abs(errores))),
        "RMSE": float(np.sqrt(np.mean(errores ** 2))),
    }
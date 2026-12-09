import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

# 1. Datos sintéticos de serie temporal y entrenamiento (ventana de 3 pasos)
rng = np.random.default_rng(42)
serie = np.sin(np.linspace(0, 20, 100)) * 50 + 200 + rng.normal(0, 2, 100)

X = np.column_stack([serie[i : -3 + i] for i in range(3)])
y = serie[3:]

modelo = RandomForestRegressor(n_estimators=50, max_depth=5, random_state=42)
modelo.fit(X, y)

pred_original = modelo.predict(X[-5:])
mae = float(mean_absolute_error(y, modelo.predict(X)))
rmse = float(np.sqrt(mean_squared_error(y, modelo.predict(X))))

# 2. Empaquetado del modelo junto con sus metadatos
paquete_modelo = {
    "modelo": modelo,
    "paso_temporal": "1 hora",
    "variable": "demanda_energetica_MW",
    "metodo": type(modelo).__name__,
    "hiperparametros": modelo.get_params(),
    "metricas": {
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
    },
}

# 3. Guardado y recuperación con joblib
ruta_archivo = "modelo_serie_temporal.joblib"
joblib.dump(paquete_modelo, ruta_archivo, compress=3)
print(f"Modelo guardado en '{ruta_archivo}'.")

paquete_cargado = joblib.load(ruta_archivo)
modelo_cargado = paquete_cargado["modelo"]

# 4. Verificación de integridad tras la carga
pred_cargada = modelo_cargado.predict(X[-5:])
assert np.allclose(pred_original, pred_cargada), "Las predicciones no coinciden"

print("Verificación exitosa: las predicciones tras cargar son idénticas.")
print(f"Variable: {paquete_cargado['variable']} | Paso: {paquete_cargado['paso_temporal']}")
print(f"Método: {paquete_cargado['metodo']} | Métricas: {paquete_cargado['metricas']}")
# Plan de Pruebas Funcionales, Informe de Resultados y CI (Historia #12)

## 1. Funcionalidades Identificadas (#40)
- **Carga de datos CSV (`entrada_datos.py`):** Lectura de archivos `.csv`, conversión automática de fechas/números y manejo de rutas inválidas.
- **Carga de modelos (`cargador_modelos.py`):** Deserialización de `.joblib`/`.pkl`, validación de estructura y control de archivos inexistentes o corruptos.
- **Gestión de demanda (`gestor_demanda.py`):** Creación de ventana temporal a partir del CSV e inferencia sobre toda la ventana.
- **Visualizador GUI (`visualizador_demanda.py`):** Renderizado de 4 paneles (Real, Programada, Prevista y Comparativa) y cambio de granularidad (`Original`, `Por hora`, `Diaria`).

## 2. Casos de Prueba Funcionales y Resultados (#41, #43)
| ID | Caso de Prueba | Entrada | Resultado Esperado | Estado |
|---|---|---|---|---|
| PF-01 | Carga CSV válido | `datos/demanda_cecoel.csv` | Parseo correcto de fechas y columnas MW | PASS |
| PF-02 | Carga modelo válido | `tests/modelo_serie_temporal.joblib` | Carga del regresor y metadatos (MAE/RMSE) | PASS |
| PF-03 | Modelo inexistente/corrupto | Ruta falsa / archivo dañado | Mensaje `[ERROR]` controlado sin caída | PASS |
| PF-04 | Generación demanda prevista | Ventana temporal + modelo | Vector de predicciones de longitud N | PASS |
| PF-05 | Visualización y granularidad | GUI Tkinter + cambio a `Por hora` | Actualización dinámica de las 4 gráficas | PASS |

## 3. Integración Continua con GitHub Actions (#44, #45, #47)
- **Archivo:** `.github/workflows/ci.yml`
- **Disparadores:** Eventos `push` y `pull_request` sobre `main`.
- **Ejecución:** Instala dependencias desde `requirements.txt` en `ubuntu-latest` y ejecuta `pytest -v` sobre `tests/`.
- **Correcciones aplicadas (#46):** Encapsulación de `entrada_datos.py` en funciones importables y validación de columnas requeridas antes de graficar.

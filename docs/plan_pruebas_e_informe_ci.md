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
- **Ejecución:** Instala dependencias desde `requirements.txt` en `ubuntu-latest` y ejecuta `python -m pytest -v` sobre `tests/`.
- **Correcciones aplicadas (#46):** Encapsulación de `entrada_datos.py` en funciones importables y validación de columnas requeridas antes de graficar.

## 4. Ampliación: entrenamiento y evaluación (historia #4)

Se incorpora entrenamiento desde la interfaz con RandomForestRegressor.
Las entradas utilizan tres valores anteriores de demanda real.
Las muestras se separan cronológicamente: aproximadamente el 80 %
para entrenamiento y el resto para test.

La evaluación calcula MAE y RMSE exclusivamente sobre test.

### Pruebas automáticas añadidas

| Prueba | Comprobación | Resultado |
|---|---|---|
| Separación temporal | Ventanas y salidas esperadas, conservando el orden | PASS |
| Muestras desemparejadas | Rechazo de entradas y salidas de distinta longitud | PASS |
| Valores no finitos | Rechazo de NaN en entrenamiento | PASS |
| Serie insuficiente | Rechazo de series demasiado cortas | PASS |
| Evaluación | MAE y RMSE conocidos, sin llamar a fit | PASS |
| Conservación de datos | Entrenar no modifica los arrays originales | PASS |
| Retardos de demanda real | El modelo recibe los valores anteriores de demanda real como entradas | PASS |

Resultado local: 13 pruebas superadas.
Comando: `.venv/bin/python -m pytest -v`.
GitHub Actions también finalizó correctamente.

### Comprobaciones manuales realizadas

- Entrenar sin CSV muestra un aviso.
- Entrenar con el CSV de ejemplo muestra éxito y número de muestras.
- La evaluación muestra MAE y RMSE: 439,80 MW en ambos casos.
- Solicitar información sin modelo muestra un aviso.
- Con un modelo entrenado, se muestran variable, paso temporal,
  método, hiperparámetros y métricas.
- Se comprobó la generación de gráficas con el modelo recién entrenado.

El CSV de cinco registros produce una muestra de entrenamiento
y una de test. Permite comprobar el funcionamiento, pero no evaluar
de forma fiable la calidad predictiva.

### Fallos detectados y correcciones

| Fallo | Corrección | Verificación |
|---|---|---|
| Modelo de ejemplo incompatible con scikit-learn 1.10.0 | Fijar scikit-learn==1.9.0 | Las dos pruebas de carga afectadas pasan |
| CI no encontraba el módulo src | Ejecutar python -m pytest -v | GitHub Actions pasa |
| La ventana temporal no incluía la demanda real para predecir | Incorporar demanda_real al diccionario de la ventana | Suite completa: 13 pruebas superadas |

La prueba test_prediccion_utiliza_retardos_de_demanda_real verifica
las entradas recibidas por el modelo y confirma el uso de retardos.

## Ampliación: selección de columnas y gráfica de evaluación

Se permite seleccionar las columnas temporal, de entrada y de salida.
El preprocesado elimina filas incompletas de las columnas seleccionadas,
ordena por fecha y rechaza fechas repetidas o valores no válidos.

La opción «Ver evaluación gráfica» compara las predicciones y
observaciones del conjunto de test, utilizando las columnas elegidas.

### Verificación

- Suite local: 16 pruebas superadas.
- Se comprueban columnas de entrada y salida distintas, ordenación,
  eliminación de filas incompletas y rechazo de encabezados repetidos.
- Prueba manual con datos/demanda_prueba.csv: aparecen tres predicciones
  y tres observaciones a las 12:00, 13:00 y 14:00 del 20/12/2026.
- Se corrigió la presentación del eje temporal cuando solo hay un punto.

El archivo demanda_prueba.csv contiene datos sintéticos y se utiliza
para comprobar el funcionamiento de la gráfica, no la precisión real
del sistema.

### Resultado final de la ampliación

La suite completa supera 17 pruebas en local. El último commit
de la pull request también supera GitHub Actions.

Se verifica que las predicciones utilizan los retardos de la
columna de entrada seleccionada, incluida demanda_programada.


## Verificación final del flujo de dos modelos — 21/12/2026

Se utilizó demanda_validacion_cli.csv, con 168 registros horarios
sintéticos: 144 filas para entrenamiento y 24 para test.

Comprobaciones manuales superadas:
- Entrenamiento y guardado de regresión lineal y Random Forest.
- Recuperación de ambos modelos desde sus archivos .joblib.
- Generación de predicciones y visualización de las cuatro gráficas.
- Cambio de granularidad de la comparativa a diaria.
- Consulta de información, hiperparámetros y métricas.
- Corrección de la unidad de MAPE a %, manteniendo MAE y RMSE en MW.

Random Forest en test: MAE 347,36 MW, RMSE 396,73 MW y MAPE 1,23 %.
Los datos sintéticos verifican el funcionamiento, no la precisión real.

Suite automática tras la corrección: 17 passed in 1.59s.

## Automatización del guardado y recuperación de ambos modelos — 21/12/2026

Se añade `tests/test_creador_modelos.py` con cuatro casos:

- Regresión lineal: creación del archivo `.joblib`, carga mediante el cargador del sistema y conservación exacta de las predicciones y metadatos comprobados.
- Random Forest: las mismas comprobaciones de persistencia y recuperación.
- Selección del modelo cuyo RMSE de test sea el menor de los dos.
- Rechazo de un conjunto de entrenamiento insuficiente sin generar archivos de modelos.

Las pruebas usan directorios temporales de Pytest y no sobrescriben los modelos de `src/modelos/`.

Resultado local: **21 passed in 34.30s**, ejecutando `.venv/bin/python -m pytest -v`. La ejecución de CI de esta ampliación queda pendiente de publicar los cambios.

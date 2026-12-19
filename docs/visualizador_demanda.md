# Documentación del Visualizador de Demanda (CECOEL)

## Descripción General
El módulo `src/visualizador_demanda.py` (apoyado en `src/gestor_demanda.py`) implementa la interfaz gráfica para contrastar la **demanda real instantánea**, la **demanda programada** y la **demanda prevista** por un modelo entrenado.

## Flujo de Uso
1. **Cargar CSV de Demanda:** Selecciona un fichero `.csv` con las columnas `fecha`, `demanda_real` y `demanda_programada` para construir la ventana temporal.
2. **Seleccionar Modelo:** Carga un modelo serializado (`.joblib` o `.pkl`) validado mediante `cargador_modelos.py`.
3. **Generar Demanda Prevista y Graficar:** Ejecuta la inferencia sobre toda la ventana temporal y renderiza cuatro paneles:
   - Panel 1: Demanda Real Instantánea.
   - Panel 2: Demanda Programada.
   - Panel 3: Demanda Prevista.
   - Panel 4: Comparativa superpuesta de las tres series.
4. **Granularidad Temporal:** Cada gráfica dispone de un selector independiente (`Original`, `Por hora`, `Diaria`) que recalcula dinámicamente el eje temporal.
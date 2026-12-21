# Sistema de predicción de demanda eléctrica y generación renovable para Red Eléctrica de España

> Plataforma de predicción de series temporales basada en aprendizaje automático, desarrollada por **MLSoft**.

## Descripción

Este proyecto consiste en el desarrollo de un sistema de estimación de demanda eléctrica y previsión de generación de energía renovable para **Red Eléctrica de España (REE, filial de Redeia)**, en concreto para sus centros operativos **CECOEL** y **CECRE**, operadores autorizados, comercializadores eléctricos y clientes finales.

## Visión del producto

Una plataforma integral «llave en mano», desplegada en un proveedor de Cloud, que combina modelos de aprendizaje automático con datos de demanda programada, demanda real instantánea y telemetría renovable para:

- Estimar la demanda eléctrica, con un objetivo de **error medio inferior al 1,5 %–2 %**.
- Predecir la generación renovable.
- Alertar sobre la necesidad de arrancar generación síncrona.
- Permitir el **reentrenamiento y despliegue autónomo** de modelos sin depender de terceros.

A diferencia de soluciones fragmentadas o dependientes de mantenimiento externo, el producto ofrece **operación autosuficiente desde la propia aplicación**, con modos diferenciados de acceso (**público** y **privado**) y soporte a la estabilidad de frecuencia de red y al equilibrio generación-demanda en tiempo real.

## Producto inicial (MVP)

Una aplicación con interfaz gráfica que permite:

- Crear y visualizar modelos de predicción de series temporales a partir de datos almacenados en archivos de texto (`.csv`).
- Obtener la métrica general de un modelo optimizado, a partir de los modelos entrenados y validados.
- Guardar y cargar modelos.
- Reentrenar modelos con nuevos datos y obtener un nuevo modelo optimizado.

## Estructura del repositorio

```text
Sistema_Prediccion_ENSO/
├── .github/
│   └── workflows/
│       └── ci.yml                   # Integración continua (GitHub Actions)
├── datos/                           # Conjuntos de datos de entrada en formato CSV
├── docs/                            # Documentación técnica, capturas e informe de pruebas
├── src/                             # Código fuente de la aplicación
│   ├── main.py                      # Menú principal interactivo (CLI)
│   ├── entrada_datos.py             # Carga y validación de ficheros CSV
│   ├── preprocesado.py              # Valores inexistentes y separación temporal
│   ├── entrenamiento.py             # Definición, entrenamiento y evaluación de modelos
│   ├── creador_modelos.py           # Comparación y guardado de los dos modelos
│   ├── cargador_modelos.py          # Carga y verificación de modelos (.joblib / .pkl)
│   ├── gestor_demanda.py            # Ventana temporal e inferencia de demanda prevista
│   ├── visualizador_demanda.py      # Interfaz gráfica (Tkinter + Matplotlib)
│   └── modelos/                     # Modelos generados desde el menú
├── tests/                           # Pruebas unitarias y funcionales con Pytest
│   ├── poc_serializacion.py         # Script de generación del modelo de prueba
│   ├── modelo_serie_temporal.joblib # Modelo serializado de ejemplo
│   └── test_sistema_enso.py         # Suite de pruebas automatizadas
├── README.md                        # Documentación principal del proyecto
└── requirements.txt                 # Dependencias del proyecto

```

---

## Guía de instalación y despliegue

### Requisitos previos

- **Python 3.10 o superior** (con soporte para `tkinter` incluido en la instalación estándar).
- **Git** para clonar el repositorio.

### Pasos de instalación

1. **Clonar el repositorio:**
   ```bash
   git clone  https://github.com/NightInsX/Sistema_Prediccion_ENSO.git
   cd Sistema_Prediccion_ENSO
   ```

2. **Crear y activar un entorno virtual (recomendado):**
   - En Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - En Linux / macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

### Ejecución de la aplicación

- **Desde el menú interactivo en consola (CLI):**
  ```bash
  python src/main.py
  ```
- **Directamente en modo interfaz gráfica (GUI):**
  ```bash
  python src/visualizador_demanda.py
  ```

---

## Manual de usuario

### 1. Interfaz de línea de comandos (`main.py`)

Al iniciar `src/main.py`, la cabecera muestra en todo momento el estado de los datos y del modelo cargados en memoria, junto con las siguientes opciones:

1. **Cargar datos de entrada (`.csv`):** lee un fichero desde `datos/` (o mediante ruta completa), detecta automáticamente tipos de fecha y valores numéricos, y valida las columnas obligatorias (`fecha`, `demanda_real`, `demanda_programada`).
2. **Cargar modelo predictivo guardado (`.joblib` / `.pkl`):** deserializa el paquete del modelo y comprueba que contiene todos los metadatos requeridos (`modelo`, `metodo`, `variable`, `parametros`, `metricas`, `fecha_entrenamiento`).
3. **Ver información del modelo cargado:** muestra en consola los metadatos, hiperparámetros y métricas del modelo activo.
4. **Realizar predicción / visualizar resultados:** abre el visualizador gráfico transfiriendo automáticamente los datos y el modelo ya cargados en sesión.
5. **Preprocesar datos:** informa de los valores inexistentes de `demanda_real` y de los saltos temporales. Permite eliminar filas o rellenar con media, mediana o una constante, previa confirmación.
6. **Separar en entrenamiento y test:** pide el tamaño de las ventanas en días, respetando el orden temporal. Requiere el paso 5.
7. **Entrenar y evaluar:** entrena los dos modelos, muestra MAE, RMSE y MAPE, los guarda en `src/modelos/` y deja cargado el de menor RMSE en test. Requiere el paso 6.

![Menú principal en consola](docs/capturas/cli.png)

### 2. Visualizador gráfico (`visualizador_demanda.py`)

La ventana gráfica permite operar de forma autónoma o recibir los recursos precargados desde la CLI:

1. **Panel superior de controles:**
   - **1. Cargar CSV de Demanda:** abre el selector de ficheros para importar una serie temporal.
   - **2. Seleccionar Modelo (`.joblib` / `.pkl`):** carga un modelo predictivo serializado.
   - **3. Generar Demanda Prevista y Graficar:** construye la ventana temporal, ejecuta la inferencia del modelo y actualiza las gráficas.
2. **Selector de granularidad temporal:** permite cambiar de forma independiente la resolución del eje temporal (`Original`, `Por hora` o `Diaria`) en cada una de las cuatro subgráficas.
3. **Panel de visualización (4 gráficas):**
   - **Gráfica 1:** Demanda Real Instantánea (MW).
   - **Gráfica 2:** Demanda Programada (MW).
   - **Gráfica 3:** Demanda Prevista por el modelo (MW).
   - **Gráfica 4:** Comparativa superpuesta de las tres curvas.

![Visualizador gráfico de demanda](docs/capturas/gui.png)

---

## Modelos predictivos

Ambos modelos se definen en `entrenamiento.py` y, desde el menú, usan los 24 valores anteriores de demanda real, las mismas ventanas y las mismas métricas:

- **Regresión lineal:** modelo de referencia, simple y rápido.
- **Random Forest** (50 árboles, profundidad máxima 5): capta relaciones no lineales, pero no extrapola fuera del rango visto en entrenamiento.

La evaluación es a un paso: cada predicción usa los valores reales anteriores, por lo que no mide el error a medio plazo.

### Librerías analizadas

| Librería | Ventajas | Inconvenientes |
|---|---|---|
| scikit-learn | Interfaz común, sencilla y bien documentada | Los retardos y la separación temporal se hacen a mano |
| statsmodels | ARIMA, suavizado exponencial e intervalos de predicción | Requiere más conocimiento estadístico |

Se eligió scikit-learn por su simplicidad.

## Pruebas automatizadas e Integración Continua (Sprint 2)

En este incremento se ha incorporado la verificación automática del código mediante **Pytest** y un flujo de integración continua con **GitHub Actions**:

- **Mejoras integradas en el incremento:**
  - Conexión directa del estado cargado en `main.py` hacia `visualizador_demanda.py`.
  - Soporte de lectura de CSV con codificación `utf-8-sig` (BOM) y filtrado seguro de celdas vacías o no numéricas.
  - Construcción de ventanas autorregresivas de retardos en `generar_demanda_prevista` coherentes con el entrenamiento del modelo en `poc_serializacion.py`.
  - Unificación de la batería de pruebas en `tests/test_sistema_enso.py`.

### Ejecución local de pruebas

Para lanzar toda la suite de pruebas desde la raíz del proyecto:

```bash
pytest -v
```

### Flujo de Integración Continua (`ci.yml`)

El archivo `.github/workflows/ci.yml` automatiza la validación en cada `push` y `pull_request` sobre las ramas `main` y `master`:

1. Descarga el código del repositorio (`actions/checkout@v4`).
2. Configura un entorno con **Python 3.11** (`actions/setup-python@v5`).
3. Instala las dependencias listadas en `requirements.txt`.
4. Ejecuta `pytest -v` y bloquea la integración si alguna prueba falla.

![Ejecución correcta en GitHub Actions](docs/capturas/actions.png)


## Entrenamiento y evaluación desde la interfaz
Este botón entrena solo un Random Forest, con 3 retardos y separación 80/20, y no guarda el modelo en disco. Sus errores no son comparables con los de la opción 7 del menú.

1. Ejecutar `python src/visualizador_demanda.py`.
2. Cargar un CSV con las columnas `fecha`, `demanda_real` y `demanda_programada`.
3. Pulsar «Entrenar nuevo modelo».

El modelo utiliza los tres valores anteriores de demanda real para predecir el siguiente. Las muestras se separan en orden temporal: aproximadamente un 80 % para entrenamiento y el resto para test.

Se muestran MAE y RMSE, calculados exclusivamente sobre el conjunto de test y expresados en MW. La interfaz avisa si faltan datos o se produce un error.

El CSV de ejemplo de cinco registros permite comprobar el funcionamiento, pero solo genera una muestra de entrenamiento y una de test; no permite valorar de forma fiable la calidad predictiva.

### Pruebas

Ejecutar desde la raíz del proyecto:

```bash
python -m pytest -v
```

Se han añadido seis pruebas de preparación temporal, validación de entradas, evaluación y conservación de los datos originales. La suite completa contiene doce pruebas.

Se fija `scikit-learn==1.9.0` para mantener la compatibilidad con el modelo de ejemplo guardado en el repositorio.

### Información del modelo

El botón «Información del modelo» abre una ventana con la variable
observada, el paso temporal, el método predictivo, sus hiperparámetros
y las métricas registradas. Si no hay modelo, se muestra un aviso.

La predicción utiliza los valores anteriores de demanda real cuando
están disponibles en la ventana temporal.

### Verificación del incremento

La suite completa pasó las 12 pruebas en local. GitHub Actions también
finalizó correctamente tras los últimos cambios.

Durante la verificación se corrigieron dos problemas:
- Incompatibilidad del modelo guardado con scikit-learn 1.10.0:
  se fijó la versión 1.9.0.
- Error de importación de src en CI:
  se cambió la ejecución a python -m pytest -v.

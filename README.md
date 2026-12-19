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
├── .github/workflows/       # Integración continua (GitHub Actions)
├── datos/                   # Conjuntos de datos de entrada en formato CSV
├── docs/                    # Documentación técnica, plan e informe de pruebas
├── src/                     # Código fuente de la aplicación
│   ├── main.py              # Menú principal interactivo (CLI)
│   ├── entrada_datos.py     # Carga y validación de ficheros CSV
│   ├── cargador_modelos.py  # Carga y verificación de modelos (.joblib / .pkl)
│   ├── gestor_demanda.py    # Ventana temporal e inferencia de demanda prevista
│   └── visualizador_demanda.py # Interfaz gráfica (Tkinter + Matplotlib)
├── tests/                   # Pruebas unitarias y funcionales con Pytest
└── requirements.txt         # Dependencias del proyecto
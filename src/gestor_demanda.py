from datetime import datetime
import numpy as np
from cargador_modelos import cargar_modelo_cli
from entrada_datos import cargar_datos_cli


def cargar_demanda_csv() -> dict | None:
    """Tarea #32: Carga demanda real instantánea y programada desde CSV."""
    datos_csv = cargar_datos_cli()
    if datos_csv is None:
        return None

    indice = datos_csv["indice"]
    columnas_requeridas = {"fecha", "demanda_real", "demanda_programada"}
    if not columnas_requeridas.issubset(indice.keys()):
        print(
            "[ERROR] El CSV debe contener las columnas: "
            "'fecha', 'demanda_real' y 'demanda_programada'."
        )
        return None

    filas_validas = [
        fila for fila in datos_csv["filas"]
        if len(fila) >= 3 and fila[indice["fecha"]] is not None
    ]
    if not filas_validas:
        print("[ERROR] El CSV no contiene registros temporales válidos.")
        return None

    return {
        "archivo": datos_csv["archivo"],
        "fechas": [fila[indice["fecha"]] for fila in filas_validas],
        "demanda_real": [float(fila[indice["demanda_real"]]) for fila in filas_validas],
        "demanda_programada": [float(fila[indice["demanda_programada"]]) for fila in filas_validas],
    }


def crear_ventana_temporal(datos_demanda: dict) -> dict:
    """Tarea #33: Construye la ventana temporal a partir de los pasos del CSV."""
    pasos = datos_demanda["fechas"]
    inicio = pasos[0]
    fin = pasos[-1]

    if len(pasos) > 1 and isinstance(pasos[0], datetime) and isinstance(pasos[1], datetime):
        delta = pasos[1] - pasos[0]
        resolucion = str(delta)
    else:
        resolucion = "No determinada"

    ventana = {
        "pasos": pasos,
        "inicio": inicio,
        "fin": fin,
        "total_pasos": len(pasos),
        "resolucion": resolucion,
    }
    print(
        f"\n[OK] Ventana temporal creada: {inicio} -> {fin} "
        f"({len(pasos)} pasos, intervalo: {resolucion})."
    )
    return ventana


def generar_demanda_prevista(ventana_temporal: dict, paquete_modelo: dict | None = None) -> dict | None:
    """Tarea #34: Selecciona el modelo (si no hay uno) y predice toda la ventana temporal."""
    if paquete_modelo is None:
        paquete_modelo = cargar_modelo_cli()
        if paquete_modelo is None:
            return None

    modelo = paquete_modelo["modelo"]
    pasos = ventana_temporal["pasos"]
    n_features = getattr(modelo, "n_features_in_", 1)

    # Construye la matriz de entrada X adaptada al número de variables que espera el modelo
    caracteristicas = []
    for i, paso in enumerate(pasos):
        hora = paso.hour if isinstance(paso, datetime) else i
        fila_x = [float(hora)] + [float(i)] * (n_features - 1)
        caracteristicas.append(fila_x[:n_features])

    X = np.array(caracteristicas, dtype=float)
    predicciones = modelo.predict(X).tolist()

    print(
        f"[OK] Curva de demanda prevista generada ({len(predicciones)} puntos) "
        f"con {paquete_modelo['metodo']}."
    )
    return {
        "modelo": paquete_modelo["metodo"],
        "demanda_prevista": predicciones,
    }


def ejecutar_flujo_demanda() -> dict | None:
    """Ejecuta en secuencia #32, #33 y #34 para verificar el flujo completo."""
    datos_demanda = cargar_demanda_csv()
    if datos_demanda is None:
        return None

    ventana = crear_ventana_temporal(datos_demanda)
    resultado_previsto = generar_demanda_prevista(ventana)
    if resultado_previsto is None:
        return None

    return {
        "ventana_temporal": ventana,
        "demanda_real": datos_demanda["demanda_real"],
        "demanda_programada": datos_demanda["demanda_programada"],
        "demanda_prevista": resultado_previsto["demanda_prevista"],
        "modelo": resultado_previsto["modelo"],
    }


if __name__ == "__main__":
    resumen = ejecutar_flujo_demanda()
    if resumen:
        print("\nResumen generado para el visualizador:")
        for i in range(min(5, len(resumen["ventana_temporal"]["pasos"]))):
            print(
                f"  {resumen['ventana_temporal']['pasos'][i]} | "
                f"Real: {resumen['demanda_real'][i]:.2f} MW | "
                f"Prog: {resumen['demanda_programada'][i]:.2f} MW | "
                f"Prev: {resumen['demanda_prevista'][i]:.2f} MW"
            )
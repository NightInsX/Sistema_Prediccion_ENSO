import os
import pickle
import joblib

CLAVES_REQUERIDAS = {
    "modelo",
    "paso_temporal",
    "variable",
    "metodo",
    "hiperparametros",
    "metricas",
}


def _leer_archivo_modelo(ruta: str) -> dict:
    """Deserializa un archivo .joblib o .pkl y valida su estructura."""
    if not os.path.isfile(ruta):
        raise FileNotFoundError(f"No se encontró el archivo en la ruta: '{ruta}'")

    extension = os.path.splitext(ruta)[1].lower()
    if extension == ".joblib":
        paquete = joblib.load(ruta)
    elif extension == ".pkl":
        with open(ruta, "rb") as f:
            paquete = pickle.load(f)
    else:
        raise ValueError(
            f"Formato '{extension or 'sin extensión'}' no soportado. Usa .joblib o .pkl."
        )

    if not isinstance(paquete, dict) or not CLAVES_REQUERIDAS.issubset(paquete.keys()):
        raise ValueError(
            "El archivo está corrupto o no contiene la estructura de modelo esperada."
        )

    return paquete


def mostrar_info_modelo(paquete: dict) -> None:
    """Imprime por consola los metadatos, hiperparámetros y métricas del modelo."""
    print("\n" + "=" * 55)
    print("INFORMACIÓN DEL MODELO CARGADO")
    print("=" * 55)

    print("\n[Descripción del modelo]")
    print(f"  - Variable observada : {paquete['variable']}")
    print(f"  - Paso temporal      : {paquete['paso_temporal']}")

    print("\n[Método predictivo e hiperparámetros]")
    print(f"  - Método             : {paquete['metodo']}")
    hiperparams = paquete.get("hiperparametros", {})
    if hiperparams:
        for clave, valor in hiperparams.items():
            print(f"    * {clave}: {valor}")
    else:
        print("    * Sin hiperparámetros registrados")

    print("\n[Métricas de evaluación]")
    metricas = paquete.get("metricas", {})
    if metricas:
        for metrica, valor in metricas.items():
            print(f"  - {metrica}: {valor}")
    else:
        print("  - Sin métricas registradas")
    print("=" * 55 + "\n")


def cargar_modelo_cli() -> dict | None:
    """Solicita la ruta por consola, gestiona errores y devuelve el paquete cargado."""
    while True:
        ruta = input(
            "Introduce la ruta del modelo (.joblib / .pkl) [o 'salir' para cancelar]: "
        ).strip().strip('"').strip("'")

        if ruta.lower() == "salir":
            print("Carga de modelo cancelada.")
            return None

        try:
            paquete = _leer_archivo_modelo(ruta)
            print(f"\n[OK] Modelo '{os.path.basename(ruta)}' cargado exitosamente.")
            mostrar_info_modelo(paquete)
            return paquete

        except FileNotFoundError as e:
            print(f"\n[ERROR] {e}")
        except ValueError as e:
            print(f"\n[ERROR] {e}")
        except (pickle.UnpicklingError, EOFError, Exception) as e:
            print(f"\n[ERROR] El archivo está dañado o es inválido ({type(e).__name__}).")

        reintentar = input("¿Deseas intentar cargar otro archivo? (s/n): ").strip().lower()
        if reintentar != "s":
            print("Operación finalizada sin cargar ningún modelo.")
            return None


if __name__ == "__main__":
    cargar_modelo_cli()
from cargador_modelos import cargar_modelo_cli, mostrar_info_modelo
from entrada_datos import cargar_datos_cli
from preprocesado import preprocesar_cli, separar_cli
from creador_modelos import crear_modelos_cli
from sklearn.linear_model import LinearRegression

def mostrar_estado(datos: dict | None, paquete_modelo: dict | None) -> None:
    """Muestra en la cabecera del menú qué recursos están cargados en memoria."""
    if datos is not None:
        estado_datos = f"{datos['archivo']} ({len(datos['filas'])} filas)"
    else:
        estado_datos = "No cargados"

    if paquete_modelo is not None:
        estado_modelo = (
            f"{paquete_modelo['metodo']} ({paquete_modelo['variable']})"
        )
    else:
        estado_modelo = "Ninguno"

    print("\n" + "=" * 55)
    print("  SISTEMA DE PREDICCIÓN DE SERIES TEMPORALES (ENSO)")
    print("=" * 55)
    print(f"  [Datos]: {estado_datos}  |  [Modelo]: {estado_modelo}")
    print("-" * 55)


def menu_principal() -> None:
    datos_actuales = None
    paquete_modelo = None
    preprocesado = False
    separacion = None

    while True:
        mostrar_estado(datos_actuales, paquete_modelo)
        print("1. Cargar datos de entrada (.csv)")
        print("2. Cargar modelo predictivo guardado (.joblib / .pkl)")
        print("3. Ver información del modelo cargado")
        print("4. Realizar predicción / visualizar resultados")
        print("5. Preprocesar datos")
        print("6. Separar en entrenamiento / test")
        print("7. Entrenar y evaluar modelos")
        print("0. Salir")

        opcion = input("\nSelecciona una opción: ").strip()

        if opcion == "1":
            nuevos_datos = cargar_datos_cli()
            if nuevos_datos is not None:
                datos_actuales = nuevos_datos
                preprocesado, separacion = False, None

        elif opcion == "2":
            nuevo_modelo = cargar_modelo_cli()
            if nuevo_modelo is not None:
                paquete_modelo = nuevo_modelo

        elif opcion == "3":
            if paquete_modelo is None:
                print("\n[AVISO] No hay ningún modelo cargado actualmente.")
            else:
                mostrar_info_modelo(paquete_modelo)

        elif opcion == "4":
            from visualizador_demanda import lanzar_visualizador
            print("\n[INFO] Abriendo interfaz gráfica del visualizador de demanda...")
            lanzar_visualizador(
                datos_iniciales=datos_actuales,
                paquete_modelo_inicial=paquete_modelo,
            )

        elif opcion == "5":
            if datos_actuales is None:
                print("\n[AVISO] Carga primeiro os datos.")
            else:
                limpos = preprocesar_cli(datos_actuales)
                if limpos is not None:
                    datos_actuales, preprocesado, separacion = limpos, True, None

        elif opcion == "6":
            if not preprocesado:
                print("\n[AVISO] Preprocesa primeiro os datos (opción 5).")
            else:
                separacion = separar_cli(datos_actuales)

        elif opcion == "7":
            if separacion is None:
                print("\n[AVISO] Separa primeiro os datos (opción 6).")
            else:
                novo = crear_modelos_cli(datos_actuales, separacion)
                if novo is not None:
                    paquete_modelo = novo

        elif opcion == "0":
            print("\nCerrando la aplicación. ¡Hasta pronto!")
            break

        else:
            print("\n[ERROR] Opción no válida. Introduce un número del menú.")


if __name__ == "__main__":
    menu_principal()
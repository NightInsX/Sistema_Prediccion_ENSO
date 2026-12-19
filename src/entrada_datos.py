from csv import reader
from datetime import datetime
import os

FORMATOS_DATA = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%Y-%m-%d %H:%M:%S",
    "%d/%m/%Y %H:%M:%S",
]


def converter_valor(valor):
    valor = valor.strip()

    if valor == "":
        return None

    try:
        return float(valor)
    except ValueError:
        pass

    for formato in FORMATOS_DATA:
        try:
            return datetime.strptime(valor, formato)
        except ValueError:
            pass

    return valor


def cargar_datos_cli() -> dict | None:
    """Lista los CSV de la carpeta datos/, permite elegir uno y devuelve su contenido."""
    ruta_directorio = os.path.dirname(os.path.realpath(__file__))
    if ruta_directorio.endswith("src"):
        ruta_datos = os.path.join(ruta_directorio, "..", "datos")
    else:
        ruta_datos = os.path.join(ruta_directorio, "datos")

    if not os.path.isdir(ruta_datos):
        print(f"Erro: non se atopou o directorio '{ruta_datos}'")
        return None

    ficheiros = [f for f in os.listdir(ruta_datos) if os.path.isfile(os.path.join(ruta_datos, f))]
    if not ficheiros:
        print("Erro: non hai ficheiros na carpeta datos/")
        return None

    print("\nFicheiros dispoñibles en datos/:")
    for i, file in enumerate(ficheiros):
        print(f"  {i} - {file}")

    try:
        escolla = int(input("Selecciona o número de ficheiro: "))
        datos = ficheiros[escolla]
    except (ValueError, IndexError):
        print("Cachis: selección non válida.")
        return None

    if not datos.endswith(".csv"):
        print("Erro: o ficheiro seleccionado non é un .csv")
        return None

    ruta_completa = os.path.join(ruta_datos, datos)
    try:
        with open(ruta_completa, "r", encoding="utf-8-sig") as f:
            contido = list(reader(f))

        if not contido:
            print("Erro: o ficheiro CSV está baleiro.")
            return None

        encabezado = contido[0]
        filas_datos = contido[1:]
        indice = {nome: i for i, nome in enumerate(encabezado)}
        print(indice)

        print("=" * 20, "\nEncabezado: ", f"\n{encabezado}")
        print("=" * 20, "\nPrimeiras liñas: ")
        for fila in filas_datos[:4]:
            print(fila)

        contido_chuli = [
            [converter_valor(valor) for valor in fila]
            for fila in filas_datos
        ]
        print(f"\n[OK] Ficheiro '{datos}' cargado ({len(contido_chuli)} filas).")

        return {
            "archivo": datos,
            "encabezado": encabezado,
            "indice": indice,
            "filas": contido_chuli,
        }

    except FileNotFoundError:
        print("Erro: ficheiro non atopado ou inválido")
        return None


if __name__ == "__main__":
    cargar_datos_cli()
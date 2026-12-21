from csv import reader, Sniffer, Error as CSVError
from datetime import datetime
import os
from math import isfinite

FORMATOS_DATA = [
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%Y-%m-%d %H:%M",
    "%d/%m/%Y %H:%M",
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

    if valor.count(",") == 1:
        try:
            return float(valor.replace(",", "."))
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
        contido = ler_csv_bruto(ruta_completa)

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

    except ValueError as e:
        print(f"Erro: {e}")
        return None

def leer_csv_para_modelo(ruta):
    """Lee un CSV y comprueba su estructura antes de seleccionar columnas."""
    contenido = ler_csv_bruto(ruta)

    if not contenido:
        raise ValueError("El archivo CSV está vacío.")

    encabezado = [nombre.strip() for nombre in contenido[0]]

    if not encabezado or any(nombre == "" for nombre in encabezado):
        raise ValueError("Todas las columnas deben tener un nombre.")

    if len(encabezado) != len(set(encabezado)):
        raise ValueError("El CSV contiene nombres de columna repetidos.")

    filas = []

    for numero, fila in enumerate(contenido[1:], start=2):
        if not fila or all(valor.strip() == "" for valor in fila):
            continue

        if len(fila) != len(encabezado):
            raise ValueError(
                f"La fila {numero} no tiene el número esperado de columnas."
            )

        filas.append([converter_valor(valor) for valor in fila])

    if not filas:
        raise ValueError("El CSV no contiene filas de datos.")

    return {
        "archivo": os.path.basename(ruta),
        "encabezado": encabezado,
        "indice": {
            nombre: posicion
            for posicion, nombre in enumerate(encabezado)
        },
        "filas": filas,
    }

def preprocesar_datos_modelo(datos, columnas):
    """Limpia las columnas seleccionadas y conserva su correspondencia."""
    indice = datos["indice"]
    registros = []
    descartadas = 0

    for fila in datos["filas"]:
        fecha = fila[indice[columnas["fecha"]]]
        entrada = fila[indice[columnas["entrada"]]]
        salida = fila[indice[columnas["salida"]]]

        if fecha is None or entrada is None or salida is None:
            descartadas += 1
            continue

        if not isinstance(fecha, datetime):
            raise ValueError("La columna temporal contiene fechas no válidas.")

        try:
            entrada = float(entrada)
            salida = float(salida)
        except (TypeError, ValueError) as error:
            raise ValueError(
                "Las variables seleccionadas deben ser numéricas."
            ) from error

        if not isfinite(entrada) or not isfinite(salida):
            raise ValueError("Las variables contienen valores infinitos o NaN.")

        registros.append((fecha, entrada, salida))

    registros.sort(key=lambda registro: registro[0])

    if len(registros) < 5:
        raise ValueError(
            "Se necesitan al menos cinco filas válidas para entrenar y evaluar."
        )

    for posicion in range(1, len(registros)):
        if registros[posicion][0] == registros[posicion - 1][0]:
            raise ValueError("Hay fechas repetidas en los datos seleccionados.")

    return {
        "fechas": [registro[0] for registro in registros],
        "entrada": [registro[1] for registro in registros],
        "salida": [registro[2] for registro in registros],
        "descartadas": descartadas,
    }

def ler_csv_bruto(ruta):
    """Deteta separador e aspas e devolve as linhas do CSV."""
    try:
        with open(ruta, "r", encoding="utf-8-sig", newline="") as f:
            mostra = f.read(8192)
            f.seek(0)
            if "\0" in mostra:
                raise ValueError("Archivo corrupto o binario.")
            d = Sniffer().sniff(mostra, delimiters=",;\t|")
            return list(reader(f, delimiter=d.delimiter, quotechar=d.quotechar))
    except (CSVError, UnicodeError, OSError) as e:
        raise ValueError(f"Formato de archivo inválido: {e}") from e

if __name__ == "__main__":
    cargar_datos_cli()
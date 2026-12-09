from csv import reader
import os
from datetime import datetime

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



ruta_directorio = os.path.dirname(os.path.realpath(__file__))
if ruta_directorio.endswith("src"):
    ruta_datos = ruta_directorio + "/../datos/"
elif ruta_directorio.endswith("Sistema_Prediccion_ENSO"):
    ruta_datos = ruta_directorio + "/datos/"

for _,  _, files in os.walk(ruta_datos):
    ficheiros = files

for i, file in enumerate(ficheiros):
    print(i, f"- {file}")
try:
    escolla = int(input(""))
    datos = ficheiros[escolla]
    if not datos.endswith(".csv"):
        datos = None
except ValueError:
    print("Cachis")
    

try:
    with open(f"{ruta_datos}{datos}", "r") as f:
        contido = reader(f)
        encabezado = next(contido)
        indice = {nome: i for i, nome in enumerate(encabezado)}
        print(indice)


        print("="*20, "\nEncabezado: ", f"\n{encabezado}")

        print("="*20, "\nPrimeiras liñas: ")
        cont_tmp = 0
        for fila in contido:
            if cont_tmp > 3:
                break
            print(fila)
            cont_tmp += 1

        contido_chuli = [
            [converter_valor(valor) for valor in fila]
            for fila in contido]
        print(contido_chuli)
except FileNotFoundError:
    print("Erro: ficheiro non atopado ou inválido")
from collections import Counter
from datetime import datetime, timedelta
from statistics import mean, median


def _baleiro(v):
    return not isinstance(v, float) or v != v or v in (float("inf"), float("-inf"))


def preprocesar_cli(datos: dict) -> dict | None:
    idx = datos["indice"]
    if "fecha" not in idx or "demanda_real" not in idx:
        print("[ERROR] Faltan as columnas 'fecha' ou 'demanda_real'.")
        return None
    cf, cd = idx["fecha"], idx["demanda_real"]

    filas = [list(f) for f in datos["filas"]
             if len(f) > max(cf, cd) and isinstance(f[cf], datetime)]
    sen_data = len(datos["filas"]) - len(filas)
    filas.sort(key=lambda f: f[cf])
    if len(filas) < 2 or len({f[cf] for f in filas}) != len(filas):
        print("[ERROR] Hai menos de 2 datas válidas ou datas repetidas.")
        return None

    ocos = [i for i, f in enumerate(filas) if _baleiro(f[cd])]
    deltas = [b[cf] - a[cf] for a, b in zip(filas, filas[1:])]
    paso = Counter(deltas).most_common(1)[0][0]
    saltos = sum(d > paso for d in deltas)
    print(f"\n[AVISO] Valores inexistentes en demanda_real: {len(ocos)}")
    print(f"[AVISO] Filas sen data válida (descártanse): {sen_data}")
    print(f"[AVISO] Saltos temporais maiores que {paso}: {saltos}")

    while True:
        print("1. Eliminar filas  2. Media de ventá  3. Mediana de ventá  "
              "4. Constante  0. Cancelar")
        op = input("Opción: ").strip()
        if op == "0":
            return None
        try:
            if op not in {"1", "2", "3", "4"}:
                raise ValueError("Opción non válida.")
            novas = [list(f) for f in filas]
            if op == "1":
                novas = [f for f in novas if not _baleiro(f[cd])]
            elif op == "4":
                k = float(input("Valor constante: "))
                if _baleiro(k):
                    raise ValueError("A constante debe ser finita.")
                for i in ocos:
                    novas[i][cd] = k
            else:
                n = int(input("Tamaño da ventá (filas a cada lado): "))
                if n < 1:
                    raise ValueError("A ventá debe ser positiva.")
                f_agg = mean if op == "2" else median
                for i in ocos:
                    veciños = [f[cd] for f in filas[max(0, i - n):i + n + 1]
                               if not _baleiro(f[cd])]
                    if not veciños:
                        raise ValueError(f"Ventá sen datos en {filas[i][cf]}; usa unha maior.")
                    novas[i][cd] = f_agg(veciños)
            if len(novas) < 2:
                raise ValueError("Quedan demasiado poucas filas.")
        except ValueError as e:
            print(f"[ERROR] {e}")
            continue
        if input("Aplicar os cambios? (s/n): ").strip().lower() == "s":
            print(f"[OK] Preprocesado completado ({len(novas)} filas).")
            return {**datos, "filas": novas}


def separar_cli(datos: dict) -> tuple[list, list] | None:
    """Devolve (filas_treino, filas_test) por ventás temporais."""
    cf = datos["indice"]["fecha"]
    filas = datos["filas"]
    try:
        dias_test = float(input("Días de test: "))
        texto = input("Días de treino (Enter = todo o anterior): ").strip()
        dias_train = float(texto) if texto else None
        if not dias_test > 0 or (dias_train is not None and not dias_train > 0):
            raise ValueError("Os días deben ser positivos.")
        paso = min(b[cf] - a[cf] for a, b in zip(filas, filas[1:]))
        corte = filas[-1][cf] - timedelta(days=dias_test)
        test = [f for f in filas if f[cf] > corte]
        train = [f for f in filas if f[cf] <= corte]
        if dias_train is not None:
            inicio = corte - timedelta(days=dias_train)
            if filas[0][cf] > inicio + paso:
                raise ValueError("Non hai historia suficiente para esa ventá de treino.")
            train = [f for f in train if f[cf] > inicio]
        if not train or not test:
            raise ValueError("Non hai datos suficientes para esa separación.")
    except (ValueError, OverflowError) as e:
        print(f"[ERROR] {e} Proceso cancelado.")
        return None
    print(f"[OK] Separación correcta. Treino: {len(train)} filas | Test: {len(test)} filas")
    return train, test
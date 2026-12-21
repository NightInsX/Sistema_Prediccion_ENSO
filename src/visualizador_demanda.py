from collections import defaultdict
import csv
from datetime import datetime
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates
from matplotlib.figure import Figure

from cargador_modelos import _leer_archivo_modelo
from entrada_datos import (
    converter_valor,
    leer_csv_para_modelo,
    preprocesar_datos_modelo,
)
from gestor_demanda import crear_ventana_temporal, generar_demanda_prevista
from entrenamiento import preparar_datos, entrenar_modelo, evaluar_modelo

def agregar_por_granularidad(fechas: list, valores: list[float], granularidad: str):
    """Agrupa las series temporales según la granularidad elegida para el eje X."""
    if granularidad == "Original" or not fechas or not isinstance(fechas[0], datetime):
        return fechas, valores

    grupos = defaultdict(list)
    for dt, val in zip(fechas, valores):
        if granularidad == "Por hora":
            clave = dt.replace(minute=0, second=0, microsecond=0)
        elif granularidad == "Diaria":
            clave = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        else:
            clave = dt
        grupos[clave].append(val)

    fechas_agr = sorted(grupos.keys())
    valores_agr = [sum(grupos[k]) / len(grupos[k]) for k in fechas_agr]
    return fechas_agr, valores_agr


class VisualizadorDemandaGUI:
    def __init__(
        self,
        root: tk.Tk,
        datos_iniciales: dict | None = None,
        paquete_modelo_inicial: dict | None = None,
    ):
        self.root = root
        self.root.title("CECOEL - Visualizador de Demanda Energética (ENSO)")
        self.root.geometry("1200x780")

        self.datos_demanda = None
        self.datos_csv_modelo = None
        self.ventana_temporal = None
        self.paquete_modelo = paquete_modelo_inicial
        self.demanda_prevista = None

        self._construir_interfaz()

        if datos_iniciales is not None:
            self._cargar_datos_desde_cli(datos_iniciales)

        if self.ventana_temporal is not None and self.paquete_modelo is not None:
            self._accion_predecir_y_graficar()
        elif self.datos_demanda is not None:
            self.var_estado.set(
                f"[OK] CSV '{self.datos_demanda['archivo']}' precargado "
                f"({len(self.datos_demanda['fechas'])} pasos). Paso 2: Selecciona un modelo."
            )
            self._actualizar_graficas()
        elif self.paquete_modelo is not None:
            self.var_estado.set(
                f"[OK] Modelo '{self.paquete_modelo['metodo']}' precargado. "
                "Paso 1: Carga un archivo CSV de demanda."
            )

    def _cargar_datos_desde_cli(self, datos_cli: dict) -> None:
        """Adapta el diccionario de cargar_datos_cli() al formato interno del visualizador."""
        if {"fechas", "demanda_real", "demanda_programada"}.issubset(datos_cli.keys()):
            self.datos_demanda = datos_cli
            self.ventana_temporal = crear_ventana_temporal(self.datos_demanda)
            return

        indice = datos_cli.get("indice", {})
        if not {"fecha", "demanda_real", "demanda_programada"}.issubset(indice.keys()):
            messagebox.showwarning(
                "CSV incompatible",
                "Los datos precargados no contienen 'fecha', 'demanda_real' y 'demanda_programada'.",
            )
            return

        fechas, real, prog = [], [], []
        for fila in datos_cli.get("filas", []):
            if len(fila) < 3:
                continue
            f_val = fila[indice["fecha"]]
            r_val = fila[indice["demanda_real"]]
            p_val = fila[indice["demanda_programada"]]
            if f_val is None or r_val is None or p_val is None:
                continue
            fechas.append(f_val)
            real.append(float(r_val))
            prog.append(float(p_val))

        if fechas:
            self.datos_demanda = {
                "archivo": datos_cli.get("archivo", "datos_cli.csv"),
                "fechas": fechas,
                "demanda_real": real,
                "demanda_programada": prog,
            }
            self.ventana_temporal = crear_ventana_temporal(self.datos_demanda)

    def _construir_interfaz(self):
        panel_ctrl = ttk.LabelFrame(self.root, text="Controles de Datos y Modelo", padding=10)
        panel_ctrl.pack(fill="x", padx=10, pady=6)

        ttk.Button(
            panel_ctrl,
            text="1. Cargar CSV de Demanda",
            command=self._accion_cargar_csv,
        ).grid(row=0, column=0, padx=5, pady=4)

        ttk.Button(
            panel_ctrl,
            text="2. Seleccionar Modelo (.joblib / .pkl)",
            command=self._accion_cargar_modelo,
        ).grid(row=0, column=1, padx=5, pady=4)

        ttk.Button(
            panel_ctrl,
            text="3. Generar Demanda Prevista y Graficar",
            command=self._accion_predecir_y_graficar,
        ).grid(row=0, column=2, padx=5, pady=4)

        ttk.Button(
            panel_ctrl,
            text="Entrenar nuevo modelo",
            command=self._accion_entrenar_modelo,
        ).grid(row=2, column=0, padx=5, pady=4)

        ttk.Button(
            panel_ctrl,
            text="Información del modelo",
            command=self._accion_mostrar_info_modelo,
        ).grid(row=2, column=1, padx=5, pady=4)

        ttk.Button(
            panel_ctrl,
            text="Ver evaluación gráfica",
            command=self._accion_graficar_evaluacion,
        ).grid(row=2, column=2, padx=5, pady=4)

        self.var_estado = tk.StringVar(
            value="Listo. Paso 1: Carga un archivo CSV con demanda real y programada."
        )
        lbl_estado = ttk.Label(
            panel_ctrl,
            textvariable=self.var_estado,
            foreground="#0b5394",
            font=("Segoe UI", 9, "bold"),
        )
        lbl_estado.grid(row=1, column=0, columnspan=4, sticky="w", padx=5, pady=(4, 0))

        panel_gran = ttk.LabelFrame(
            self.root, text="Configuración de Granularidad del Eje Temporal", padding=8
        )
        panel_gran.pack(fill="x", padx=10, pady=4)

        opciones = ["Original", "Por hora", "Diaria"]
        self.vars_granularidad = {}
        titulos = [
            ("real", "Gráfica 1 (Real):"),
            ("prog", "Gráfica 2 (Programada):"),
            ("prev", "Gráfica 3 (Prevista):"),
            ("comp", "Gráfica 4 (Comparativa):"),
        ]
        for idx, (clave, texto) in enumerate(titulos):
            ttk.Label(panel_gran, text=texto).grid(row=0, column=idx * 2, padx=(8, 2))
            var = tk.StringVar(value="Original")
            combo = ttk.Combobox(
                panel_gran, textvariable=var, values=opciones, state="readonly", width=10
            )
            combo.grid(row=0, column=idx * 2 + 1, padx=(0, 8))
            combo.bind("<<ComboboxSelected>>", lambda _e: self._actualizar_graficas())
            self.vars_granularidad[clave] = var

        self.figura = Figure(figsize=(11, 6), dpi=100)
        self.ejes = {
            "real": self.figura.add_subplot(2, 2, 1),
            "prog": self.figura.add_subplot(2, 2, 2),
            "prev": self.figura.add_subplot(2, 2, 3),
            "comp": self.figura.add_subplot(2, 2, 4),
        }
        self.figura.tight_layout(pad=3.0)

        self.canvas = FigureCanvasTkAgg(self.figura, master=self.root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=6)
        self._actualizar_graficas()

    def _seleccionar_columnas(self, encabezado):
        ventana = tk.Toplevel(self.root)
        ventana.title("Seleccionar columnas del modelo")
        ventana.transient(self.root)
        ventana.grab_set()

        seleccion = {}
        resultado = []

        opciones = [
            ("fecha", "Columna temporal:", "fecha"),
            ("entrada", "Variable de entrada:", "demanda_real"),
            ("salida", "Variable que se quiere predecir:", "demanda_real"),
        ]

        for fila, (clave, etiqueta, defecto) in enumerate(opciones):
            ttk.Label(
                ventana, text=etiqueta
            ).grid(row=fila, column=0, padx=10, pady=8)

            variable = tk.StringVar(
                value=defecto if defecto in encabezado else encabezado[0]
            )
            seleccion[clave] = variable

            ttk.Combobox(
                ventana,
                textvariable=variable,
                values=encabezado,
                state="readonly",
            ).grid(row=fila, column=1, padx=10, pady=8)

        def confirmar():
            fecha = seleccion["fecha"].get()
            entrada = seleccion["entrada"].get()
            salida = seleccion["salida"].get()

            if fecha in (entrada, salida):
                messagebox.showwarning(
                    "Selección incorrecta",
                    "La columna temporal debe ser distinta de las variables.",
                    parent=ventana,
                )
                return

            resultado.append({
                "fecha": fecha,
                "entrada": entrada,
                "salida": salida,
            })
            ventana.destroy()

        ttk.Button(
            ventana,
            text="Confirmar selección",
            command=confirmar,
        ).grid(row=3, column=0, columnspan=2, pady=10)

        self.root.wait_window(ventana)

        return resultado[0] if resultado else None

    def _accion_cargar_csv(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar CSV de demanda",
            initialdir="datos",
            filetypes=[("Archivos CSV", "*.csv")],
        )
        if not ruta:
            return

        try:
            datos_csv_modelo = leer_csv_para_modelo(ruta)
            with open(ruta, "r", encoding="utf-8-sig") as f:
                filas = list(csv.reader(f))

            encabezado = [c.strip() for c in filas[0]]
            indice = {nombre: i for i, nombre in enumerate(encabezado)}
            if not {"fecha", "demanda_real", "demanda_programada"}.issubset(indice.keys()):
                raise ValueError(
                    "El CSV debe tener las columnas: fecha, demanda_real, demanda_programada."
                )

            fechas, real, prog = [], [], []
            for fila in filas[1:]:
                if len(fila) < 3 or not fila[indice["fecha"]].strip() or not fila[indice["demanda_real"]].strip() or not fila[indice["demanda_programada"]].strip():
                    continue
                fechas.append(converter_valor(fila[indice["fecha"]]))
                real.append(float(fila[indice["demanda_real"]]))
                prog.append(float(fila[indice["demanda_programada"]]))
            
            self.datos_csv_modelo = datos_csv_modelo

            self.datos_demanda = {
                "archivo": os.path.basename(ruta),
                "fechas": fechas,
                "demanda_real": real,
                "demanda_programada": prog,
            }
            self.ventana_temporal = crear_ventana_temporal(self.datos_demanda)
            self.demanda_prevista = None
            self.var_estado.set(
                f"[OK] CSV '{os.path.basename(ruta)}' cargado ({len(fechas)} pasos). "
                "Paso 2: Selecciona un modelo predictivo."
            )
            self._actualizar_graficas()

        except Exception as e:
            messagebox.showerror("Error al cargar CSV", str(e))
            self.var_estado.set(f"[ERROR] No se pudo cargar el CSV: {e}")

    def _accion_graficar_evaluacion(self):
        if (
            self.paquete_modelo is None
            or not hasattr(self, "modelo_evaluado")
            or self.paquete_modelo["modelo"] is not self.modelo_evaluado
        ):
            messagebox.showwarning(
                "Falta evaluación",
                "Primero debes entrenar y evaluar un modelo.",
            )
            return

        try:
            X_test, reales = self.datos_test
            predicciones = self.modelo_evaluado.predict(X_test)
            fechas = self.datos_modelo["fechas"][-len(reales):]

            ventana = tk.Toplevel(self.root)
            ventana.title("Predicciones y observaciones de test")

            figura = Figure(figsize=(8, 5), dpi=100)
            eje = figura.add_subplot(111)

            eje.plot(
                fechas,
                predicciones,
                marker="o",
                label="Predicción",
            )
            eje.scatter(
                fechas,
                reales,
                color="orange",
                label="Observación",
                zorder=3,
            )

            eje.set_title("Evaluación sobre el conjunto de test")
            eje.set_xlabel("Fecha")
            eje.set_ylabel(self.paquete_modelo["variable"])
            eje.xaxis.set_major_formatter(
                mdates.DateFormatter("%d/%m %H:%M")
            )
            if len(fechas) == 1:
                eje.set_xticks(fechas)
                eje.set_xlim(
                    mdates.date2num(fechas[0]) - 1 / 24,
                    mdates.date2num(fechas[0]) + 1 / 24,
                )
            eje.legend()
            eje.grid(True, alpha=0.3)
            figura.autofmt_xdate()
            figura.tight_layout()

            canvas = FigureCanvasTkAgg(figura, master=ventana)
            canvas.get_tk_widget().pack(fill="both", expand=True)
            canvas.draw()
            ventana.canvas = canvas

        except Exception as error:
            messagebox.showerror("Error al representar el test", str(error))    

    def _accion_mostrar_info_modelo(self):
        if self.paquete_modelo is None:
            messagebox.showwarning(
                "Falta modelo",
                "Primero debes entrenar o cargar un modelo.",
            )
            return

        paquete = self.paquete_modelo
        lineas = [
            "DESCRIPCIÓN DEL MODELO",
            f"Variable: {paquete['variable']}",
            f"Paso temporal: {paquete['paso_temporal']}",
            f"Método: {paquete['metodo']}",
            "",
            "HIPERPARÁMETROS",
        ]

        for nombre, valor in paquete["hiperparametros"].items():
            lineas.append(f"{nombre}: {valor}")

        lineas.extend(["", "MÉTRICAS DEL MODELO"])

        if paquete["metricas"]:
            for nombre, valor in paquete["metricas"].items():
                unidad = "%" if nombre == "MAPE" else "MW"
                lineas.append(f"{nombre}: {valor:.2f} {unidad}")
        else:
            lineas.append("Sin métricas registradas.")

        ventana = tk.Toplevel(self.root)
        ventana.title("Información del modelo")
        ventana.geometry("600x500")

        marco = ttk.Frame(ventana, padding=10)
        marco.pack(fill="both", expand=True)

        texto = tk.Text(marco, wrap="word")
        barra = ttk.Scrollbar(marco, command=texto.yview)
        texto.configure(yscrollcommand=barra.set)

        barra.pack(side="right", fill="y")
        texto.pack(side="left", fill="both", expand=True)

        texto.insert("1.0", "\n".join(lineas))
        texto.configure(state="disabled")


    def _accion_entrenar_modelo(self):
        if self.datos_demanda is None:
            messagebox.showwarning(
                "Faltan datos",
                "Primero debes cargar un CSV de demanda.",
            )
            return

        try:
            datos_csv = self.datos_csv_modelo

            if datos_csv is None:
                datos_csv = {
                    "encabezado": [
                        "fecha", "demanda_real", "demanda_programada"
                    ],
                    "indice": {
                        "fecha": 0,
                        "demanda_real": 1,
                        "demanda_programada": 2,
                    },
                    "filas": list(zip(
                        self.datos_demanda["fechas"],
                        self.datos_demanda["demanda_real"],
                        self.datos_demanda["demanda_programada"],
                    )),
                }

            columnas = self._seleccionar_columnas(
                datos_csv["encabezado"]
            )
            if columnas is None:
                return

            datos_limpios = preprocesar_datos_modelo(
                datos_csv, columnas
            )

            X_train, X_test, y_train, y_test = preparar_datos(
                datos_limpios["entrada"],
                serie_salida=datos_limpios["salida"],
            )

            modelo = entrenar_modelo(X_train, y_train)
            metricas = evaluar_modelo(modelo, X_test, y_test)

            self.paquete_modelo = {
                "modelo": modelo,
                "paso_temporal": str(
                    datos_limpios["fechas"][1]
                    - datos_limpios["fechas"][0]
                ),
                "variable": columnas["salida"],
                "columna_entrada": columnas["entrada"],
                "columna_fecha": columnas["fecha"],
                "metodo": type(modelo).__name__,
                "hiperparametros": modelo.get_params(),
                "metricas": metricas,
            }

            self.datos_test = (X_test, y_test)
            self.modelo_evaluado = modelo
            self.datos_modelo = datos_limpios
            self.demanda_prevista = None
            self._actualizar_graficas()

            self.var_estado.set("[OK] Modelo entrenado correctamente.")
            messagebox.showinfo(
                "Entrenamiento y evaluación completados",
                f"Modelo entrenado con {len(X_train)} muestras.\n"
                f"Evaluado con {len(X_test)} muestras de test.\n\n"
                f"MAE: {metricas['MAE']:.2f} MW\n"
                f"RMSE: {metricas['RMSE']:.2f} MW",
            )

        except Exception as error:
            self.var_estado.set("[ERROR] No se pudo entrenar el modelo.")
            messagebox.showerror("Error de entrenamiento", str(error))   

    def _accion_cargar_modelo(self):
        ruta = filedialog.askopenfilename(
            title="Seleccionar modelo predictivo",
            initialdir="tests",
            filetypes=[("Modelos", "*.joblib *.pkl")],
        )
        if not ruta:
            return

        try:
            self.paquete_modelo = _leer_archivo_modelo(ruta)
            self.var_estado.set(
                f"[OK] Modelo '{self.paquete_modelo['metodo']}' cargado. "
                "Paso 3: Pulsa 'Generar Demanda Prevista y Graficar'."
            )
        except Exception as e:
            messagebox.showerror("Error al cargar modelo", str(e))
            self.var_estado.set(f"[ERROR] Modelo inválido: {e}")

    def _accion_predecir_y_graficar(self):
        if self.ventana_temporal is None:
            messagebox.showwarning("Faltan datos", "Primero debes cargar un archivo CSV de demanda.")
            return
        if self.paquete_modelo is None:
            messagebox.showwarning("Falta modelo", "Primero debes seleccionar un modelo predictivo.")
            return

        res = generar_demanda_prevista(self.ventana_temporal, self.paquete_modelo)
        if res is not None:
            self.demanda_prevista = res["demanda_prevista"]
            self.var_estado.set(
                f"[OK] Curva prevista generada con {res['modelo']} para {len(self.demanda_prevista)} pasos."
            )
            self._actualizar_graficas()

    def _formatear_eje(self, ax, fechas, titulo):
        ax.set_title(titulo, fontsize=10, fontweight="bold")
        ax.set_ylabel("Demanda (MW)", fontsize=8)
        ax.grid(True, linestyle="--", alpha=0.5)
        if fechas and isinstance(fechas[0], datetime):
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m %H:%M"))
            ax.tick_params(axis="x", rotation=20, labelsize=8)

    def _actualizar_graficas(self):
        for ax in self.ejes.values():
            ax.clear()

        if self.datos_demanda is None:
            titulos_vacios = {
                "real": "1. Demanda Real Instantánea (Sin datos)",
                "prog": "2. Demanda Programada (Sin datos)",
                "prev": "3. Demanda Prevista (Sin datos)",
                "comp": "4. Comparativa Superpuesta (Sin datos)",
            }
            for k, ax in self.ejes.items():
                ax.set_title(titulos_vacios[k], fontsize=10)
                ax.grid(True, alpha=0.3)
            self.canvas.draw()
            return

        fechas = self.datos_demanda["fechas"]
        real = self.datos_demanda["demanda_real"]
        prog = self.datos_demanda["demanda_programada"]

        f1, y1 = agregar_por_granularidad(fechas, real, self.vars_granularidad["real"].get())
        self.ejes["real"].plot(f1, y1, color="#1f77b4", marker="o", markersize=3, label="Real")
        self._formatear_eje(self.ejes["real"], f1, "1. Demanda Real Instantánea")

        f2, y2 = agregar_por_granularidad(fechas, prog, self.vars_granularidad["prog"].get())
        self.ejes["prog"].plot(f2, y2, color="#2ca02c", marker="s", markersize=3, label="Programada")
        self._formatear_eje(self.ejes["prog"], f2, "2. Demanda Programada")

        if self.demanda_prevista is not None:
            f3, y3 = agregar_por_granularidad(
                fechas, self.demanda_prevista, self.vars_granularidad["prev"].get()
            )
            self.ejes["prev"].plot(f3, y3, color="#d62728", marker="^", markersize=3, label="Prevista")
            self._formatear_eje(self.ejes["prev"], f3, "3. Demanda Prevista")
        else:
            self.ejes["prev"].set_title("3. Demanda Prevista (Pendiente de generar)", fontsize=10)
            self.ejes["prev"].grid(True, alpha=0.3)

        gran_comp = self.vars_granularidad["comp"].get()
        fc1, yc1 = agregar_por_granularidad(fechas, real, gran_comp)
        fc2, yc2 = agregar_por_granularidad(fechas, prog, gran_comp)
        self.ejes["comp"].plot(fc1, yc1, color="#1f77b4", label="Real")
        self.ejes["comp"].plot(fc2, yc2, color="#2ca02c", linestyle="--", label="Programada")
        if self.demanda_prevista is not None:
            fc3, yc3 = agregar_por_granularidad(fechas, self.demanda_prevista, gran_comp)
            self.ejes["comp"].plot(fc3, yc3, color="#d62728", linestyle="-.", label="Prevista")
        self._formatear_eje(self.ejes["comp"], fc1, "4. Comparativa Superpuesta")
        self.ejes["comp"].legend(fontsize=8)

        self.figura.tight_layout(pad=2.5)
        self.canvas.draw()


def lanzar_visualizador(
    datos_iniciales: dict | None = None,
    paquete_modelo_inicial: dict | None = None,
) -> None:
    root = tk.Tk()
    VisualizadorDemandaGUI(
        root,
        datos_iniciales=datos_iniciales,
        paquete_modelo_inicial=paquete_modelo_inicial,
    )
    root.mainloop()


if __name__ == "__main__":
    lanzar_visualizador()

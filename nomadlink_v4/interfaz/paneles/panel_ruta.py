# ============================================================
# PANEL DE RUTA — Muestra los pasos del viaje calculado
# ============================================================
# Este panel vive en la pestaña "Mi Ruta".
# Recibe la ruta enriquecida del CalculadorRutas y la dibuja
# como una lista de tarjetas, una por cada país visitado.
#
# Cada tarjeta muestra:
#   - País destino con bandera y color
#   - Anfitrión (si tiene)
#   - Qué da el viajero / qué recibe
#   - Dificultad del tramo
#   - Algoritmo que calculó esta ruta
# ============================================================

import tkinter as tk
from tkinter import ttk

C = {
    "bg":     "#0a0f1e",
    "card":   "#141d30",
    "bg3":    "#1a2438",
    "border": "#1e2d47",
    "accent": "#f97316",
    "green":  "#22d3a5",
    "red":    "#f43f5e",
    "yellow": "#fbbf24",
    "teal":   "#06b6d4",
    "muted":  "#4b6484",
    "text":   "#cbd5e1",
    "white":  "#f8fafc",
}


class PanelRuta(tk.Frame):
    """
    Frame que muestra la ruta calculada como tarjetas de pasos.
    Se instancia en la ventana principal y se actualiza con set_ruta().
    """

    def __init__(self, frame_padre, **kwargs):
        super().__init__(frame_padre, bg=C["bg"], **kwargs)
        self._construir_ui()

    def _construir_ui(self):
        # Encabezado
        hdr = tk.Frame(self, bg=C["bg"])
        hdr.pack(fill=tk.X, pady=(0, 10))

        tk.Label(hdr, text="🚀  MI RUTA ÓPTIMA",
                 font=("Courier New", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(side=tk.LEFT)

        # Barra de resumen (origen → ... → destino)
        self.frame_resumen = tk.Frame(
            self, bg=C["card"],
            highlightbackground=C["border"], highlightthickness=1
        )
        self.frame_resumen.pack(fill=tk.X, pady=(0, 10), ipady=6, ipadx=10)

        # Área de pasos con scroll
        contenedor_scroll = tk.Frame(self, bg=C["bg"])
        contenedor_scroll.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(contenedor_scroll, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas_scroll = tk.Canvas(
            contenedor_scroll, bg=C["bg"],
            highlightthickness=0, yscrollcommand=scrollbar.set
        )
        self.canvas_scroll.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.canvas_scroll.yview)

        self.frame_pasos = tk.Frame(self.canvas_scroll, bg=C["bg"])
        self.canvas_scroll.create_window((0, 0), window=self.frame_pasos, anchor="nw")
        self.frame_pasos.bind(
            "<Configure>",
            lambda e: self.canvas_scroll.configure(
                scrollregion=self.canvas_scroll.bbox("all")
            )
        )

    # ── Actualizar el panel con una nueva ruta ─────────────────
    def set_ruta(self, pasos_enriquecidos, algoritmo_usado="Dijkstra"):
        """
        pasos_enriquecidos: lista de dicts del CalculadorRutas._enriquecer_ruta()
        algoritmo_usado:    string para mostrar qué algoritmo se usó
        """
        # Limpiar contenido anterior
        for w in self.frame_resumen.winfo_children():
            w.destroy()
        for w in self.frame_pasos.winfo_children():
            w.destroy()

        if not pasos_enriquecidos:
            tk.Label(self.frame_pasos, text="Sin ruta calculada.",
                     font=("Courier New", 10), fg=C["muted"], bg=C["bg"]).pack(pady=20)
            return

        # Barra de resumen
        resumen = tk.Frame(self.frame_resumen, bg=C["card"])
        resumen.pack(padx=8, pady=4)

        nodo_inicio = pasos_enriquecidos[0]["nodo_desde"]
        tk.Label(resumen,
                 text=f"{nodo_inicio.bandera} {nodo_inicio.nombre}",
                 font=("Courier New", 9, "bold"),
                 fg=C["teal"], bg=C["card"]).pack(side=tk.LEFT)

        for paso in pasos_enriquecidos:
            tk.Label(resumen, text="  →  ",
                     font=("Courier New", 9), fg=C["accent"], bg=C["card"]).pack(side=tk.LEFT)
            nodo = paso["nodo_hasta"]
            tk.Label(resumen,
                     text=f"{nodo.bandera} {nodo.nombre}",
                     font=("Courier New", 9, "bold"),
                     fg=nodo.color, bg=C["card"]).pack(side=tk.LEFT)

        # Badge del algoritmo
        tk.Label(resumen,
                 text=f"  [{algoritmo_usado}]",
                 font=("Courier New", 8),
                 fg=C["yellow"], bg=C["card"]).pack(side=tk.LEFT)

        # Tarjetas de cada paso
        tk.Label(self.frame_pasos,
                 text="Detalles de cada intercambio:",
                 font=("Courier New", 9, "bold"),
                 fg=C["muted"], bg=C["bg"]).pack(anchor=tk.W, pady=(4, 8))

        for i, paso in enumerate(pasos_enriquecidos):
            self._tarjeta_paso(i + 1, paso)

    def _tarjeta_paso(self, numero, paso):
        nodo_desde  = paso["nodo_desde"]
        nodo_hasta  = paso["nodo_hasta"]
        conexion    = paso["conexion"]
        anfitrion   = paso["anfitrion"]
        intercambio = paso["intercambio"]

        tarjeta = tk.Frame(
            self.frame_pasos, bg=C["card"],
            highlightbackground=nodo_hasta.color, highlightthickness=1
        )
        tarjeta.pack(fill=tk.X, pady=(0, 10))

        # Barra lateral de color del país
        tk.Frame(tarjeta, bg=nodo_hasta.color, width=4).pack(side=tk.LEFT, fill=tk.Y)

        contenido = tk.Frame(tarjeta, bg=C["card"])
        contenido.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Encabezado del paso
        fila_enc = tk.Frame(contenido, bg=C["card"])
        fila_enc.pack(fill=tk.X, pady=(0, 6))

        tk.Label(fila_enc,
                 text=f"Paso {numero}  ·  {nodo_desde.bandera} {nodo_desde.nombre}  →  {nodo_hasta.bandera} {nodo_hasta.nombre}",
                 font=("Courier New", 10, "bold"),
                 fg=nodo_hasta.color, bg=C["card"]).pack(side=tk.LEFT)

        if conexion:
            DIFS = {1: ("Fácil", C["green"]), 2: ("Intermedio", C["yellow"]), 3: ("Difícil", C["red"])}
            texto_dif, col_dif = DIFS.get(conexion.dificultad, ("?", C["muted"]))
            tk.Label(fila_enc, text=f"  {texto_dif}  ",
                     font=("Courier New", 8, "bold"),
                     fg=C["bg"], bg=col_dif).pack(side=tk.RIGHT)

        # Costo del tramo
        if conexion and conexion.costo_usd > 0:
            tk.Label(contenido,
                     text=f"💸 Costo estimado: ${conexion.costo_usd} USD",
                     font=("Courier New", 8),
                     fg=C["yellow"], bg=C["card"]).pack(anchor=tk.W, pady=(0, 4))

        # Anfitrión
        if anfitrion:
            fila_anf = tk.Frame(contenido, bg=C["bg3"])
            fila_anf.pack(fill=tk.X, pady=(0, 6), ipady=4, ipadx=8)
            tk.Label(fila_anf,
                     text=f"{anfitrion.avatar}  {anfitrion.nombre}",
                     font=("Courier New", 10, "bold"),
                     fg=anfitrion.color, bg=C["bg3"]).pack(side=tk.LEFT)
            tk.Label(fila_anf,
                     text=f"   ★ {anfitrion.reputacion}",
                     font=("Courier New", 9),
                     fg=C["yellow"], bg=C["bg3"]).pack(side=tk.LEFT)
            tk.Label(fila_anf,
                     text=f"   Trust: {anfitrion.trust_points}",
                     font=("Courier New", 9),
                     fg=C["muted"], bg=C["bg3"]).pack(side=tk.LEFT)

        # Intercambio (da / recibe)
        if intercambio:
            marco_int = tk.Frame(contenido, bg=C["bg3"],
                                 highlightbackground=C["border"], highlightthickness=1)
            marco_int.pack(fill=tk.X, pady=(0, 4))
            tk.Label(marco_int, text="  🔄  Intercambio",
                     font=("Courier New", 9, "bold"),
                     fg=C["accent"], bg=C["bg3"], pady=4).pack(anchor=tk.W)

            cols = tk.Frame(marco_int, bg=C["bg3"])
            cols.pack(fill=tk.X, padx=10, pady=(0, 8))

            col_da = tk.Frame(cols, bg=C["bg3"])
            col_da.pack(side=tk.LEFT, padx=(0, 24))
            tk.Label(col_da, text="Tú das:",
                     font=("Courier New", 8), fg=C["muted"], bg=C["bg3"]).pack(anchor=tk.W)
            for item in intercambio.viajero_da:
                tk.Label(col_da, text=f"  ▸ {item}",
                         font=("Courier New", 9), fg=C["green"], bg=C["bg3"]).pack(anchor=tk.W)

            col_rec = tk.Frame(cols, bg=C["bg3"])
            col_rec.pack(side=tk.LEFT)
            tk.Label(col_rec, text="Recibes:",
                     font=("Courier New", 8), fg=C["muted"], bg=C["bg3"]).pack(anchor=tk.W)
            for item in intercambio.viajero_recibe:
                tk.Label(col_rec, text=f"  ▸ {item}",
                         font=("Courier New", 9), fg=C["teal"], bg=C["bg3"]).pack(anchor=tk.W)

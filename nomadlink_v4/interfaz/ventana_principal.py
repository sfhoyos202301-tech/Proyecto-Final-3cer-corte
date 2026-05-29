# ============================================================
# VENTANA PRINCIPAL — Orquesta todos los módulos
# ============================================================
# Este es el archivo de la interfaz gráfica principal.
# Su única responsabilidad es:
#   1. Crear la ventana de tkinter
#   2. Cargar los datos (grafo, viajeros, etc.)
#   3. Construir los widgets (barra, pestañas, mapa, paneles)
#   4. Conectar los eventos del usuario con los algoritmos
#
# NO contiene lógica de grafos ni de algoritmos.
# Solo conecta la UI con los módulos de lógica.
#
# Arquitectura de módulos:
#   datos/cargador.py         → crea el grafo, personas e intercambios
#   algoritmos/calculador_rutas.py → calcula rutas con Dijkstra/BFS/DFS/Floyd-Warshall
#   interfaz/mapa/canvas_mapa.py   → dibuja el grafo en el canvas
#   interfaz/paneles/panel_ruta.py → muestra los pasos del viaje
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import sys, os

# Asegurar que Python encuentre los módulos del proyecto
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _BASE not in sys.path:
    sys.path.insert(0, _BASE)

from datos.cargador                   import construir_todo
from algoritmos.calculador_rutas      import CalculadorRutas
from intercambio.motor_matching       import ordenar_anfitriones_por_compatibilidad
from interfaz.mapa.canvas_mapa        import CanvasMapa
from interfaz.paneles.panel_ruta      import PanelRuta

# ── Paleta de colores global ──────────────────────────────────
C = {
    "bg":     "#0a0f1e",
    "bg2":    "#111827",
    "bg3":    "#1a2438",
    "card":   "#141d30",
    "border": "#1e2d47",
    "accent": "#f97316",
    "accent2":"#c2410c",
    "green":  "#22d3a5",
    "red":    "#f43f5e",
    "yellow": "#fbbf24",
    "purple": "#a78bfa",
    "teal":   "#06b6d4",
    "muted":  "#4b6484",
    "text":   "#cbd5e1",
    "white":  "#f8fafc",
}


class VentanaPrincipal:
    """
    Clase principal de la aplicación.
    Crea y gestiona toda la interfaz gráfica.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("NomadLink — Intercambio Colaborativo")
        self.root.geometry("1150x880")
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)

        # ── Cargar todos los datos del sistema ─────────────────
        # construir_todo() devuelve el grafo (estructura matemática),
        # los viajeros, los anfitriones y los intercambios posibles
        self.grafo, self.viajeros, self.anfitriones, self.intercambios = construir_todo()

        # ── El viajero activo (el usuario de la app) ───────────
        self.viajero_activo = self.viajeros["david"]

        # ── Calculador de rutas (usa el grafo y los algoritmos) ─
        self.calculador = CalculadorRutas(self.grafo, self.anfitriones, self.intercambios)

        # ── Variables de estado de la UI ───────────────────────
        self.nodo_inicio    = tk.StringVar(value="inicio")
        self.nodo_destino   = tk.StringVar(value="usa")
        self.tipo_ruta      = tk.StringVar(value="accesible")
        self.ruta_actual    = []     # lista de nodo_ids de la ruta calculada
        self.historial      = []     # rutas calculadas anteriores

        self._aplicar_estilos()
        self._construir_interfaz()

    # ── Estilos globales de ttk ───────────────────────────────
    def _aplicar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=C["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=C["bg2"], foreground=C["muted"],
                        font=("Courier New", 10, "bold"), padding=(16, 8), borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", C["bg3"])],
                  foreground=[("selected", C["accent"])])
        style.configure("TCombobox",
                        fieldbackground=C["bg2"], background=C["bg2"],
                        foreground=C["text"], bordercolor=C["border"],
                        arrowcolor=C["accent"], font=("Courier New", 10))
        style.map("TCombobox", fieldbackground=[("readonly", C["bg2"])],
                  foreground=[("readonly", C["text"])])
        style.configure("Vertical.TScrollbar",
                        background=C["bg2"], troughcolor=C["bg"],
                        bordercolor=C["bg"], arrowcolor=C["muted"])

    # ════════════════════════════════════════════════════════════
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ════════════════════════════════════════════════════════════
    def _construir_interfaz(self):
        marco = tk.Frame(self.root, bg=C["bg"], padx=14, pady=12)
        marco.pack(fill=tk.BOTH, expand=True)

        self._construir_encabezado(marco)
        self._construir_barra_ruta(marco)
        self._construir_pestanas(marco)

    # ── Encabezado ────────────────────────────────────────────
    def _construir_encabezado(self, padre):
        enc = tk.Frame(padre, bg=C["bg"])
        enc.pack(fill=tk.X, pady=(0, 12))

        tk.Frame(enc, bg=C["accent"], width=4, height=36).pack(side=tk.LEFT, padx=(0, 10))
        tk.Label(enc, text="NOMADLINK",
                 font=("Courier New", 22, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(side=tk.LEFT)
        tk.Label(enc, text="  /  PLATAFORMA DE INTERCAMBIO COLABORATIVO",
                 font=("Courier New", 9), fg=C["muted"], bg=C["bg"]).pack(side=tk.LEFT, pady=(6, 0))

        # Estado del viajero activo (derecha)
        estado = tk.Frame(enc, bg=C["card"],
                          highlightbackground=C["border"], highlightthickness=1)
        estado.pack(side=tk.RIGHT, ipadx=10, ipady=4)
        tk.Label(estado, text="●", font=("Courier New", 9),
                 fg=C["green"], bg=C["card"]).pack(side=tk.LEFT, padx=(8, 4))
        tk.Label(estado,
                 text=f"{self.viajero_activo.avatar}  {self.viajero_activo.nombre}",
                 font=("Courier New", 10, "bold"),
                 fg=C["text"], bg=C["card"]).pack(side=tk.LEFT)
        tk.Label(estado,
                 text=f"  ★ {self.viajero_activo.reputacion}",
                 font=("Courier New", 9), fg=C["yellow"], bg=C["card"]).pack(side=tk.LEFT, padx=(0, 8))

        tk.Frame(padre, bg=C["border"], height=1).pack(fill=tk.X, pady=(0, 12))

    # ── Barra de selección de ruta ────────────────────────────
    def _construir_barra_ruta(self, padre):
        barra = tk.Frame(padre, bg=C["card"],
                         highlightbackground=C["border"], highlightthickness=1)
        barra.pack(fill=tk.X, pady=(0, 14))

        fila = tk.Frame(barra, bg=C["card"])
        fila.pack(padx=16, pady=10)

        tk.Label(fila, text="📍 RUTA", font=("Courier New", 9, "bold"),
                 fg=C["muted"], bg=C["card"]).pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(fila, text="Desde:", font=("Courier New", 10),
                 fg=C["text"], bg=C["card"]).pack(side=tk.LEFT)
        self.combo_inicio = ttk.Combobox(
            fila, textvariable=self.nodo_inicio,
            values=list(self.grafo.nodos.keys()),
            font=("Courier New", 10), state="readonly", width=16
        )
        self.combo_inicio.pack(side=tk.LEFT, padx=(6, 8))

        tk.Label(fila, text="→", font=("Courier New", 14),
                 fg=C["accent"], bg=C["card"]).pack(side=tk.LEFT, padx=4)

        tk.Label(fila, text="Hasta:", font=("Courier New", 10),
                 fg=C["text"], bg=C["card"]).pack(side=tk.LEFT, padx=(8, 0))
        self.combo_destino = ttk.Combobox(
            fila, textvariable=self.nodo_destino,
            values=list(self.grafo.nodos.keys()),
            font=("Courier New", 10), state="readonly", width=16
        )
        self.combo_destino.pack(side=tk.LEFT, padx=(6, 16))
        self.combo_destino.bind("<<ComboboxSelected>>", self._verificar_visa)

        self._label_visa = tk.Label(fila, text="⚠️  REQUIERE VISA",
                                     font=("Courier New", 9, "bold"),
                                     fg=C["red"], bg=C["card"])

        # Selector de tipo de ruta
        tk.Label(fila, text="Tipo:", font=("Courier New", 9, "bold"),
                 fg=C["muted"], bg=C["card"]).pack(side=tk.LEFT, padx=(4, 2))
        marco_rb = tk.Frame(fila, bg=C["card"],
                            highlightbackground=C["border"], highlightthickness=1)
        marco_rb.pack(side=tk.LEFT, padx=(0, 12))

        tk.Radiobutton(marco_rb, text="✅ Más accesible",
                       variable=self.tipo_ruta, value="accesible",
                       font=("Courier New", 9, "bold"), fg=C["green"], bg=C["card"],
                       selectcolor=C["bg3"], activebackground=C["card"],
                       activeforeground=C["green"], relief=tk.FLAT, cursor="hand2"
                       ).pack(side=tk.LEFT, padx=(6, 2), pady=4)

        tk.Radiobutton(marco_rb, text="💸 Más barata",
                       variable=self.tipo_ruta, value="barata",
                       font=("Courier New", 9, "bold"), fg=C["yellow"], bg=C["card"],
                       selectcolor=C["bg3"], activebackground=C["card"],
                       activeforeground=C["yellow"], relief=tk.FLAT, cursor="hand2"
                       ).pack(side=tk.LEFT, padx=(2, 6), pady=4)

        tk.Button(fila, text="▶  CALCULAR RUTA",
                  command=self.calcular_ruta,
                  font=("Courier New", 10, "bold"),
                  fg=C["bg"], bg=C["accent"],
                  activebackground=C["accent2"], activeforeground=C["white"],
                  relief=tk.FLAT, bd=0, padx=16, pady=6, cursor="hand2"
                  ).pack(side=tk.LEFT)

        tk.Button(fila, text="▶▶  ANIMAR",
                  command=self.animar_ruta,
                  font=("Courier New", 10, "bold"),
                  fg=C["bg"], bg=C["teal"],
                  activebackground="#0891b2", activeforeground=C["white"],
                  relief=tk.FLAT, bd=0, padx=12, pady=6, cursor="hand2"
                  ).pack(side=tk.LEFT, padx=(6, 0))

    # ── Pestañas ──────────────────────────────────────────────
    def _construir_pestanas(self, padre):
        self.notebook = ttk.Notebook(padre)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Crear los frames de cada pestaña
        self.tab_mapa      = tk.Frame(self.notebook, bg=C["bg"])
        self.tab_ruta      = tk.Frame(self.notebook, bg=C["bg"])
        self.tab_perfil    = tk.Frame(self.notebook, bg=C["bg"])
        self.tab_matching  = tk.Frame(self.notebook, bg=C["bg"])
        self.tab_algoritmos= tk.Frame(self.notebook, bg=C["bg"])
        self.tab_historial = tk.Frame(self.notebook, bg=C["bg"])

        self.notebook.add(self.tab_mapa,       text="🗺️  Mapa del Grafo")
        self.notebook.add(self.tab_ruta,       text="🚀  Mi Ruta")
        self.notebook.add(self.tab_perfil,     text="👤  Perfil")
        self.notebook.add(self.tab_matching,   text="🎯  Matching")
        self.notebook.add(self.tab_algoritmos, text="🧠  Algoritmos")
        self.notebook.add(self.tab_historial,  text="📚  Historial")

        self._init_tab_mapa()
        self._init_tab_ruta()
        self._init_tab_perfil()
        self._init_tab_matching()
        self._init_tab_algoritmos()
        self._init_tab_historial()

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: MAPA DEL GRAFO
    # ════════════════════════════════════════════════════════════
    def _init_tab_mapa(self):
        enc = tk.Frame(self.tab_mapa, bg=C["bg"])
        enc.pack(fill=tk.X, padx=16, pady=(14, 6))
        tk.Label(enc, text="▸ GRAFO DE RUTAS — MAPA INTERACTIVO",
                 font=("Courier New", 10, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(side=tk.LEFT)
        tk.Label(enc, text="  (Clic en un nodo para ver detalles)",
                 font=("Courier New", 9), fg=C["muted"], bg=C["bg"]).pack(side=tk.LEFT, pady=(2, 0))

        # Marco del canvas
        marco_canvas = tk.Frame(self.tab_mapa, bg=C["card"],
                                highlightbackground=C["border"], highlightthickness=1)
        marco_canvas.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 10))

        # El CanvasMapa dibuja el grafo aquí
        # Cuando el usuario hace clic en un nodo, llama a self._al_hacer_clic_nodo
        self.canvas_mapa = CanvasMapa(
            marco_canvas,
            grafo=self.grafo,
            al_hacer_clic_nodo=self._al_hacer_clic_nodo
        )

        # Panel de detalle del nodo seleccionado (debajo del mapa)
        self.frame_detalle_nodo = tk.Frame(self.tab_mapa, bg=C["bg"])
        self.frame_detalle_nodo.pack(fill=tk.X, padx=16, pady=(0, 6))

    def _al_hacer_clic_nodo(self, nodo):
        """Se ejecuta cuando el usuario hace clic en un país del mapa."""
        for w in self.frame_detalle_nodo.winfo_children():
            w.destroy()

        card = tk.Frame(self.frame_detalle_nodo, bg=C["card"],
                        highlightbackground=nodo.color, highlightthickness=1)
        card.pack(fill=tk.X, ipady=8, ipadx=10)

        tk.Label(card, text=f"{nodo.bandera}  {nodo.nombre}",
                 font=("Courier New", 11, "bold"),
                 fg=nodo.color, bg=C["card"]).pack(side=tk.LEFT, padx=(8, 16))

        visa = "⚠️ Requiere VISA" if nodo.requiere_visa else "✓ Sin visa"
        col_visa = C["red"] if nodo.requiere_visa else C["green"]
        tk.Label(card, text=visa, font=("Courier New", 9, "bold"),
                 fg=col_visa, bg=C["card"]).pack(side=tk.LEFT, padx=(0, 16))

        anfitrion = self.anfitriones.get(nodo.anfitrion)
        if anfitrion:
            tk.Label(card,
                     text=f"{anfitrion.avatar} {anfitrion.nombre}  ★{anfitrion.reputacion}  |  Ofrece: {', '.join(anfitrion.ofrece)}",
                     font=("Courier New", 9), fg=C["text"], bg=C["card"]).pack(side=tk.LEFT)

        # Mostrar distancia mínima Floyd-Warshall desde inicio
        dist = self.calculador.distancia_minima("inicio", nodo.nodo_id)
        dist_txt = f"∞" if dist == float("inf") else str(dist)
        tk.Label(card, text=f"  Dificultad mín. desde inicio: {dist_txt}",
                 font=("Courier New", 8), fg=C["yellow"], bg=C["card"]).pack(side=tk.RIGHT, padx=8)

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: MI RUTA
    # ════════════════════════════════════════════════════════════
    def _init_tab_ruta(self):
        self.panel_ruta = PanelRuta(self.tab_ruta)
        self.panel_ruta.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: PERFIL
    # ════════════════════════════════════════════════════════════
    def _init_tab_perfil(self):
        v = self.viajero_activo
        cont = tk.Frame(self.tab_perfil, bg=C["bg"])
        cont.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        tk.Label(cont, text="👤  MI PERFIL",
                 font=("Courier New", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 14))

        cols = tk.Frame(cont, bg=C["bg"])
        cols.pack(fill=tk.BOTH, expand=True)

        # Columna izquierda: avatar y stats
        izq = tk.Frame(cols, bg=C["card"],
                       highlightbackground=C["border"], highlightthickness=1, width=230)
        izq.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14), ipadx=16, ipady=16)
        izq.pack_propagate(False)

        tk.Label(izq, text=v.avatar, font=("Arial", 42), bg=C["card"]).pack(pady=(20, 4))
        tk.Label(izq, text=v.nombre, font=("Courier New", 13, "bold"),
                 fg=C["accent"], bg=C["card"]).pack()
        tk.Label(izq, text=f"🇨🇴  {v.pais_actual.upper()}",
                 font=("Courier New", 9), fg=C["muted"], bg=C["card"]).pack(pady=(2, 0))
        tk.Frame(izq, bg=C["border"], height=1).pack(fill=tk.X, padx=16, pady=14)

        fila_stats = tk.Frame(izq, bg=C["card"])
        fila_stats.pack()
        for val, lbl in [(str(v.trust_points), "Trust"), (str(v.reputacion), "Rating")]:
            blk = tk.Frame(fila_stats, bg=C["card"])
            blk.pack(side=tk.LEFT, padx=14)
            tk.Label(blk, text=val, font=("Courier New", 16, "bold"),
                     fg=C["accent"], bg=C["card"]).pack()
            tk.Label(blk, text=lbl, font=("Courier New", 8),
                     fg=C["muted"], bg=C["card"]).pack()

        # Columna derecha: habilidades, ofrece, necesita
        der = tk.Frame(cols, bg=C["bg"])
        der.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        for titulo, items, color in [
            ("◈  MIS HABILIDADES", v.habilidades, C["accent"]),
            ("✦  OFREZCO",         v.ofrece,      C["green"]),
            ("◇  NECESITO",        v.necesita,     C["red"]),
        ]:
            cont_lista = tk.Frame(der, bg=C["card"],
                                  highlightbackground=C["border"], highlightthickness=1)
            cont_lista.pack(fill=tk.X, pady=(0, 10))
            tk.Label(tk.Frame(cont_lista, bg=C["bg3"]).pack(fill=tk.X) or cont_lista,
                     text=titulo, font=("Courier New", 9, "bold"),
                     fg=color, bg=C["bg3"], padx=10, pady=6).pack(anchor=tk.W)
            lb = tk.Listbox(cont_lista, font=("Courier New", 10),
                            bg=C["bg3"], fg=C["text"],
                            bd=0, highlightthickness=0, height=3, activestyle="none")
            for item in items:
                lb.insert(tk.END, f"  {item}")
            lb.pack(fill=tk.X)

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: MATCHING
    # ════════════════════════════════════════════════════════════
    def _init_tab_matching(self):
        cont = tk.Frame(self.tab_matching, bg=C["bg"])
        cont.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        tk.Label(cont, text="🎯  MATCHING DE ANFITRIONES",
                 font=("Courier New", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 4))
        tk.Label(cont,
                 text="Anfitriones ordenados por compatibilidad con tus habilidades (algoritmo heapq)",
                 font=("Courier New", 8), fg=C["muted"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 14))

        # Calcular matches usando el motor de matching con heapq
        matches = ordenar_anfitriones_por_compatibilidad(
            self.viajero_activo, list(self.anfitriones.values())
        )

        for anfitrion, puntuacion in matches:
            card = tk.Frame(cont, bg=C["card"],
                            highlightbackground=anfitrion.color, highlightthickness=1)
            card.pack(fill=tk.X, pady=(0, 8))
            tk.Frame(card, bg=anfitrion.color, width=4).pack(side=tk.LEFT, fill=tk.Y)
            info = tk.Frame(card, bg=C["card"])
            info.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=12, pady=8)

            fila_top = tk.Frame(info, bg=C["card"])
            fila_top.pack(fill=tk.X)
            tk.Label(fila_top,
                     text=f"{anfitrion.avatar}  {anfitrion.nombre}  ({anfitrion.pais.title()})",
                     font=("Courier New", 10, "bold"),
                     fg=anfitrion.color, bg=C["card"]).pack(side=tk.LEFT)
            tk.Label(fila_top, text=f"★ {anfitrion.reputacion}",
                     font=("Courier New", 9), fg=C["yellow"], bg=C["card"]).pack(side=tk.LEFT, padx=10)
            tk.Label(fila_top, text=f"Match: {puntuacion} pts",
                     font=("Courier New", 9, "bold"), fg=C["green"], bg=C["card"]).pack(side=tk.RIGHT)

            tk.Label(info,
                     text=f"Necesita: {', '.join(anfitrion.necesita)}  |  Ofrece: {', '.join(anfitrion.ofrece)}",
                     font=("Courier New", 8), fg=C["muted"], bg=C["card"]).pack(anchor=tk.W)

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: ALGORITMOS (panel educativo)
    # ════════════════════════════════════════════════════════════
    def _init_tab_algoritmos(self):
        cont = tk.Frame(self.tab_algoritmos, bg=C["bg"])
        cont.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)

        tk.Label(cont, text="🧠  ALGORITMOS DEL SISTEMA",
                 font=("Courier New", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 14))

        # Tabla de algoritmos
        info_algoritmos = [
            ("Dijkstra",       "Ruta más accesible",   "Cola de prioridad (heapq). Minimiza la dificultad acumulada.",  C["green"]),
            ("BFS",            "Ruta más barata",      "Búsqueda en anchura. Minimiza el número de países intermedios.", C["teal"]),
            ("DFS",            "Rutas alternativas",   "Búsqueda en profundidad. Explora todos los caminos posibles.",   C["purple"]),
            ("Floyd-Warshall", "Distancias globales",  "Calcula la dificultad mínima entre TODOS los pares de países.", C["yellow"]),
            ("Heapq Matching", "Mejor anfitrión",      "Cola de prioridad. Ordena anfitriones por compatibilidad.",     C["accent"]),
        ]

        for nombre, uso, descripcion, color in info_algoritmos:
            card = tk.Frame(cont, bg=C["card"],
                            highlightbackground=color, highlightthickness=1)
            card.pack(fill=tk.X, pady=(0, 8))
            tk.Frame(card, bg=color, width=4).pack(side=tk.LEFT, fill=tk.Y)
            info = tk.Frame(card, bg=C["card"])
            info.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=12, pady=10)
            fila = tk.Frame(info, bg=C["card"])
            fila.pack(fill=tk.X)
            tk.Label(fila, text=nombre, font=("Courier New", 11, "bold"),
                     fg=color, bg=C["card"]).pack(side=tk.LEFT)
            tk.Label(fila, text=f"  →  {uso}", font=("Courier New", 9),
                     fg=C["text"], bg=C["card"]).pack(side=tk.LEFT)
            tk.Label(info, text=descripcion, font=("Courier New", 8),
                     fg=C["muted"], bg=C["card"]).pack(anchor=tk.W)

        # Mostrar matriz Floyd-Warshall resumida
        tk.Frame(cont, bg=C["border"], height=1).pack(fill=tk.X, pady=(10, 8))
        tk.Label(cont, text="Dificultad mínima desde 'inicio' a cada país (Floyd-Warshall):",
                 font=("Courier New", 9, "bold"), fg=C["yellow"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 6))

        matriz = self.calculador.obtener_matriz_distancias()
        fila_fw = tk.Frame(cont, bg=C["bg"])
        fila_fw.pack(fill=tk.X)

        for nodo_id, nodo in self.grafo.nodos.items():
            dist = matriz.get("inicio", {}).get(nodo_id, float("inf"))
            dist_str = "0" if dist == 0 else ("∞" if dist == float("inf") else str(int(dist)))
            col = C["green"] if dist <= 3 else (C["yellow"] if dist <= 6 else C["red"])
            blk = tk.Frame(fila_fw, bg=C["card"],
                           highlightbackground=col, highlightthickness=1)
            blk.pack(side=tk.LEFT, padx=(0, 6), pady=2, ipadx=6, ipady=4)
            tk.Label(blk, text=nodo.bandera, font=("Arial", 10), bg=C["card"]).pack()
            tk.Label(blk, text=dist_str, font=("Courier New", 9, "bold"),
                     fg=col, bg=C["card"]).pack()

    # ════════════════════════════════════════════════════════════
    # PESTAÑA: HISTORIAL
    # ════════════════════════════════════════════════════════════
    def _init_tab_historial(self):
        cont = tk.Frame(self.tab_historial, bg=C["bg"])
        cont.pack(fill=tk.BOTH, expand=True, padx=16, pady=14)
        tk.Label(cont, text="📚  HISTORIAL DE RUTAS CALCULADAS",
                 font=("Courier New", 11, "bold"),
                 fg=C["accent"], bg=C["bg"]).pack(anchor=tk.W, pady=(0, 14))
        self.frame_historial = cont

    def _refrescar_historial(self):
        for w in self.frame_historial.winfo_children():
            if isinstance(w, tk.Frame):
                w.destroy()
        for i, (nodos, etiqueta, algoritmo) in enumerate(reversed(self.historial)):
            card = tk.Frame(self.frame_historial, bg=C["card"],
                            highlightbackground=C["border"], highlightthickness=1)
            card.pack(fill=tk.X, pady=(0, 6))
            tk.Label(card, text=f"#{len(self.historial)-i}  [{algoritmo}]  {etiqueta}",
                     font=("Courier New", 9), fg=C["text"], bg=C["card"],
                     padx=10, pady=6).pack(anchor=tk.W)

    # ════════════════════════════════════════════════════════════
    # LÓGICA DE EVENTOS
    # ════════════════════════════════════════════════════════════
    def _verificar_visa(self, event=None):
        dest = self.nodo_destino.get()
        nodo = self.grafo.nodos.get(dest)
        if nodo and nodo.requiere_visa:
            self._label_visa.pack(side=tk.LEFT, padx=(0, 4))
        else:
            self._label_visa.pack_forget()

    def calcular_ruta(self):
        inicio  = self.nodo_inicio.get()
        destino = self.nodo_destino.get()

        if inicio == destino:
            messagebox.showerror("Error", "El origen y destino no pueden ser iguales.")
            return

        tipo = self.tipo_ruta.get()

        if tipo == "barata":
            # BFS — menos pasos (menos transporte)
            pasos = self.calculador.ruta_mas_barata(inicio, destino)
            algoritmo = "BFS — Menos pasos"
        else:
            # Dijkstra — menor dificultad acumulada
            pasos = self.calculador.ruta_mas_accesible(inicio, destino)
            algoritmo = "Dijkstra — Menor dificultad"

        if not pasos:
            messagebox.showerror("Sin ruta", "No se encontró ruta válida.")
            return

        # Extraer lista de nodo_ids para el mapa
        self.ruta_actual = [pasos[0]["desde_id"]] + [p["hasta_id"] for p in pasos]

        # Guardar en historial
        etiqueta = " → ".join(
            self.grafo.nodos[n].nombre for n in self.ruta_actual
        )
        self.historial.append((self.ruta_actual, etiqueta, algoritmo))
        self._refrescar_historial()

        # Iluminar en el mapa
        self.canvas_mapa.iluminar_ruta(self.ruta_actual)

        # Actualizar panel de ruta
        self.panel_ruta.set_ruta(pasos, algoritmo)

        # Cambiar a la pestaña de ruta para ver el resultado
        self.notebook.select(self.tab_ruta)

        messagebox.showinfo(
            f"✓ Ruta — {algoritmo}",
            f"{'  →  '.join(self.grafo.nodos[n].nombre for n in self.ruta_actual)}"
        )

    def animar_ruta(self):
        if not self.ruta_actual:
            messagebox.showwarning("Sin ruta", "Primero calcula una ruta.")
            return
        self.notebook.select(self.tab_mapa)
        self.canvas_mapa.animar_ruta(self.ruta_actual)

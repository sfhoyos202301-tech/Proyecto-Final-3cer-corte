# ============================================================
# CANVAS DEL MAPA — Dibuja el grafo en pantalla
# ============================================================
# Este módulo toma el Grafo (estructura matemática) y lo
# CONVIERTE EN IMÁGENES en el canvas de tkinter.
#
# Responsabilidades:
#   - Calcular la posición X,Y de cada nodo en el canvas
#   - Dibujar las líneas (conexiones) entre nodos
#   - Dibujar los círculos (nodos) con bandera y nombre
#   - Iluminar la ruta cuando el usuario la calcula
#   - Animar el recorrido paso a paso
#
# Este módulo NO calcula rutas.
# Solo dibuja lo que le dicen.
# ============================================================

import tkinter as tk
from tkinter import font as tkfont


# Colores del mapa
COLOR_FONDO          = "#0a0f1e"
COLOR_LINEA_NORMAL   = "#2a3f5f"
COLOR_LINEA_ACTIVA   = "#f97316"    # naranja — ruta seleccionada
COLOR_LINEA_FACIL    = "#22d3a5"    # verde
COLOR_LINEA_MEDIA    = "#fbbf24"    # amarillo
COLOR_LINEA_DIFICIL  = "#f43f5e"    # rojo
COLOR_NODO_FONDO     = "#141d30"
COLOR_NODO_ACTIVO    = "#f97316"
COLOR_TEXTO          = "#cbd5e1"
COLOR_TEXTO_MUTED    = "#4b6484"
COLOR_VISA           = "#f43f5e"


def color_por_dificultad(dificultad):
    """Devuelve el color correspondiente a la dificultad de una conexión."""
    return {1: COLOR_LINEA_FACIL, 2: COLOR_LINEA_MEDIA, 3: COLOR_LINEA_DIFICIL}.get(
        dificultad, COLOR_LINEA_NORMAL
    )


class CanvasMapa:
    """
    Componente visual que dibuja el grafo en un Canvas de tkinter.
    Se instancia desde la ventana principal y se le pasa el grafo.
    """

    def __init__(self, frame_padre, grafo, al_hacer_clic_nodo=None):
        self.grafo               = grafo
        self.al_hacer_clic_nodo  = al_hacer_clic_nodo  # callback al clickear un país
        self.ruta_activa         = []    # lista de nodo_ids de la ruta iluminada
        self._items_conexiones   = {}    # canvas_id → conexion, para cambiar colores
        self._items_nodos        = {}    # nodo_id → canvas_id del círculo
        self._job_animacion      = None  # referencia al after() para cancelarlo

        # Crear el canvas de tkinter
        self.canvas = tk.Canvas(
            frame_padre,
            bg=COLOR_FONDO,
            highlightthickness=0,
            cursor="crosshair"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Redibujar si cambia el tamaño de la ventana
        self.canvas.bind("<Configure>", lambda e: self._redibujar())

    # ── Coordenadas de cada nodo en el canvas ─────────────────
    # Estas posiciones están diseñadas para que el layout quede
    # parecido al diagrama: ruta principal horizontal de izq a der.
    # Los valores son FRACCIONES del canvas (0.0 a 1.0).
    # Así escalan cuando el usuario cambia el tamaño de la ventana.
    _POSICIONES_RELATIVAS = {
        # ── Ruta principal (banda central del diagrama) ──
        "inicio":    (0.04, 0.42),
        "colombia":  (0.16, 0.42),
        "ecuador":   (0.29, 0.40),
        "peru":      (0.42, 0.45),
        "chile":     (0.55, 0.55),
        "argentina": (0.68, 0.62),
        "usa":       (0.93, 0.18),
        # ── Ruta norte / alternativa superior ──
        "venezuela": (0.28, 0.25),
        "panama":    (0.40, 0.20),
        "costarica": (0.52, 0.18),
        "guatemala": (0.63, 0.16),
        "mexico":    (0.76, 0.14),
        # ── Ruta sur / alternativa inferior ──
        "bolivia":   (0.48, 0.57),
        "paraguay":  (0.60, 0.70),
        "brasil":    (0.72, 0.55),
        "uruguay":   (0.72, 0.72),
    }

    def _px(self, rx, ry, w, h, margen=0.04):
        """Convierte posición relativa (0..1) a píxeles en el canvas."""
        x = margen * w + rx * w * (1 - 2 * margen)
        y = margen * h + ry * h * (1 - 2 * margen)
        return int(x), int(y)

    # ── Dibujar todo el mapa ──────────────────────────────────
    def _redibujar(self):
        self.canvas.delete("all")
        self._items_conexiones = {}
        self._items_nodos      = {}

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 50 or h < 50:
            return

        self._dibujar_fondo_cuadricula(w, h)
        self._dibujar_todas_conexiones(w, h)
        self._dibujar_todos_nodos(w, h)
        self._dibujar_leyenda(w, h)

        # Si hay ruta activa, iluminarla
        if self.ruta_activa:
            self._iluminar_ruta(self.ruta_activa)

    # ── Fondo con cuadrícula sutil ────────────────────────────
    def _dibujar_fondo_cuadricula(self, w, h):
        paso = 60
        for x in range(0, w, paso):
            self.canvas.create_line(x, 0, x, h, fill="#0d1929", width=1)
        for y in range(0, h, paso):
            self.canvas.create_line(0, y, w, y, fill="#0d1929", width=1)

    # ── Dibujar todas las conexiones ─────────────────────────
    def _dibujar_todas_conexiones(self, w, h):
        for conexion in self.grafo.conexiones:
            if conexion.desde not in self._POSICIONES_RELATIVAS:
                continue
            if conexion.hasta not in self._POSICIONES_RELATIVAS:
                continue

            x1, y1 = self._px(*self._POSICIONES_RELATIVAS[conexion.desde], w, h)
            x2, y2 = self._px(*self._POSICIONES_RELATIVAS[conexion.hasta], w, h)

            es_alternativa = (conexion.tipo == "alternativa")
            color = COLOR_LINEA_NORMAL
            dash  = (6, 4) if es_alternativa else ()
            grosor = 1.5

            if es_alternativa:
                # Curva suave para rutas alternativas (línea bezier simple)
                dx, dy = x2 - x1, y2 - y1
                mx = (x1 + x2) // 2 + int(-dy * 0.2)
                my = (y1 + y2) // 2 + int(dx * 0.2)
                item = self.canvas.create_line(
                    x1, y1, mx, my, x2, y2,
                    fill=color, width=grosor, dash=dash,
                    smooth=True, arrow=tk.LAST, arrowshape=(7, 9, 3),
                    tags=("conexion", f"con_{conexion.desde}_{conexion.hasta}")
                )
            else:
                item = self.canvas.create_line(
                    x1, y1, x2, y2,
                    fill=color, width=grosor, dash=dash,
                    arrow=tk.LAST, arrowshape=(7, 9, 3),
                    tags=("conexion", f"con_{conexion.desde}_{conexion.hasta}")
                )

            self._items_conexiones[(conexion.desde, conexion.hasta)] = item

    # ── Dibujar todos los nodos ───────────────────────────────
    RADIO_NODO = 22

    def _dibujar_todos_nodos(self, w, h):
        r = self.RADIO_NODO
        for nodo_id, nodo in self.grafo.nodos.items():
            if nodo_id not in self._POSICIONES_RELATIVAS:
                continue

            cx, cy = self._px(*self._POSICIONES_RELATIVAS[nodo_id], w, h)
            color = nodo.color

            # Halo de visa (borde rojo punteado)
            if nodo.requiere_visa:
                self.canvas.create_oval(
                    cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7,
                    outline=COLOR_VISA, width=2, fill="", dash=(3, 3),
                    tags=("halo", f"halo_{nodo_id}")
                )
            else:
                self.canvas.create_oval(
                    cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4,
                    outline=color, width=1, fill="", stipple="gray25",
                    tags=("halo", f"halo_{nodo_id}")
                )

            # Círculo principal del nodo
            oval = self.canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                fill=COLOR_NODO_FONDO, outline=color, width=2,
                tags=("nodo", f"nodo_{nodo_id}")
            )
            self._items_nodos[nodo_id] = oval

            # Bandera dentro del nodo
            self.canvas.create_text(
                cx, cy - 3,
                text=nodo.bandera,
                font=("Arial", 13),
                tags=("bandera", f"bandera_{nodo_id}")
            )

            # Nombre debajo del nodo
            nombre_corto = nodo.nombre.split()[0]
            color_label  = COLOR_VISA if nodo.requiere_visa else COLOR_TEXTO_MUTED
            self.canvas.create_text(
                cx, cy + r + 11,
                text=nombre_corto,
                font=("Courier New", 7, "bold" if nodo.requiere_visa else "normal"),
                fill=color_label,
                tags=("label_nodo", f"label_{nodo_id}")
            )

            # Eventos de clic y hover en el nodo
            for tag in (f"nodo_{nodo_id}", f"bandera_{nodo_id}", f"halo_{nodo_id}"):
                self.canvas.tag_bind(
                    tag, "<Button-1>",
                    lambda e, n=nodo: self._clic_nodo(n)
                )
                self.canvas.tag_bind(
                    tag, "<Enter>",
                    lambda e, nid=nodo_id, c=color: self._hover_entrar(nid, c)
                )
                self.canvas.tag_bind(
                    tag, "<Leave>",
                    lambda e, nid=nodo_id, c=color: self._hover_salir(nid, c)
                )

    # ── Leyenda del mapa ──────────────────────────────────────
    def _dibujar_leyenda(self, w, h):
        lx, ly = 10, h - 70
        self.canvas.create_rectangle(
            lx - 2, ly - 4, lx + 190, ly + 62,
            fill=COLOR_NODO_FONDO, outline="#1e2d47", width=1
        )
        items = [
            (COLOR_LINEA_FACIL,   "─────", "Fácil (dif. 1)"),
            (COLOR_LINEA_MEDIA,   "─────", "Intermedio (dif. 2)"),
            (COLOR_LINEA_DIFICIL, "─────", "Difícil (dif. 3)"),
            (COLOR_VISA,          "- - -", "Requiere VISA ⚠️"),
        ]
        for idx, (col, linea, texto) in enumerate(items):
            yy = ly + 4 + idx * 14
            self.canvas.create_text(lx + 4,  yy, text=linea, font=("Courier New", 8, "bold"), fill=col, anchor="w")
            self.canvas.create_text(lx + 46, yy, text=texto, font=("Courier New", 7), fill=COLOR_TEXTO_MUTED, anchor="w")

    # ── Iluminar una ruta calculada ───────────────────────────
    def iluminar_ruta(self, nodos_ids):
        """Recibe lista de nodo_ids y pinta la ruta en naranja."""
        self.ruta_activa = nodos_ids
        self._redibujar()

    def _iluminar_ruta(self, nodos_ids):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()

        # Paso 1: colorear conexiones de la ruta
        for i in range(len(nodos_ids) - 1):
            key = (nodos_ids[i], nodos_ids[i + 1])
            if key in self._items_conexiones:
                conexion = self.grafo.obtener_conexion(*key)
                col = color_por_dificultad(conexion.dificultad) if conexion else COLOR_LINEA_ACTIVA
                self.canvas.itemconfig(self._items_conexiones[key], fill=col, width=3, dash=())

        # Paso 2: resaltar nodos de la ruta
        for nodo_id in nodos_ids:
            if nodo_id in self._items_nodos:
                self.canvas.itemconfig(
                    self._items_nodos[nodo_id],
                    fill="#1a2438", outline=COLOR_NODO_ACTIVO, width=3
                )
                self.canvas.itemconfig(f"label_{nodo_id}", fill=COLOR_TEXTO)

    def limpiar_ruta(self):
        """Apaga la ruta iluminada y redibuja todo normal."""
        self.ruta_activa = []
        self._redibujar()

    # ── Animación del recorrido ───────────────────────────────
    def animar_ruta(self, nodos_ids, velocidad_ms=400):
        """Ilumina el camino nodo a nodo con un delay entre cada uno."""
        if self._job_animacion:
            self.canvas.after_cancel(self._job_animacion)
        self.ruta_activa = nodos_ids
        self._redibujar()
        self._paso_animacion(nodos_ids, 0, velocidad_ms)

    def _paso_animacion(self, nodos_ids, idx, velocidad_ms):
        if idx >= len(nodos_ids):
            return
        nodo_id = nodos_ids[idx]
        if nodo_id in self._items_nodos:
            self.canvas.itemconfig(
                self._items_nodos[nodo_id],
                fill="#06b6d4", outline="#ffffff", width=3
            )
            self.canvas.itemconfig(f"label_{nodo_id}", fill="#ffffff")
        if idx > 0:
            key = (nodos_ids[idx - 1], nodo_id)
            if key in self._items_conexiones:
                self.canvas.itemconfig(self._items_conexiones[key],
                                       fill="#06b6d4", width=3, dash=())

        self._job_animacion = self.canvas.after(
            velocidad_ms,
            lambda: self._paso_animacion(nodos_ids, idx + 1, velocidad_ms)
        )

    # ── Eventos de interacción ────────────────────────────────
    def _clic_nodo(self, nodo):
        if self.al_hacer_clic_nodo:
            self.al_hacer_clic_nodo(nodo)

    def _hover_entrar(self, nodo_id, color):
        if nodo_id in self._items_nodos:
            self.canvas.itemconfig(
                self._items_nodos[nodo_id],
                fill="#1e2d47", outline="#f97316", width=3
            )

    def _hover_salir(self, nodo_id, color):
        if nodo_id in self.ruta_activa:
            return  # si está en la ruta activa, no apagarlo
        if nodo_id in self._items_nodos:
            self.canvas.itemconfig(
                self._items_nodos[nodo_id],
                fill=COLOR_NODO_FONDO, outline=color, width=2
            )

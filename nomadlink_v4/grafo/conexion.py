# ============================================================
# CONEXIÓN (ARISTA) DEL GRAFO
# ============================================================
# Una conexión une DOS NODOS (países).
# En el mapa visual, es la LÍNEA que va de un país a otro.
# En el grafo matemático, es una arista dirigida (con dirección).
#
# Atributos clave:
#   desde      → nodo_id de origen,  ej: "colombia"
#   hasta      → nodo_id de destino, ej: "ecuador"
#   dificultad → peso de la arista: 1=fácil, 2=intermedio, 3=difícil
#                Dijkstra usa este número para encontrar la ruta óptima.
#   tipo       → "principal" o "alternativa"
#                Las principales se dibujan con línea sólida.
#                Las alternativas se dibujan con línea punteada.
#   descripcion → texto que explica el intercambio, ej: "Programación ↔ Transporte"
#   costo_usd  → costo estimado en dólares del transporte en ese tramo
# ============================================================

class Conexion:
    def __init__(self, desde, hasta, dificultad, tipo, descripcion, costo_usd=0):
        self.desde       = desde
        self.hasta       = hasta
        self.dificultad  = dificultad   # peso real usado por los algoritmos
        self.tipo        = tipo          # "principal" | "alternativa"
        self.descripcion = descripcion
        self.costo_usd   = costo_usd

    def __repr__(self):
        return f"Conexion({self.desde} → {self.hasta}, dif={self.dificultad}, {self.tipo})"

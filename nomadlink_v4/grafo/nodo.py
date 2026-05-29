# ============================================================
# NODO DEL GRAFO
# ============================================================
# Un nodo representa UN PAÍS con SU ANFITRIÓN.
# En el mapa visual, cada nodo es el círculo con bandera.
# En el grafo matemático, es un vértice.
#
# Atributos clave:
#   nodo_id    → clave única, ej: "colombia", "peru"
#   nombre     → nombre visible en pantalla
#   bandera    → emoji de la bandera
#   color      → color del círculo en el mapa
#   anfitrion  → user_id de la persona que vive ahí
#   requiere_visa → si es True, la ruta se marca como difícil
# ============================================================

class Nodo:
    def __init__(
        self,
        nodo_id,
        nombre,
        bandera,
        color,
        anfitrion=None,
        requiere_visa=False
    ):
        self.nodo_id       = nodo_id
        self.nombre        = nombre
        self.bandera       = bandera
        self.color         = color
        self.anfitrion     = anfitrion      # user_id del anfitrión en este país
        self.requiere_visa = requiere_visa

    # Permite usar el nodo en prints y depuración fácilmente
    def __repr__(self):
        visa = " ⚠️VISA" if self.requiere_visa else ""
        return f"Nodo({self.bandera} {self.nombre}{visa})"

# ============================================================
# EL GRAFO — CORAZÓN DEL SISTEMA
# ============================================================
# Esta clase contiene TODO EL MAPA como estructura de datos.
#
# ¿Qué es un grafo?
#   Es una red de nodos conectados por aristas.
#   Aquí: nodos = países, aristas = rutas entre países.
#
# ¿Cómo se representa internamente?
#   Se usa una "lista de adyacencia":
#   grafo["colombia"] = [("ecuador", 1), ("venezuela", 1), ("peru", 2)]
#   Esto significa: desde Colombia puedes ir a Ecuador (dif=1),
#   Venezuela (dif=1) o Perú (dif=2, ruta alternativa).
#
# Esta clase NO dibuja nada.
# Solo guarda la estructura matemática del grafo.
# El mapa visual la lee para saber qué dibujar.
# Los algoritmos la leen para calcular rutas.
# ============================================================

from collections import defaultdict


class Grafo:
    def __init__(self):
        # Diccionario: nodo_id → objeto Nodo
        self.nodos = {}

        # Lista de todas las conexiones (aristas)
        self.conexiones = []

        # Lista de adyacencia: nodo_id → [(vecino_id, dificultad), ...]
        # Es la representación que usan los algoritmos de grafos
        self.lista_adyacencia = defaultdict(list)

    # ── Agregar un nodo al grafo ──────────────────────────────
    def agregar_nodo(self, nodo):
        self.nodos[nodo.nodo_id] = nodo

    # ── Agregar una conexión (arista dirigida) ────────────────
    def agregar_conexion(self, conexion):
        self.conexiones.append(conexion)
        # Registrar en la lista de adyacencia para los algoritmos
        self.lista_adyacencia[conexion.desde].append(
            (conexion.hasta, conexion.dificultad)
        )

    # ── Obtener todos los vecinos de un nodo ──────────────────
    def vecinos(self, nodo_id):
        """Devuelve lista de (vecino_id, dificultad) desde un nodo."""
        return self.lista_adyacencia.get(nodo_id, [])

    # ── Obtener la conexión entre dos nodos específicos ───────
    def obtener_conexion(self, desde, hasta):
        for c in self.conexiones:
            if c.desde == desde and c.hasta == hasta:
                return c
        return None

    # ── Información de depuración ─────────────────────────────
    def __repr__(self):
        return (
            f"Grafo({len(self.nodos)} nodos, "
            f"{len(self.conexiones)} conexiones)"
        )

# ============================================================
# CALCULADOR DE RUTAS
# ============================================================
# Esta clase conecta el grafo con los algoritmos.
# Es el "cerebro" que decide cómo calcular cada tipo de ruta.
#
# Recibe el grafo, los anfitriones y los intercambios.
# Llama al algoritmo correcto según lo que el usuario pide.
# Devuelve la ruta enriquecida con toda la información visual.
#
# Flujo:
#   1. Usuario elige origen, destino y tipo de ruta
#   2. CalculadorRutas llama al algoritmo correcto
#   3. El algoritmo devuelve lista de nodo_ids
#   4. CalculadorRutas enriquece esa lista con objetos reales
#   5. La interfaz dibuja el resultado
# ============================================================

from algoritmos.buscador_rutas import (
    dijkstra,
    bfs_menos_pasos,
    dfs_todos_los_caminos,
    floyd_warshall,
)


class CalculadorRutas:
    def __init__(self, grafo, anfitriones, intercambios):
        self.grafo        = grafo
        self.anfitriones  = anfitriones   # dict: nodo_id → Anfitrion
        self.intercambios = intercambios  # dict: nodo_id → Intercambio

        # Precalcular Floyd-Warshall una sola vez al iniciar
        # (es costoso, no queremos calcularlo cada vez que el usuario pide algo)
        self._matriz_distancias = None

    # ── Ruta más accesible (menor dificultad) ─────────────────
    def ruta_mas_accesible(self, inicio, destino):
        """Usa Dijkstra. Minimiza la dificultad acumulada del viaje."""
        nodos_ruta = dijkstra(self.grafo, inicio, destino)
        return self._enriquecer_ruta(nodos_ruta)

    # ── Ruta más barata (menos pasos) ─────────────────────────
    def ruta_mas_barata(self, inicio, destino):
        """Usa BFS. Minimiza el número de países intermedios."""
        nodos_ruta = bfs_menos_pasos(self.grafo, inicio, destino)
        return self._enriquecer_ruta(nodos_ruta)

    # ── Todas las rutas alternativas ──────────────────────────
    def rutas_alternativas(self, inicio, destino, max_pasos=7):
        """Usa DFS. Devuelve todos los caminos posibles enriquecidos."""
        todos = dfs_todos_los_caminos(self.grafo, inicio, destino, max_pasos)
        validos = [p for p in todos if len(p) > 1]
        return [self._enriquecer_ruta(p) for p in validos]

    # ── Distancia mínima entre todos los pares (Floyd-Warshall) ─
    def obtener_matriz_distancias(self):
        """
        Calcula (o devuelve en caché) la matriz de distancias mínimas
        entre todos los pares de nodos usando Floyd-Warshall.
        """
        if self._matriz_distancias is None:
            self._matriz_distancias = floyd_warshall(self.grafo)
        return self._matriz_distancias

    def distancia_minima(self, origen, destino):
        """Devuelve la dificultad mínima para ir de origen a destino."""
        matriz = self.obtener_matriz_distancias()
        return matriz.get(origen, {}).get(destino, float("inf"))

    # ── Enriquecer ruta: agregar objetos reales a la lista de IDs ─
    def _enriquecer_ruta(self, nodos_ids):
        """
        Convierte una lista plana de nodo_ids en una lista de dicts
        con toda la información: nodos, conexiones, anfitriones, intercambios.
        Esto es lo que la interfaz necesita para dibujar y mostrar.
        """
        if not nodos_ids or len(nodos_ids) < 2:
            return []

        pasos = []
        for i in range(len(nodos_ids) - 1):
            desde_id = nodos_ids[i]
            hasta_id = nodos_ids[i + 1]

            pasos.append({
                "desde_id":    desde_id,
                "hasta_id":    hasta_id,
                "nodo_desde":  self.grafo.nodos.get(desde_id),
                "nodo_hasta":  self.grafo.nodos.get(hasta_id),
                "conexion":    self.grafo.obtener_conexion(desde_id, hasta_id),
                "anfitrion":   self.anfitriones.get(hasta_id),
                "intercambio": self.intercambios.get(hasta_id),
            })

        return pasos

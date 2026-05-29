# ============================================================
# ALGORITMOS DE BÚSQUEDA DE RUTAS
# ============================================================
# Aquí viven TODOS los algoritmos que calculan rutas en el grafo.
# Cada algoritmo recibe el grafo y devuelve una lista de nodo_ids.
#
# Algoritmos implementados:
#   1. Dijkstra      → ruta de MENOR DIFICULTAD (la más accesible)
#   2. BFS           → ruta con MENOS PASOS (la más barata en transporte)
#   3. DFS           → explorar TODOS los caminos posibles
#   4. Floyd-Warshall→ calcular LA MEJOR RUTA entre TODOS los pares
#
# ¿Cuándo usa cada uno el sistema?
#   - Usuario elige "Más accesible"  → Dijkstra
#   - Usuario elige "Más barata"     → BFS
#   - Ver rutas alternativas         → DFS
#   - Panel de estadísticas          → Floyd-Warshall
# ============================================================

import heapq
from collections import defaultdict, deque


# ────────────────────────────────────────────────────────────
# 1. DIJKSTRA — Ruta de menor dificultad acumulada
# ────────────────────────────────────────────────────────────
# Usa una cola de prioridad (heapq) para siempre procesar
# primero el nodo más cercano/fácil.
# Peso de cada arista = dificultad (1, 2 o 3).
# Retorna: lista de nodo_ids desde inicio hasta destino.
# ────────────────────────────────────────────────────────────
def dijkstra(grafo, inicio, destino):
    # Distancia acumulada de inicio a cada nodo (infinito por defecto)
    distancias = defaultdict(lambda: float("inf"))
    distancias[inicio] = 0

    # De qué nodo venimos para reconstruir el camino al final
    anterior = {}

    # Cola de prioridad: (distancia_acumulada, nodo_actual)
    cola = [(0, inicio)]

    while cola:
        dist_actual, nodo_actual = heapq.heappop(cola)

        # Llegamos al destino — salir del bucle
        if nodo_actual == destino:
            break

        # Si ya encontramos un camino mejor antes, ignorar
        if dist_actual > distancias[nodo_actual]:
            continue

        # Explorar vecinos
        for vecino, peso in grafo.vecinos(nodo_actual):
            nueva_dist = dist_actual + peso
            if nueva_dist < distancias[vecino]:
                distancias[vecino] = nueva_dist
                anterior[vecino] = nodo_actual
                heapq.heappush(cola, (nueva_dist, vecino))

    # Reconstruir el camino de atrás hacia adelante
    camino = []
    nodo = destino
    while nodo is not None:
        camino.append(nodo)
        nodo = anterior.get(nodo)
    camino.reverse()

    return camino if camino and camino[0] == inicio else []


# ────────────────────────────────────────────────────────────
# 2. BFS — Ruta con menos pasos (menos conexiones)
# ────────────────────────────────────────────────────────────
# BFS = Breadth-First Search (búsqueda en anchura).
# Explora nivel por nivel: primero los vecinos directos,
# luego los vecinos de los vecinos, etc.
# NO considera pesos — solo cuenta el número de saltos.
# Útil para encontrar la ruta con menos países intermedios.
# Retorna: lista de nodo_ids.
# ────────────────────────────────────────────────────────────
def bfs_menos_pasos(grafo, inicio, destino):
    # Cola de BFS: cada elemento es (nodo_actual, camino_hasta_aquí)
    cola = deque([(inicio, [inicio])])
    visitados = {inicio}

    while cola:
        nodo_actual, camino = cola.popleft()

        if nodo_actual == destino:
            return camino  # primer camino encontrado = menos pasos

        for vecino, _ in grafo.vecinos(nodo_actual):
            if vecino not in visitados:
                visitados.add(vecino)
                cola.append((vecino, camino + [vecino]))

    return []  # no se encontró camino


# ────────────────────────────────────────────────────────────
# 3. DFS — Explorar todos los caminos posibles
# ────────────────────────────────────────────────────────────
# DFS = Depth-First Search (búsqueda en profundidad).
# Explora un camino hasta el fondo antes de retroceder.
# Devuelve TODOS los caminos posibles (hasta max_pasos).
# Útil para mostrar las rutas alternativas al usuario.
# ────────────────────────────────────────────────────────────
def dfs_todos_los_caminos(grafo, inicio, destino, max_pasos=7):
    todos_los_caminos = []
    visitados = set()

    def explorar(nodo_actual, camino_actual):
        if nodo_actual == destino:
            todos_los_caminos.append(camino_actual.copy())
            return
        if len(camino_actual) > max_pasos:
            return  # cortar caminos demasiado largos

        visitados.add(nodo_actual)
        for vecino, _ in grafo.vecinos(nodo_actual):
            if vecino not in visitados:
                camino_actual.append(vecino)
                explorar(vecino, camino_actual)
                camino_actual.pop()  # retroceder (backtrack)
        visitados.remove(nodo_actual)

    explorar(inicio, [inicio])
    return todos_los_caminos


# ────────────────────────────────────────────────────────────
# 4. FLOYD-WARSHALL — Todas las rutas óptimas de una vez
# ────────────────────────────────────────────────────────────
# Calcula la distancia mínima entre TODOS los pares de nodos.
# Resultado: matriz[A][B] = dificultad mínima para ir de A a B.
# Se usa en el panel de estadísticas para mostrar
# "qué tan difícil es llegar desde cualquier país a USA".
# Es más lento que Dijkstra pero lo resuelve todo de una vez.
# ────────────────────────────────────────────────────────────
def floyd_warshall(grafo):
    nodos = list(grafo.nodos.keys())
    INF = float("inf")

    # Inicializar matriz de distancias: todos en infinito
    dist = {a: {b: INF for b in nodos} for a in nodos}
    # La distancia de un nodo a sí mismo es 0
    for n in nodos:
        dist[n][n] = 0
    # Llenar con las conexiones directas conocidas
    for conexion in grafo.conexiones:
        if conexion.dificultad < dist[conexion.desde][conexion.hasta]:
            dist[conexion.desde][conexion.hasta] = conexion.dificultad

    # El algoritmo: probar si pasar por un nodo intermedio k
    # hace el camino de i a j más corto
    for k in nodos:
        for i in nodos:
            for j in nodos:
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]

    return dist  # dict[nodo_origen][nodo_destino] = dificultad_minima

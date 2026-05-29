# NomadLink v4 — Arquitectura del Proyecto

## ¿Cómo está organizado?

```
nomadlink_v4/
│
├── main.py                          ← PUNTO DE ENTRADA. Ejecuta esto.
│
├── grafo/                           ← ESTRUCTURA DEL GRAFO (matemática pura)
│   ├── nodo.py                      ← Qué es un NODO (un país con su anfitrión)
│   ├── conexion.py                  ← Qué es una CONEXIÓN (ruta entre países)
│   └── grafo.py                     ← El GRAFO completo (todos los nodos + conexiones)
│
├── algoritmos/                      ← ALGORITMOS que calculan rutas
│   ├── buscador_rutas.py            ← Dijkstra, BFS, DFS, Floyd-Warshall
│   └── calculador_rutas.py          ← Conecta el grafo con los algoritmos
│
├── intercambio/                     ← LÓGICA DE PERSONAS e intercambios
│   ├── viajero.py                   ← El usuario de la app
│   ├── anfitrion.py                 ← La persona que recibe al viajero
│   ├── trato.py                     ← El acuerdo entre viajero y anfitrión
│   └── motor_matching.py            ← Encuentra el mejor anfitrión (heapq)
│
├── datos/                           ← DATOS del sistema
│   └── cargador.py                  ← Crea todos los países, personas y rutas
│
└── interfaz/                        ← TODO LO VISUAL
    ├── ventana_principal.py         ← La ventana principal (une todo)
    ├── mapa/
    │   └── canvas_mapa.py           ← Dibuja el grafo en el canvas
    └── paneles/
        └── panel_ruta.py            ← Muestra los pasos del viaje calculado
```

## ¿Dónde se crean los nodos y el grafo?

**Los nodos (países) se crean en:** `datos/cargador.py` → función `_crear_grafo()`

**El grafo se construye en:** `grafo/grafo.py` → clase `Grafo`

**Los algoritmos están en:** `algoritmos/buscador_rutas.py`

**El mapa se dibuja en:** `interfaz/mapa/canvas_mapa.py`

## ¿Cómo fluye la información?

```
cargador.py          →  crea Grafo + Nodos + Conexiones + Personas
calculador_rutas.py  →  recibe el Grafo, corre Dijkstra/BFS/DFS/Floyd-Warshall
ventana_principal.py →  el usuario elige ruta → llama al calculador → pinta el mapa
canvas_mapa.py       →  recibe lista de nodo_ids → ilumina conexiones y nodos
panel_ruta.py        →  recibe pasos enriquecidos → dibuja tarjetas del viaje
```

## ¿Qué algoritmo hace qué?

| Algoritmo       | Cuándo se usa                          | Archivo                       |
|-----------------|----------------------------------------|-------------------------------|
| Dijkstra        | Ruta más accesible (menor dificultad)  | `algoritmos/buscador_rutas.py`|
| BFS             | Ruta más barata (menos pasos)          | `algoritmos/buscador_rutas.py`|
| DFS             | Rutas alternativas (todos los caminos) | `algoritmos/buscador_rutas.py`|
| Floyd-Warshall  | Distancias mínimas entre todos         | `algoritmos/buscador_rutas.py`|
| Heapq Matching  | Mejor anfitrión por compatibilidad     | `intercambio/motor_matching.py`|

## Para ejecutar

```bash
cd nomadlink_v4
python main.py
```

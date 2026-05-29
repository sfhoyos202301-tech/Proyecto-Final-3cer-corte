# ============================================================
# MOTOR DE MATCHING — ¿Quién es compatible con el viajero?
# ============================================================
# Este módulo compara las habilidades del viajero con las
# necesidades de cada anfitrión y calcula una puntuación
# de compatibilidad.
#
# También usa una cola de prioridad (heapq) para ordenar
# los anfitriones de mejor a peor match.
#
# Puntuación de compatibilidad:
#   Por cada habilidad del viajero que el anfitrión necesita → +10 pts
#   Por reputación del anfitrión → reputacion * 2 pts
#   Por trust points del anfitrión → trust_points / 100 pts
# ============================================================

import heapq


def calcular_compatibilidad(viajero, anfitrion):
    """
    Calcula qué tan compatible es un anfitrión para el viajero.
    Devuelve un número: mayor = mejor match.
    """
    puntuacion = 0

    # Habilidades que el viajero tiene y el anfitrión necesita
    habilidades_viajero = set(h.lower() for h in viajero.habilidades + viajero.ofrece)
    necesidades_anfitrion = set(n.lower() for n in anfitrion.necesita)

    coincidencias = habilidades_viajero & necesidades_anfitrion
    puntuacion += len(coincidencias) * 10

    # Reputación del anfitrión (anfitriones confiables valen más)
    puntuacion += anfitrion.reputacion * 2

    # Trust points del anfitrión
    puntuacion += anfitrion.trust_points / 100

    return round(puntuacion, 2)


def ordenar_anfitriones_por_compatibilidad(viajero, lista_anfitriones):
    """
    Recibe el viajero y una lista de anfitriones.
    Devuelve la lista ordenada de mejor a peor match.
    Usa heapq (cola de prioridad) para el ordenamiento eficiente.
    """
    # heapq es un min-heap, usamos negativo para simular max-heap
    cola_prioridad = []

    for anfitrion in lista_anfitriones:
        puntuacion = calcular_compatibilidad(viajero, anfitrion)
        # Negativo porque heapq saca el menor primero
        heapq.heappush(cola_prioridad, (-puntuacion, anfitrion.nombre, anfitrion))

    # Extraer en orden de mayor a menor puntuación
    resultado = []
    while cola_prioridad:
        puntuacion_neg, _, anfitrion = heapq.heappop(cola_prioridad)
        resultado.append((anfitrion, -puntuacion_neg))

    return resultado  # [(anfitrion, puntuacion), ...]

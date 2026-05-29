# ============================================================
# ANFITRIÓN — La persona que recibe al viajero en su país
# ============================================================
# Cada país tiene (opcionalmente) un anfitrión.
# El anfitrión NECESITA algo del viajero (habilidades)
# y a cambio OFRECE beneficios (hospedaje, comida, etc).
#
# El sistema de matching compara:
#   habilidades del viajero  ↔  necesidades del anfitrión
#
# Si hay compatibilidad → el intercambio es posible.
# ============================================================

class Anfitrion:
    def __init__(
        self,
        anfitrion_id,
        nombre,
        pais,
        habilidades=None,
        ofrece=None,
        necesita=None,
        trust_points=0,
        reputacion=0.0,
        avatar="👤",
        color="#ffffff"
    ):
        self.anfitrion_id = anfitrion_id
        self.nombre       = nombre
        self.pais         = pais
        self.habilidades  = habilidades or []
        self.ofrece       = ofrece or []
        self.necesita     = necesita or []
        self.trust_points = trust_points
        self.reputacion   = reputacion
        self.avatar       = avatar
        self.color        = color

    def __repr__(self):
        return f"Anfitrion({self.avatar} {self.nombre} en {self.pais})"

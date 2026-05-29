# ============================================================
# VIAJERO — El usuario principal del sistema
# ============================================================
# Representa a la persona que usa la aplicación.
# Tiene habilidades que ofrece y necesidades que satisface
# en cada intercambio.
#
# La reputación y los trust_points afectan qué rutas
# están disponibles y qué anfitriones aceptan al viajero.
# ============================================================

class Viajero:
    def __init__(
        self,
        viajero_id,
        nombre,
        pais_actual,
        habilidades=None,
        ofrece=None,
        necesita=None,
        trust_points=0,
        reputacion=0.0,
        avatar="👤",
        color="#ffffff"
    ):
        self.viajero_id   = viajero_id
        self.nombre       = nombre
        self.pais_actual  = pais_actual
        self.habilidades  = habilidades or []
        self.ofrece       = ofrece or []
        self.necesita     = necesita or []
        self.trust_points = trust_points
        self.reputacion   = reputacion
        self.avatar       = avatar
        self.color        = color

    # ── Gestión de habilidades ────────────────────────────────
    def agregar_habilidad(self, habilidad):
        if habilidad not in self.habilidades:
            self.habilidades.append(habilidad)

    def quitar_habilidad(self, habilidad):
        if habilidad in self.habilidades:
            self.habilidades.remove(habilidad)

    # ── Gestión de ofertas ────────────────────────────────────
    def agregar_oferta(self, oferta):
        if oferta not in self.ofrece:
            self.ofrece.append(oferta)

    def quitar_oferta(self, oferta):
        if oferta in self.ofrece:
            self.ofrece.remove(oferta)

    # ── Gestión de necesidades ────────────────────────────────
    def agregar_necesidad(self, necesidad):
        if necesidad not in self.necesita:
            self.necesita.append(necesidad)

    def quitar_necesidad(self, necesidad):
        if necesidad in self.necesita:
            self.necesita.remove(necesidad)

    def __repr__(self):
        return f"Viajero({self.avatar} {self.nombre}, ★{self.reputacion})"

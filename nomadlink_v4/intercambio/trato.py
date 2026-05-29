# ============================================================
# INTERCAMBIO — El acuerdo entre viajero y anfitrión
# ============================================================
# Cuando el viajero llega a un país, se produce un intercambio:
#   El viajero DA algo (habilidades/servicios)
#   El anfitrión DA algo a cambio (hospedaje/comida/transporte)
#
# Este objeto representa ese acuerdo específico.
# ============================================================

class Intercambio:
    def __init__(self, de_viajero, a_anfitrion, viajero_da=None, viajero_recibe=None):
        self.de_viajero      = de_viajero       # objeto Viajero
        self.a_anfitrion     = a_anfitrion      # objeto Anfitrion
        self.viajero_da      = viajero_da or []     # ej: ["Diseño web", "Inglés"]
        self.viajero_recibe  = viajero_recibe or [] # ej: ["Hospedaje", "Comida"]

    def __repr__(self):
        da  = ", ".join(self.viajero_da)
        rec = ", ".join(self.viajero_recibe)
        return f"Intercambio(da=[{da}] recibe=[{rec}])"

# ============================================================
# CARGADOR DE DATOS
# ============================================================
# Este archivo construye TODO el contenido del sistema:
#   - Los nodos del grafo (países)
#   - Las conexiones entre nodos (rutas)
#   - Los viajeros (usuarios)
#   - Los anfitriones (personas en cada país)
#   - Los intercambios (acuerdos posibles)
#
# Es el único lugar donde se definen estos datos.
# Si quieres agregar un país nuevo, lo haces aquí.
# Si quieres cambiar un intercambio, lo haces aquí.
#
# Al final construye y devuelve el Grafo completo,
# listo para que los algoritmos lo usen.
# ============================================================

from grafo.grafo       import Grafo
from grafo.nodo        import Nodo
from grafo.conexion    import Conexion
from intercambio.viajero    import Viajero
from intercambio.anfitrion  import Anfitrion
from intercambio.trato      import Intercambio


def construir_todo():
    """
    Punto de entrada principal.
    Devuelve: (grafo, viajeros, anfitriones, intercambios)
    """
    grafo        = _crear_grafo()
    viajeros     = _crear_viajeros()
    anfitriones  = _crear_anfitriones()
    intercambios = _crear_intercambios(viajeros, anfitriones)
    return grafo, viajeros, anfitriones, intercambios


# ────────────────────────────────────────────────────────────
# GRAFO: nodos + conexiones
# ────────────────────────────────────────────────────────────
def _crear_grafo():
    g = Grafo()

    # ── Agregar nodos (países) ────────────────────────────────
    # Cada nodo es un país con su bandera y anfitrión asignado
    nodos = [
        Nodo("inicio",    "TÚ (Colombia)",  "🇨🇴", "#00d4ff", anfitrion="david",  requiere_visa=False),
        Nodo("colombia",  "Colombia",        "🇨🇴", "#FFD700", anfitrion="ana",    requiere_visa=False),
        Nodo("ecuador",   "Ecuador",         "🇪🇨", "#3498db", anfitrion="carlos", requiere_visa=False),
        Nodo("peru",      "Perú",            "🇵🇪", "#e74c3c", anfitrion="laura",  requiere_visa=False),
        Nodo("bolivia",   "Bolivia",         "🇧🇴", "#FF6B35", anfitrion=None,     requiere_visa=False),
        Nodo("chile",     "Chile",           "🇨🇱", "#9b59b6", anfitrion="felipe", requiere_visa=False),
        Nodo("argentina", "Argentina",       "🇦🇷", "#27ae60", anfitrion="sofia",  requiere_visa=False),
        Nodo("uruguay",   "Uruguay",         "🇺🇾", "#00BFFF", anfitrion=None,     requiere_visa=False),
        Nodo("paraguay",  "Paraguay",        "🇵🇾", "#D52B1E", anfitrion=None,     requiere_visa=False),
        Nodo("brasil",    "Brasil",          "🇧🇷", "#009C3B", anfitrion="marcos", requiere_visa=False),
        Nodo("venezuela", "Venezuela",       "🇻🇪", "#CF1920", anfitrion=None,     requiere_visa=False),
        Nodo("panama",    "Panamá",          "🇵🇦", "#005293", anfitrion=None,     requiere_visa=False),
        Nodo("costarica", "Costa Rica",      "🇨🇷", "#002B7F", anfitrion=None,     requiere_visa=False),
        Nodo("guatemala", "Guatemala",       "🇬🇹", "#4997D0", anfitrion=None,     requiere_visa=False),
        Nodo("mexico",    "México",          "🇲🇽", "#C8102E", anfitrion="lucia",  requiere_visa=False),
        Nodo("usa",       "EE.UU.",          "🇺🇸", "#ff6b35", anfitrion=None,     requiere_visa=True),
    ]
    for nodo in nodos:
        g.agregar_nodo(nodo)

    # ── Agregar conexiones (rutas entre países) ───────────────
    # dificultad: 1=fácil(verde), 2=intermedio(amarillo), 3=difícil(rojo)
    # tipo: "principal" = línea sólida | "alternativa" = línea punteada
    conexiones = [
        # ── Ruta principal (la del diagrama) ──
        Conexion("inicio",    "colombia",  1, "principal",  "Diseño web ↔ Hospedaje+Comida",    costo_usd=50),
        Conexion("colombia",  "ecuador",   1, "principal",  "Programación ↔ Transporte",         costo_usd=80),
        Conexion("colombia",  "venezuela", 1, "principal",  "Ruta norte",                        costo_usd=60),
        Conexion("ecuador",   "peru",      1, "principal",  "Diseño ↔ Comida+Guía",              costo_usd=100),
        Conexion("peru",      "bolivia",   1, "principal",  "Ruta andina",                       costo_usd=70),
        Conexion("peru",      "chile",     1, "principal",  "Programación ↔ Transporte",         costo_usd=120),
        Conexion("bolivia",   "argentina", 1, "principal",  "Por tierra",                        costo_usd=90),
        Conexion("bolivia",   "paraguay",  1, "principal",  "Ruta central",                      costo_usd=60),
        Conexion("chile",     "argentina", 1, "principal",  "Inglés+Diseño ↔ Hospedaje",         costo_usd=80),
        Conexion("argentina", "uruguay",   1, "principal",  "Cruce del Río de la Plata",         costo_usd=40),
        Conexion("argentina", "paraguay",  1, "principal",  "Ruta noreste",                      costo_usd=70),
        Conexion("paraguay",  "brasil",    1, "principal",  "Frontera este",                     costo_usd=60),
        Conexion("brasil",    "venezuela", 1, "principal",  "Ruta norte",                        costo_usd=150),
        Conexion("venezuela", "panama",    1, "principal",  "Ruta caribeña",                     costo_usd=200),
        Conexion("panama",    "costarica", 1, "principal",  "Ruta centroamericana",              costo_usd=80),
        Conexion("costarica", "guatemala", 1, "principal",  "Centroamérica",                     costo_usd=90),
        Conexion("guatemala", "mexico",    1, "principal",  "Ruta norte",                        costo_usd=100),
        Conexion("mexico",    "usa",       1, "principal",  "Frontera norte ⚠️ VISA",            costo_usd=300),
        # ── Rutas alternativas (atajos) ──
        Conexion("colombia",  "peru",      2, "alternativa", "Vuelo directo Lima",               costo_usd=220),
        Conexion("ecuador",   "argentina", 2, "alternativa", "Vuelo Buenos Aires con escala",    costo_usd=350),
        Conexion("peru",      "argentina", 2, "alternativa", "Por tierra + ferry sur",           costo_usd=180),
        Conexion("brasil",    "argentina", 2, "alternativa", "Ruta sur",                         costo_usd=160),
        Conexion("colombia",  "panama",    2, "alternativa", "Vuelo Panamá",                     costo_usd=250),
    ]
    for conexion in conexiones:
        g.agregar_conexion(conexion)

    return g


# ────────────────────────────────────────────────────────────
# VIAJEROS (usuarios del sistema)
# ────────────────────────────────────────────────────────────
def _crear_viajeros():
    return {
        "david": Viajero(
            viajero_id  = "david",
            nombre      = "David Santiago",
            pais_actual = "inicio",
            habilidades = ["Programación", "Inglés", "Diseño"],
            ofrece      = ["Página web", "Clases de inglés", "Diseño de redes sociales", "Sistema para negocio"],
            necesita    = ["Transporte", "Hospedaje", "Comida"],
            trust_points= 850,
            reputacion  = 4.6,
            avatar      = "👨‍💻",
            color       = "#00d4ff"
        ),
    }


# ────────────────────────────────────────────────────────────
# ANFITRIONES (personas en cada país)
# ────────────────────────────────────────────────────────────
def _crear_anfitriones():
    return {
        "ana": Anfitrion(
            anfitrion_id = "ana",
            nombre       = "Ana",
            pais         = "colombia",
            habilidades  = ["Hospedaje", "Comida"],
            ofrece       = ["Hospedaje", "Comida"],
            necesita     = ["Página web", "Clases de inglés"],
            trust_points = 720,
            reputacion   = 4.4,
            avatar       = "👩",
            color        = "#FFD700"
        ),
        "carlos": Anfitrion(
            anfitrion_id = "carlos",
            nombre       = "Carlos",
            pais         = "ecuador",
            habilidades  = ["Transporte", "Hospedaje"],
            ofrece       = ["Transporte", "Hospedaje"],
            necesita     = ["Sistema para negocio", "Traducción inglés"],
            trust_points = 680,
            reputacion   = 4.2,
            avatar       = "👨",
            color        = "#3498db"
        ),
        "laura": Anfitrion(
            anfitrion_id = "laura",
            nombre       = "Laura",
            pais         = "peru",
            habilidades  = ["Comida", "Guía turística"],
            ofrece       = ["Comida", "Guía turística"],
            necesita     = ["Diseño de redes sociales", "Ayuda tecnológica"],
            trust_points = 760,
            reputacion   = 4.5,
            avatar       = "👩‍🦱",
            color        = "#e74c3c"
        ),
        "felipe": Anfitrion(
            anfitrion_id = "felipe",
            nombre       = "Felipe",
            pais         = "chile",
            habilidades  = ["Transporte"],
            ofrece       = ["Transporte hasta Argentina"],
            necesita     = ["Programa para organizar rutas", "App de entregas"],
            trust_points = 690,
            reputacion   = 4.3,
            avatar       = "👨‍🔧",
            color        = "#9b59b6"
        ),
        "sofia": Anfitrion(
            anfitrion_id = "sofia",
            nombre       = "Sofía",
            pais         = "argentina",
            habilidades  = ["Hospedaje", "Contactos"],
            ofrece       = ["Hospedaje", "Contactos"],
            necesita     = ["Clases de inglés", "Página web"],
            trust_points = 800,
            reputacion   = 4.7,
            avatar       = "👩‍🦰",
            color        = "#27ae60"
        ),
        "marcos": Anfitrion(
            anfitrion_id = "marcos",
            nombre       = "Marcos",
            pais         = "brasil",
            habilidades  = ["Guía turística", "Portugués"],
            ofrece       = ["Hospedaje", "Guía turística"],
            necesita     = ["Clases de inglés", "Diseño web"],
            trust_points = 710,
            reputacion   = 4.3,
            avatar       = "👨‍🌾",
            color        = "#009C3B"
        ),
        "lucia": Anfitrion(
            anfitrion_id = "lucia",
            nombre       = "Lucía",
            pais         = "mexico",
            habilidades  = ["Cocina", "Artesanía"],
            ofrece       = ["Comida", "Clases de cocina"],
            necesita     = ["Páginas web", "Traducción"],
            trust_points = 730,
            reputacion   = 4.5,
            avatar       = "👩‍🍳",
            color        = "#C8102E"
        ),
    }


# ────────────────────────────────────────────────────────────
# INTERCAMBIOS (acuerdos posibles en cada país)
# ────────────────────────────────────────────────────────────
def _crear_intercambios(viajeros, anfitriones):
    david = viajeros["david"]
    return {
        "colombia":  Intercambio(david, anfitriones["ana"],
                                 viajero_da=["Diseño web", "Clases de inglés"],
                                 viajero_recibe=["Hospedaje", "Comida"]),
        "ecuador":   Intercambio(david, anfitriones["carlos"],
                                 viajero_da=["Sistema para negocio"],
                                 viajero_recibe=["Transporte", "Hospedaje"]),
        "peru":      Intercambio(david, anfitriones["laura"],
                                 viajero_da=["Diseño de redes sociales"],
                                 viajero_recibe=["Comida", "Guía turística"]),
        "chile":     Intercambio(david, anfitriones["felipe"],
                                 viajero_da=["App de entregas"],
                                 viajero_recibe=["Transporte a Argentina"]),
        "argentina": Intercambio(david, anfitriones["sofia"],
                                 viajero_da=["Clases de inglés"],
                                 viajero_recibe=["Hospedaje", "Contactos"]),
        "brasil":    Intercambio(david, anfitriones["marcos"],
                                 viajero_da=["Diseño web"],
                                 viajero_recibe=["Hospedaje", "Guía turística"]),
        "mexico":    Intercambio(david, anfitriones["lucia"],
                                 viajero_da=["Páginas web"],
                                 viajero_recibe=["Comida", "Clases de cocina"]),
    }

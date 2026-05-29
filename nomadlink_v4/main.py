# ============================================================
# PUNTO DE ENTRADA — main.py
# ============================================================
# Este archivo es el que ejecutas para arrancar la aplicación.
# Solo hace tres cosas:
#   1. Crea la ventana raíz de tkinter
#   2. Crea la aplicación (VentanaPrincipal)
#   3. Arranca el bucle de eventos de la UI
#
# Todo lo demás está en los módulos del proyecto.
# ============================================================

import tkinter as tk
import sys, os

# Agregar la carpeta del proyecto al path de Python
# para que los imports de los módulos funcionen correctamente
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interfaz.ventana_principal import VentanaPrincipal

if __name__ == "__main__":
    root = tk.Tk()
    app  = VentanaPrincipal(root)
    root.mainloop()

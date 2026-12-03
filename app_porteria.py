"""Punto de entrada independiente para la variante UTPark Portería (Guarda)."""

from __future__ import annotations

import tkinter as tk

from servicios.gestor_utpark import GestorUTPark
from ui.ventana_porteria import VentanaPorteria


def main() -> None:
    root = tk.Tk()
    gestor = GestorUTPark()
    VentanaPorteria(root, gestor)
    root.mainloop()


if __name__ == "__main__":
    main()

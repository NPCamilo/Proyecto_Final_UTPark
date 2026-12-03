"""Punto de entrada independiente para la variante UTPark Estudiante."""

from __future__ import annotations

import tkinter as tk

from servicios.gestor_utpark import GestorUTPark
from ui.ventana_estudiante import VentanaEstudiante


def main() -> None:
    root = tk.Tk()
    gestor = GestorUTPark()
    VentanaEstudiante(root, gestor)
    root.mainloop()


if __name__ == "__main__":
    main()

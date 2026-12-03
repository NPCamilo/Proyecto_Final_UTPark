"""Identidad visual, paleta de colores y cargador de activos gráficos de UTPark."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk


RUTA_ASSETS = Path(__file__).resolve().parent.parent / "assets"

COLORES = {
    "navy": "#004177",
    "navy_oscuro": "#07162A",
    "azul_activo": "#0079DD",
    "cian": "#2EA5FF",
    "fondo": "#E8F3FF",
    "superficie": "#FFFFFF",
    "superficie_suave": "#D9EBFF",
    "borde": "#C2DCFA",
    "texto": "#07162A",
    "texto_secundario": "#4A6684",
    "verde": "#46B11B",
    "amarillo": "#E3A70E",
    "rojo": "#CE1C24",
    "gris": "#64748B",
}

FUENTE_TITULO = ("Segoe UI", 16, "bold")
FUENTE_SUBTITULO = ("Segoe UI", 12, "bold")
FUENTE_CUERPO = ("Segoe UI", 10)
FUENTE_CUERPO_BOLD = ("Segoe UI", 10, "bold")
FUENTE_PEQUENA = ("Segoe UI", 9)


def configurar_estilos(root: tk.Misc) -> None:
    """Configura estilos ttk consistentes con el branding de UTPark."""
    estilo = ttk.Style(root)
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        pass

    estilo.configure("TFrame", background=COLORES["fondo"])
    estilo.configure("Card.TFrame", background=COLORES["superficie"])
    estilo.configure(
        "Treeview",
        background=COLORES["superficie"],
        foreground=COLORES["texto"],
        fieldbackground=COLORES["superficie"],
        rowheight=28,
        font=FUENTE_CUERPO,
    )
    estilo.configure(
        "Treeview.Heading",
        background=COLORES["navy"],
        foreground="#FFFFFF",
        font=FUENTE_CUERPO_BOLD,
        relief="flat",
    )
    estilo.map("Treeview", background=[("selected", COLORES["azul_activo"])])


def cargar_imagen(
    nombre_archivo: str, ancho: int | None = None, alto: int | None = None
) -> ImageTk.PhotoImage | None:
    """Carga un PNG desde assets/ redimensionándolo con Pillow si se indica tamaño."""
    ruta = RUTA_ASSETS / nombre_archivo
    if not ruta.exists():
        return None
    try:
        img = Image.open(ruta)
        if ancho and alto:
            img = img.resize((ancho, alto), Image.Resampling.LANCZOS)
        elif ancho:
            proporcion = ancho / img.width
            img = img.resize((ancho, max(1, int(img.height * proporcion))), Image.Resampling.LANCZOS)
        elif alto:
            proporcion = alto / img.height
            img = img.resize((max(1, int(img.width * proporcion)), alto), Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(img)
    except Exception:
        return None


def aplicar_icono_ventana(ventana: tk.Tk | tk.Toplevel) -> None:
    """Aplica el ícono oficial de UTPark a una ventana Tkinter."""
    icono = cargar_imagen("UTPark_App_Icon.png", 64, 64)
    if icono is not None:
        ventana._utpark_icon_ref = icono  # type: ignore[attr-defined]
        ventana.iconphoto(False, icono)

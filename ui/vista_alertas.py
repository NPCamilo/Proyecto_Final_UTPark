"""Interfaz 4: Alertas en vivo (Observer) e historial persistido en JSON."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from modelos.parqueadero import Parqueadero
from patrones.observer import ObservadorParqueadero
from servicios.gestor_utpark import GestorUTPark
from ui.tema import COLORES, FUENTE_CUERPO, FUENTE_CUERPO_BOLD, FUENTE_PEQUENA, FUENTE_SUBTITULO, FUENTE_TITULO


class VistaAlertasHistorial(tk.Frame, ObservadorParqueadero):
    """Muestra alertas de estados críticos e historial de movimientos de portería."""

    def __init__(self, parent: tk.Misc, gestor: GestorUTPark) -> None:
        super().__init__(parent, bg=COLORES["fondo"])
        self.__gestor = gestor

        self.__construir_ui()
        self.__gestor.suscribir_global(self)
        self.refrescar()

    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        if self.winfo_exists():
            self.after(0, self.refrescar)

    def __construir_ui(self) -> None:
        encabezado = tk.Frame(self, bg=COLORES["fondo"], padx=16, pady=12)
        encabezado.pack(fill="x")

        tk.Label(
            encabezado,
            text="Alertas en Vivo e Historial de Movimientos",
            font=FUENTE_TITULO,
            fg=COLORES["navy"],
            bg=COLORES["fondo"],
        ).pack(side="left")

        tk.Button(
            encabezado,
            text="Recargar desde JSON",
            command=self.__recargar_json,
            bg=COLORES["azul_activo"],
            fg="#FFFFFF",
            font=FUENTE_PEQUENA,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
        ).pack(side="right")

        # Panel de alertas críticas generadas por Observer
        marco_alertas = tk.Frame(
            self,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=14,
            pady=10,
        )
        marco_alertas.pack(fill="x", padx=16, pady=(0, 12))

        tk.Label(
            marco_alertas,
            text="Alertas automáticas de ocupación crítica / cierre (Patrón Observer)",
            font=FUENTE_SUBTITULO,
            fg=COLORES["rojo"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(0, 6))

        self.__lista_alertas = tk.Listbox(
            marco_alertas,
            height=5,
            font=FUENTE_CUERPO,
            bg="#FFF8F8",
            fg=COLORES["texto"],
            relief="flat",
            highlightthickness=1,
            highlightbackground=COLORES["borde"],
        )
        self.__lista_alertas.pack(fill="x")

        # Tabla histórica de movimientos
        marco_tabla = tk.Frame(
            self,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=14,
            pady=10,
        )
        marco_tabla.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        tk.Label(
            marco_tabla,
            text="Bitácora de operaciones en Portería (Persistida en data/movimientos.json)",
            font=FUENTE_SUBTITULO,
            fg=COLORES["navy"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(0, 8))

        columnas = ("hora", "parqueadero", "accion", "disponibles", "estado", "responsable")
        self.__tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", height=11)
        encabezados = {
            "hora": ("Fecha / Hora", 145),
            "parqueadero": ("Parqueadero", 220),
            "accion": ("Operación", 170),
            "disponibles": ("Cupos Disp.", 95),
            "estado": ("Estado Semáforo", 120),
            "responsable": ("Responsable", 150),
        }
        for col, (titulo, ancho) in encabezados.items():
            self.__tabla.heading(col, text=titulo)
            self.__tabla.column(col, width=ancho, anchor="center" if col in ("disponibles", "estado") else "w")

        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.__tabla.yview)
        self.__tabla.configure(yscrollcommand=scroll.set)
        self.__tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def __recargar_json(self) -> None:
        self.__gestor.cargar_datos()
        self.refrescar()

    def refrescar(self) -> None:
        self.__lista_alertas.delete(0, tk.END)
        alertas = self.__gestor.alertas
        if not alertas:
            self.__lista_alertas.insert(
                tk.END,
                "Sin alertas críticas nuevas en esta sesión. Las alertas aparecen cuando un lote pasa a Rojo, Lleno o Mantenimiento.",
            )
        else:
            for a in alertas:
                self.__lista_alertas.insert(tk.END, a)

        for item in self.__tabla.get_children():
            self.__tabla.delete(item)
        for mov in self.__gestor.movimientos:
            self.__tabla.insert(
                "",
                tk.END,
                values=(
                    mov.timestamp,
                    mov.parqueadero_nombre,
                    mov.accion,
                    mov.disponibles_post,
                    mov.estado_post,
                    mov.responsable,
                ),
            )

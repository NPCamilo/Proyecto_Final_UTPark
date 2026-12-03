"""Interfaz 3: Lista de parqueaderos UTP y buscador por bloque (Implementa Observer)."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from modelos.parqueadero import Parqueadero
from modelos.vehiculo import Vehiculo
from patrones.observer import ObservadorParqueadero
from servicios.gestor_utpark import GestorUTPark
from ui.tema import COLORES, FUENTE_CUERPO, FUENTE_CUERPO_BOLD, FUENTE_PEQUENA, FUENTE_SUBTITULO, FUENTE_TITULO


class VistaListaParqueaderos(tk.Frame, ObservadorParqueadero):
    """Vista de tarjetas en vivo inspirada en 08_Lista_Parqueaderos_UTP.svg."""

    def __init__(
        self,
        parent: tk.Misc,
        gestor: GestorUTPark,
        vehiculo_activo: Vehiculo,
    ) -> None:
        super().__init__(parent, bg=COLORES["fondo"])
        self.__gestor = gestor
        self.__vehiculo = vehiculo_activo
        self.__busqueda = tk.StringVar()
        self.__filtro = tk.StringVar(value="Todos")

        self.__construir_ui()
        self.__gestor.suscribir_global(self)
        self.refrescar()

    def set_vehiculo(self, vehiculo: Vehiculo) -> None:
        self.__vehiculo = vehiculo
        self.refrescar()

    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        if self.winfo_exists():
            self.after(0, self.refrescar)

    def __construir_ui(self) -> None:
        # Banner superior resumen
        banner = tk.Frame(self, bg=COLORES["navy"], padx=20, pady=14)
        banner.pack(fill="x", padx=16, pady=(12, 8))

        self.__lbl_titulo = tk.Label(
            banner,
            text="Parqueaderos UTP",
            font=FUENTE_TITULO,
            fg="#FFFFFF",
            bg=COLORES["navy"],
        )
        self.__lbl_titulo.pack(anchor="w")

        self.__lbl_resumen = tk.Label(
            banner,
            text="0 cupos disponibles · En vivo",
            font=FUENTE_CUERPO,
            fg=COLORES["superficie_suave"],
            bg=COLORES["navy"],
        )
        self.__lbl_resumen.pack(anchor="w", pady=(2, 0))

        # Barra de filtros
        barra = tk.Frame(self, bg=COLORES["fondo"], padx=16, pady=6)
        barra.pack(fill="x")

        tk.Label(
            barra, text="Filtrar por bloque:", font=FUENTE_CUERPO_BOLD, fg=COLORES["navy"], bg=COLORES["fondo"]
        ).pack(side="left", padx=(0, 6))

        tk.Entry(
            barra,
            textvariable=self.__busqueda,
            font=FUENTE_CUERPO,
            bg="#FFFFFF",
            relief="solid",
            bd=1,
            width=26,
        ).pack(side="left", ipady=4, padx=(0, 12))
        self.__busqueda.trace_add("write", lambda *_: self.refrescar())

        for opcion in ("Todos", "Mi vehículo", "Carros", "Motos", "Con cupos"):
            tk.Radiobutton(
                barra,
                text=opcion,
                variable=self.__filtro,
                value=opcion,
                command=self.refrescar,
                indicatoron=False,
                bg="#FFFFFF",
                fg=COLORES["navy"],
                selectcolor=COLORES["navy"],
                activebackground=COLORES["azul_activo"],
                activeforeground="#FFFFFF",
                font=FUENTE_PEQUENA,
                padx=10,
                pady=4,
                bd=1,
                relief="solid",
                cursor="hand2",
            ).pack(side="left", padx=3)

        # Contenedor desplazable para tarjetas
        contenedor_scroll = tk.Frame(self, bg=COLORES["fondo"])
        contenedor_scroll.pack(fill="both", expand=True, padx=16, pady=(4, 12))

        self.__canvas = tk.Canvas(contenedor_scroll, bg=COLORES["fondo"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(contenedor_scroll, orient="vertical", command=self.__canvas.yview)
        self.__frame_tarjetas = tk.Frame(self.__canvas, bg=COLORES["fondo"])

        self.__frame_tarjetas.bind(
            "<Configure>",
            lambda _e: self.__canvas.configure(scrollregion=self.__canvas.bbox("all")),
        )
        self.__canvas.create_window((0, 0), window=self.__frame_tarjetas, anchor="nw", width=910)
        self.__canvas.configure(yscrollcommand=scrollbar.set)

        self.__canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def refrescar(self) -> None:
        self.__lbl_resumen.config(
            text=f"{self.__gestor.total_cupos_disponibles} cupos disponibles en campus · Actualización en vivo"
        )

        for widget in self.__frame_tarjetas.winfo_children():
            widget.destroy()

        parqueaderos = self.__gestor.filtrar_parqueaderos(
            filtro=self.__filtro.get(),
            texto_busqueda=self.__busqueda.get(),
            vehiculo_activo=self.__vehiculo,
        )

        if not parqueaderos:
            tk.Label(
                self.__frame_tarjetas,
                text="No se encontraron parqueaderos con ese criterio.",
                font=FUENTE_SUBTITULO,
                fg=COLORES["texto_secundario"],
                bg=COLORES["fondo"],
                pady=30,
            ).pack()
            return

        # Grilla de 2 columnas
        for idx, p in enumerate(parqueaderos):
            fila = idx // 2
            col = idx % 2
            self.__crear_tarjeta(p, fila, col)

        self.__frame_tarjetas.columnconfigure(0, weight=1)
        self.__frame_tarjetas.columnconfigure(1, weight=1)

    def __crear_tarjeta(self, p: Parqueadero, fila: int, col: int) -> None:
        color = p.estado.color_hex()
        tarjeta = tk.Frame(
            self.__frame_tarjetas,
            bg=color,
            padx=14,
            pady=12,
        )
        tarjeta.grid(row=fila, column=col, sticky="nsew", padx=6, pady=6)

        encabezado = tk.Frame(tarjeta, bg=color)
        encabezado.pack(fill="x")
        tk.Label(
            encabezado,
            text=p.nombre,
            font=FUENTE_SUBTITULO,
            fg="#FFFFFF",
            bg=color,
        ).pack(side="left")

        tk.Label(
            encabezado,
            text=p.tipo_permitido,
            font=("Segoe UI", 8, "bold"),
            fg=color,
            bg="#FFFFFF",
            padx=8,
            pady=2,
        ).pack(side="right")

        caja = tk.Frame(tarjeta, bg=COLORES["superficie_suave"], padx=12, pady=8)
        caja.pack(fill="x", pady=8)

        tk.Label(
            caja,
            text=f"{p.disponibles}" if not p.en_mantenimiento else "—",
            font=("Segoe UI", 22, "bold"),
            fg=p.estado.color_texto_hex(),
            bg=COLORES["superficie_suave"],
        ).pack(side="right")

        tk.Label(
            caja,
            text="CUPOS DISPONIBLES" if not p.en_mantenimiento else "EN MANTENIMIENTO",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy_oscuro"],
            bg=COLORES["superficie_suave"],
        ).pack(side="left")

        pie = tk.Frame(tarjeta, bg=color)
        pie.pack(fill="x")
        compatible = self.__vehiculo.es_compatible_con(p.tipo_permitido)
        etiqueta_comp = "Apto para tu vehículo" if compatible else "No apto para tu vehículo"
        tk.Label(
            pie,
            text=f"{p.bloque_cercano} · {p.minutos_a_pie} min a pie · {etiqueta_comp}",
            font=FUENTE_PEQUENA,
            fg="#FFFFFF",
            bg=color,
        ).pack(side="left")

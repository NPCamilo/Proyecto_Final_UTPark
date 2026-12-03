"""Interfaz 1: Acceso institucional (@utp.edu.co) y configuración de vehículo."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from modelos.usuario import ConductorUTP
from modelos.vehiculo import Automovil, Motocicleta, Vehiculo
from servicios.gestor_utpark import GestorUTPark
from ui.tema import COLORES, FUENTE_CUERPO, FUENTE_CUERPO_BOLD, FUENTE_PEQUENA, FUENTE_SUBTITULO, FUENTE_TITULO, cargar_imagen


class VistaLogin(tk.Frame):
    """Pantalla de bienvenida, autenticación y registro de vehículo para el estudiante."""

    def __init__(
        self,
        parent: tk.Misc,
        gestor: GestorUTPark,
        on_login_exitoso: Callable[[ConductorUTP, Vehiculo], None],
    ) -> None:
        super().__init__(parent, bg=COLORES["fondo"])
        self.__gestor = gestor
        self.__on_login_exitoso = on_login_exitoso
        self.__logo_img = cargar_imagen("UTPark_Logo_Para_Fondo_Claro.png", ancho=220)

        self.__construir_ui()
        self.__cargar_demo()

    def __construir_ui(self) -> None:
        contenedor = tk.Frame(self, bg=COLORES["fondo"])
        contenedor.place(relx=0.5, rely=0.5, anchor="center")

        # Tarjeta principal
        tarjeta = tk.Frame(
            contenedor,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=34,
            pady=28,
        )
        tarjeta.pack(padx=20, pady=20)

        if self.__logo_img is not None:
            tk.Label(tarjeta, image=self.__logo_img, bg=COLORES["superficie"]).pack(pady=(0, 6))
        else:
            tk.Label(
                tarjeta,
                text="UTPark",
                font=("Segoe UI", 24, "bold"),
                fg=COLORES["navy"],
                bg=COLORES["superficie"],
            ).pack(pady=(0, 6))

        tk.Label(
            tarjeta,
            text="No busques un lugar, encuéntralo",
            font=FUENTE_SUBTITULO,
            fg=COLORES["azul_activo"],
            bg=COLORES["superficie"],
        ).pack(pady=(0, 18))

        # Selector rápido de cuentas guardadas
        frame_rapido = tk.Frame(tarjeta, bg=COLORES["superficie_suave"], padx=12, pady=10)
        frame_rapido.pack(fill="x", pady=(0, 14))
        tk.Label(
            frame_rapido,
            text="Acceso rápido con perfil guardado:",
            font=FUENTE_PEQUENA,
            fg=COLORES["navy"],
            bg=COLORES["superficie_suave"],
        ).pack(anchor="w")

        conductores = self.__gestor.obtener_conductores()
        nombres = [f"{c.nombre} ({c.correo})" for c in conductores]
        self.__combo_perfiles = ttk.Combobox(
            frame_rapido, values=nombres, state="readonly", width=42
        )
        self.__combo_perfiles.pack(fill="x", pady=(4, 0))
        self.__combo_perfiles.bind("<<ComboboxSelected>>", self.__al_seleccionar_perfil)

        # Campos de usuario
        self.__var_nombre = tk.StringVar()
        self.__var_correo = tk.StringVar()
        self.__var_tipo = tk.StringVar(value="Automóvil")
        self.__var_placa = tk.StringVar()
        self.__var_modelo = tk.StringVar()
        self.__var_color = tk.StringVar()

        self.__crear_campo(tarjeta, "Nombre completo:", self.__var_nombre)
        self.__crear_campo(tarjeta, "Correo institucional (@utp.edu.co):", self.__var_correo)

        # Separador vehículo
        tk.Label(
            tarjeta,
            text="Configura tu vehículo de hoy",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(12, 6))

        frame_tipo = tk.Frame(tarjeta, bg=COLORES["superficie"])
        frame_tipo.pack(fill="x", pady=(0, 8))
        for opcion in ("Automóvil", "Motocicleta"):
            tk.Radiobutton(
                frame_tipo,
                text=opcion,
                variable=self.__var_tipo,
                value=opcion,
                bg=COLORES["superficie"],
                fg=COLORES["texto"],
                activebackground=COLORES["superficie"],
                selectcolor=COLORES["superficie_suave"],
                font=FUENTE_CUERPO_BOLD,
            ).pack(side="left", padx=(0, 18))

        fila_datos = tk.Frame(tarjeta, bg=COLORES["superficie"])
        fila_datos.pack(fill="x")
        self.__crear_campo_inline(fila_datos, "Placa (ej. ABC123 / ABC12D):", self.__var_placa, 16)
        self.__crear_campo_inline(fila_datos, "Modelo:", self.__var_modelo, 18)
        self.__crear_campo_inline(fila_datos, "Color:", self.__var_color, 12)

        tk.Button(
            tarjeta,
            text="Ingresar al Mapa Semáforo  →",
            command=self.__ingresar,
            bg=COLORES["navy"],
            fg="#FFFFFF",
            activebackground=COLORES["azul_activo"],
            activeforeground="#FFFFFF",
            font=FUENTE_SUBTITULO,
            relief="flat",
            cursor="hand2",
            padx=20,
            pady=10,
        ).pack(fill="x", pady=(18, 4))

        tk.Label(
            tarjeta,
            text="Tus datos y vehículo se guardan automáticamente en JSON.",
            font=FUENTE_PEQUENA,
            fg=COLORES["texto_secundario"],
            bg=COLORES["superficie"],
        ).pack()

    def __crear_campo(self, parent: tk.Misc, etiqueta: str, var: tk.StringVar) -> None:
        tk.Label(
            parent,
            text=etiqueta,
            font=FUENTE_PEQUENA,
            fg=COLORES["texto_secundario"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(4, 1))
        tk.Entry(
            parent,
            textvariable=var,
            font=FUENTE_CUERPO,
            bg="#F8FBFF",
            fg=COLORES["texto"],
            relief="solid",
            bd=1,
            width=45,
        ).pack(fill="x", ipady=5, pady=(0, 4))

    def __crear_campo_inline(
        self, parent: tk.Misc, etiqueta: str, var: tk.StringVar, ancho: int
    ) -> None:
        col = tk.Frame(parent, bg=COLORES["superficie"])
        col.pack(side="left", padx=(0, 8), fill="x", expand=True)
        tk.Label(
            col,
            text=etiqueta,
            font=FUENTE_PEQUENA,
            fg=COLORES["texto_secundario"],
            bg=COLORES["superficie"],
        ).pack(anchor="w")
        tk.Entry(
            col,
            textvariable=var,
            font=FUENTE_CUERPO,
            bg="#F8FBFF",
            fg=COLORES["texto"],
            relief="solid",
            bd=1,
            width=ancho,
        ).pack(fill="x", ipady=5)

    def __cargar_demo(self) -> None:
        conductores = self.__gestor.obtener_conductores()
        if conductores:
            self.__combo_perfiles.current(0)
            self.__rellenar_conductor(conductores[0])

    def __al_seleccionar_perfil(self, _event: tk.Event) -> None:
        idx = self.__combo_perfiles.current()
        conductores = self.__gestor.obtener_conductores()
        if 0 <= idx < len(conductores):
            self.__rellenar_conductor(conductores[idx])

    def __rellenar_conductor(self, conductor: ConductorUTP) -> None:
        self.__var_nombre.set(conductor.nombre)
        self.__var_correo.set(conductor.correo)
        if conductor.vehiculos:
            v = conductor.vehiculos[0]
            self.__var_tipo.set(v.tipo_vehiculo())
            self.__var_placa.set(v.placa)
            self.__var_modelo.set(v.modelo)
            self.__var_color.set(v.color)

    def __ingresar(self) -> None:
        try:
            tipo = self.__var_tipo.get()
            clase_v = Automovil if tipo == "Automóvil" else Motocicleta
            vehiculo = clase_v(
                placa=self.__var_placa.get(),
                modelo=self.__var_modelo.get(),
                color=self.__var_color.get(),
            )
            conductor = self.__gestor.autenticar_o_registrar_conductor(
                nombre=self.__var_nombre.get(),
                correo=self.__var_correo.get(),
                vehiculo=vehiculo,
            )
            self.__on_login_exitoso(conductor, vehiculo)
        except ValueError as err:
            messagebox.showerror("Validación UTPark", str(err), parent=self)

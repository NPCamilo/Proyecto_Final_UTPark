"""Interfaz 5: Variante UTPark Portería — Consola ágil para Guardas de Portería."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from modelos.parqueadero import Parqueadero
from patrones.observer import ObservadorParqueadero
from servicios.gestor_utpark import GestorUTPark
from ui.tema import (
    COLORES,
    FUENTE_CUERPO,
    FUENTE_CUERPO_BOLD,
    FUENTE_PEQUENA,
    FUENTE_SUBTITULO,
    FUENTE_TITULO,
    aplicar_icono_ventana,
    cargar_imagen,
    configurar_estilos,
)


class VentanaPorteria(ObservadorParqueadero):
    """Consola operativa independiente para que el guarda ajuste cupos por bloques."""

    def __init__(self, root: tk.Tk | tk.Toplevel, gestor: GestorUTPark) -> None:
        self.root = root
        self.__gestor = gestor
        self.__guarda = self.__gestor.obtener_guarda_activo()
        self.__logo_nav = cargar_imagen("UTPark_Logo_Para_Fondo_Oscuro.png", alto=30)

        self.root.title("UTPark — Consola Ágil de Portería")
        self.root.geometry("560x660")
        self.root.minsize(520, 620)
        self.root.configure(bg=COLORES["fondo"])
        aplicar_icono_ventana(self.root)
        configurar_estilos(self.root)

        self.__var_ajuste = tk.StringVar()
        self.__parqueaderos = self.__gestor.parqueaderos
        self.__indice_actual = 0

        self.__construir_ui()
        self.__gestor.suscribir_global(self)
        self.refrescar()

    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        """Callback del Patrón Observer: actualiza la consola si cambia cualquier parqueadero."""
        if self.root.winfo_exists():
            self.root.after(0, self.refrescar)

    def __construir_ui(self) -> None:
        # Barra superior institucional
        barra = tk.Frame(self.root, bg=COLORES["navy_oscuro"], height=58, padx=16)
        barra.pack(fill="x")
        barra.pack_propagate(False)

        if self.__logo_nav is not None:
            tk.Label(barra, image=self.__logo_nav, bg=COLORES["navy_oscuro"]).pack(side="left", padx=(0, 12))
        tk.Label(
            barra,
            text="CONSOLA PORTERÍA",
            font=FUENTE_SUBTITULO,
            fg=COLORES["cian"],
            bg=COLORES["navy_oscuro"],
        ).pack(side="left")

        tk.Label(
            barra,
            text=f"{self.__guarda.nombre} ({self.__guarda.codigo_turno})",
            font=FUENTE_PEQUENA,
            fg=COLORES["superficie_suave"],
            bg=COLORES["navy_oscuro"],
        ).pack(side="right")

        cuerpo = tk.Frame(self.root, bg=COLORES["fondo"], padx=18, pady=14)
        cuerpo.pack(fill="both", expand=True)

        # Selector de parqueadero
        tk.Label(
            cuerpo,
            text="Parqueadero asignado:",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["fondo"],
        ).pack(anchor="w")

        nombres = [f"{p.nombre} [{p.tipo_permitido}]" for p in self.__parqueaderos]
        self.__combo = ttk.Combobox(cuerpo, values=nombres, state="readonly", font=FUENTE_CUERPO)
        self.__combo.pack(fill="x", pady=(4, 12))
        if nombres:
            self.__combo.current(0)
        self.__combo.bind("<<ComboboxSelected>>", self.__al_cambiar_parqueadero)

        # Tarjeta semáforo en vivo
        self.__tarjeta_estado = tk.Frame(cuerpo, bg=COLORES["verde"], padx=16, pady=14)
        self.__tarjeta_estado.pack(fill="x", pady=(0, 14))

        self.__lbl_lote = tk.Label(
            self.__tarjeta_estado,
            text="",
            font=FUENTE_SUBTITULO,
            fg="#FFFFFF",
            bg=COLORES["verde"],
        )
        self.__lbl_lote.pack(anchor="w")

        self.__lbl_cupos = tk.Label(
            self.__tarjeta_estado,
            text="0 / 0",
            font=("Segoe UI", 28, "bold"),
            fg="#FFFFFF",
            bg=COLORES["verde"],
        )
        self.__lbl_cupos.pack(anchor="w", pady=(4, 2))

        self.__lbl_estado = tk.Label(
            self.__tarjeta_estado,
            text="",
            font=FUENTE_CUERPO,
            fg="#FFFFFF",
            bg=COLORES["verde"],
        )
        self.__lbl_estado.pack(anchor="w")

        # Bloque 1: Asignación rápida por cantidad (Entran vehículos -> menos cupos disponibles)
        panel_rapido = tk.Frame(
            cuerpo,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=14,
            pady=12,
        )
        panel_rapido.pack(fill="x", pady=(0, 12))

        tk.Label(
            panel_rapido,
            text="Registrar INGRESO de vehículos (descuenta cupos disponibles)",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(0, 8))

        fila_in = tk.Frame(panel_rapido, bg=COLORES["superficie"])
        fila_in.pack(fill="x", pady=(0, 12))
        for cant in (1, 3, 5):
            tk.Button(
                fila_in,
                text=f"+{cant} Ingreso(s)",
                command=lambda c=cant: self.__operar(c),
                bg=COLORES["navy"],
                fg="#FFFFFF",
                activebackground=COLORES["azul_activo"],
                activeforeground="#FFFFFF",
                font=FUENTE_CUERPO_BOLD,
                relief="flat",
                pady=8,
                cursor="hand2",
            ).pack(side="left", fill="x", expand=True, padx=4)

        tk.Label(
            panel_rapido,
            text="Registrar SALIDA de vehículos (libera cupos disponibles)",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(0, 8))

        fila_out = tk.Frame(panel_rapido, bg=COLORES["superficie"])
        fila_out.pack(fill="x")
        for cant in (1, 3, 5):
            tk.Button(
                fila_out,
                text=f"-{cant} Salida(s)",
                command=lambda c=cant: self.__operar(-c),
                bg=COLORES["verde"],
                fg="#FFFFFF",
                activebackground="#13A409",
                activeforeground="#FFFFFF",
                font=FUENTE_CUERPO_BOLD,
                relief="flat",
                pady=8,
                cursor="hand2",
            ).pack(side="left", fill="x", expand=True, padx=4)

        # Bloque 2: Ajuste directo y mantenimiento
        panel_directo = tk.Frame(
            cuerpo,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=14,
            pady=12,
        )
        panel_directo.pack(fill="x", pady=(0, 12))

        tk.Label(
            panel_directo,
            text="Ajuste directo de disponibilidad y control operativo",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["superficie"],
        ).pack(anchor="w", pady=(0, 8))

        fila_dir = tk.Frame(panel_directo, bg=COLORES["superficie"])
        fila_dir.pack(fill="x")
        tk.Label(
            fila_dir,
            text="Cupos disp. exactos:",
            font=FUENTE_CUERPO,
            fg=COLORES["texto_secundario"],
            bg=COLORES["superficie"],
        ).pack(side="left")

        tk.Entry(
            fila_dir,
            textvariable=self.__var_ajuste,
            font=FUENTE_CUERPO_BOLD,
            width=8,
            bg="#F8FBFF",
            relief="solid",
            bd=1,
            justify="center",
        ).pack(side="left", padx=8, ipady=4)

        tk.Button(
            fila_dir,
            text="Fijar cupos",
            command=self.__fijar_directo,
            bg=COLORES["azul_activo"],
            fg="#FFFFFF",
            font=FUENTE_CUERPO_BOLD,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        self.__btn_mant = tk.Button(
            fila_dir,
            text="Mantenimiento",
            command=self.__toggle_mantenimiento,
            bg=COLORES["gris"],
            fg="#FFFFFF",
            font=FUENTE_CUERPO_BOLD,
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
        )
        self.__btn_mant.pack(side="right")

        # Últimos movimientos
        tk.Label(
            cuerpo,
            text="Últimos movimientos registrados:",
            font=FUENTE_PEQUENA,
            fg=COLORES["navy"],
            bg=COLORES["fondo"],
        ).pack(anchor="w")

        self.__lista_reciente = tk.Listbox(
            cuerpo,
            height=5,
            font=FUENTE_PEQUENA,
            bg=COLORES["superficie"],
            fg=COLORES["texto"],
            relief="solid",
            bd=1,
        )
        self.__lista_reciente.pack(fill="both", expand=True, pady=(4, 0))

    def __parqueadero_actual(self) -> Parqueadero:
        return self.__parqueaderos[self.__indice_actual]

    def __al_cambiar_parqueadero(self, _event: tk.Event) -> None:
        idx = self.__combo.current()
        if 0 <= idx < len(self.__parqueaderos):
            self.__indice_actual = idx
            self.refrescar()

    def __operar(self, delta: int) -> None:
        try:
            self.__gestor.operar_porteria(
                self.__parqueadero_actual().id, delta, self.__guarda
            )
        except (ValueError, PermissionError) as err:
            messagebox.showwarning("Operación Portería", str(err), parent=self.root)

    def __fijar_directo(self) -> None:
        try:
            valor = int(self.__var_ajuste.get().strip())
            self.__gestor.fijar_cupos_porteria(
                self.__parqueadero_actual().id, valor, self.__guarda
            )
            self.__var_ajuste.set("")
        except ValueError as err:
            messagebox.showwarning(
                "Ajuste directo",
                f"Ingresa un número entero válido.\nDetalle: {err}",
                parent=self.root,
            )

    def __toggle_mantenimiento(self) -> None:
        p = self.__parqueadero_actual()
        self.__gestor.cambiar_mantenimiento_porteria(
            p.id, not p.en_mantenimiento, self.__guarda
        )

    def refrescar(self) -> None:
        p = self.__parqueadero_actual()
        color = p.estado.color_hex()
        self.__tarjeta_estado.configure(bg=color)
        for lbl in (self.__lbl_lote, self.__lbl_cupos, self.__lbl_estado):
            lbl.configure(bg=color)

        self.__lbl_lote.configure(text=f"{p.nombre} ({p.tipo_permitido})")
        self.__lbl_cupos.configure(text=f"{p.disponibles} disponibles / {p.aforo_maximo} aforo")
        self.__lbl_estado.configure(
            text=f"Estado: {p.estado.nombre()} — {p.estado.mensaje()} · {p.ultima_actualizacion}"
        )
        self.__btn_mant.configure(
            text="Reabrir Lote" if p.en_mantenimiento else "Mantenimiento",
            bg=COLORES["amarillo"] if p.en_mantenimiento else COLORES["gris"],
        )

        self.__lista_reciente.delete(0, tk.END)
        for mov in self.__gestor.movimientos[:8]:
            self.__lista_reciente.insert(
                tk.END,
                f"[{mov.timestamp.split(' ')[1]}] {mov.parqueadero_nombre} · {mov.accion} -> {mov.disponibles_post} disp. ({mov.estado_post})",
            )

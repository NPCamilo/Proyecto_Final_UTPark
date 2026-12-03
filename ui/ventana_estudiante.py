"""Ventana principal de la variante UTPark Estudiante / Conductor."""

from __future__ import annotations

import tkinter as tk

from modelos.usuario import ConductorUTP
from modelos.vehiculo import Vehiculo
from servicios.gestor_utpark import GestorUTPark
from ui.tema import COLORES, FUENTE_CUERPO_BOLD, FUENTE_PEQUENA, aplicar_icono_ventana, cargar_imagen, configurar_estilos
from ui.vista_alertas import VistaAlertasHistorial
from ui.vista_lista import VistaListaParqueaderos
from ui.vista_login import VistaLogin
from ui.vista_mapa import VistaMapaCampus


class VentanaEstudiante:
    """Controlador visual de la aplicación UTPark para estudiantes y conductores."""

    def __init__(self, root: tk.Tk | tk.Toplevel, gestor: GestorUTPark) -> None:
        self.root = root
        self.__gestor = gestor
        self.__conductor: ConductorUTP | None = None
        self.__vehiculo: Vehiculo | None = None

        self.root.title("UTPark — Estudiante / Conductor")
        self.root.geometry("980x680")
        self.root.minsize(920, 620)
        self.root.configure(bg=COLORES["fondo"])
        aplicar_icono_ventana(self.root)
        configurar_estilos(self.root)

        self.__logo_nav = cargar_imagen("UTPark_Logo_Para_Fondo_Oscuro.png", alto=32)
        self.__barra_superior: tk.Frame | None = None
        self.__contenedor_vistas = tk.Frame(self.root, bg=COLORES["fondo"])
        self.__contenedor_vistas.pack(fill="both", expand=True)

        self.__vistas: dict[str, tk.Frame] = {}
        self.__botones_nav: dict[str, tk.Button] = {}
        self.__lbl_usuario: tk.Label | None = None

        self.__mostrar_login()

    def __limpiar_contenedor(self) -> None:
        for w in self.__contenedor_vistas.winfo_children():
            w.destroy()
        self.__vistas.clear()

    def __mostrar_login(self) -> None:
        if self.__barra_superior is not None:
            self.__barra_superior.destroy()
            self.__barra_superior = None
        self.__limpiar_contenedor()
        login = VistaLogin(self.__contenedor_vistas, self.__gestor, self.__al_iniciar_sesion)
        login.pack(fill="both", expand=True)

    def __al_iniciar_sesion(self, conductor: ConductorUTP, vehiculo: Vehiculo) -> None:
        self.__conductor = conductor
        self.__vehiculo = vehiculo
        self.__construir_barra_superior()
        self.__limpiar_contenedor()

        self.__vistas["mapa"] = VistaMapaCampus(
            self.__contenedor_vistas, self.__gestor, vehiculo
        )
        self.__vistas["lista"] = VistaListaParqueaderos(
            self.__contenedor_vistas, self.__gestor, vehiculo
        )
        self.__vistas["alertas"] = VistaAlertasHistorial(
            self.__contenedor_vistas, self.__gestor
        )
        self.__cambiar_vista("mapa")

    def __construir_barra_superior(self) -> None:
        if self.__barra_superior is not None:
            self.__barra_superior.destroy()

        barra = tk.Frame(self.root, bg=COLORES["navy"], height=58, padx=16)
        barra.pack(side="top", fill="x", before=self.__contenedor_vistas)
        barra.pack_propagate(False)
        self.__barra_superior = barra

        if self.__logo_nav is not None:
            tk.Label(barra, image=self.__logo_nav, bg=COLORES["navy"]).pack(side="left", padx=(0, 16))
        else:
            tk.Label(
                barra,
                text="UTPark",
                font=("Segoe UI", 16, "bold"),
                fg="#FFFFFF",
                bg=COLORES["navy"],
            ).pack(side="left", padx=(0, 16))

        self.__botones_nav.clear()
        pestanas = [
            ("mapa", "Mapa Campus"),
            ("lista", "Parqueaderos"),
            ("alertas", "Alertas e Historial"),
        ]
        for clave, texto in pestanas:
            btn = tk.Button(
                barra,
                text=texto,
                command=lambda c=clave: self.__cambiar_vista(c),
                bg=COLORES["navy"],
                fg="#FFFFFF",
                activebackground=COLORES["azul_activo"],
                activeforeground="#FFFFFF",
                font=FUENTE_CUERPO_BOLD,
                relief="flat",
                padx=14,
                pady=6,
                cursor="hand2",
            )
            btn.pack(side="left", padx=4)
            self.__botones_nav[clave] = btn

        tk.Button(
            barra,
            text="Cambiar perfil",
            command=self.__mostrar_login,
            bg="#0A5491",
            fg="#FFFFFF",
            font=FUENTE_PEQUENA,
            relief="flat",
            padx=10,
            pady=5,
            cursor="hand2",
        ).pack(side="right", padx=(8, 0))

        info_texto = ""
        if self.__conductor and self.__vehiculo:
            info_texto = (
                f"{self.__conductor.nombre} · "
                f"{self.__vehiculo.tipo_vehiculo()} [{self.__vehiculo.placa}]"
            )
        self.__lbl_usuario = tk.Label(
            barra,
            text=info_texto,
            font=FUENTE_PEQUENA,
            fg=COLORES["superficie_suave"],
            bg=COLORES["navy"],
        )
        self.__lbl_usuario.pack(side="right", padx=8)

    def __cambiar_vista(self, clave: str) -> None:
        for nombre, frame in self.__vistas.items():
            if nombre == clave:
                frame.pack(fill="both", expand=True)
                if hasattr(frame, "refrescar"):
                    frame.refrescar()  # type: ignore[attr-defined]
            else:
                frame.pack_forget()

        for nombre, btn in self.__botones_nav.items():
            btn.configure(
                bg=COLORES["azul_activo"] if nombre == clave else COLORES["navy"]
            )

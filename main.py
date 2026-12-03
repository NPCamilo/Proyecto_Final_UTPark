"""Lanzador unificado de UTPark (Variante Estudiante, Variante Portería y Demo Dual)."""

from __future__ import annotations

import tkinter as tk

from servicios.gestor_utpark import GestorUTPark
from ui.tema import COLORES, FUENTE_CUERPO, FUENTE_CUERPO_BOLD, FUENTE_PEQUENA, FUENTE_SUBTITULO, aplicar_icono_ventana, cargar_imagen
from ui.ventana_estudiante import VentanaEstudiante
from ui.ventana_porteria import VentanaPorteria


class LanzadorUTPark:
    """Panel central para iniciar las variantes gráficas de UTPark."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.__gestor = GestorUTPark()
        self.__logo = cargar_imagen("UTPark_Logo_Para_Fondo_Claro.png", ancho=230)

        self.root.title("UTPark — Panel Principal del Proyecto")
        self.root.geometry("480x430")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORES["fondo"])
        aplicar_icono_ventana(self.root)

        self.__construir_ui()

    def __construir_ui(self) -> None:
        tarjeta = tk.Frame(
            self.root,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=30,
            pady=24,
        )
        tarjeta.place(relx=0.5, rely=0.5, anchor="center")

        if self.__logo is not None:
            tk.Label(tarjeta, image=self.__logo, bg=COLORES["superficie"]).pack(pady=(0, 6))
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
            text="Movilidad Inteligente Universitaria · UTP",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["azul_activo"],
            bg=COLORES["superficie"],
        ).pack(pady=(0, 18))

        botones = [
            (
                "Abrir UTPark Estudiante",
                "Mapa semáforo, lista de lotes, filtros y alertas",
                COLORES["navy"],
                self.__abrir_estudiante,
            ),
            (
                "Abrir Consola de Portería (Guarda)",
                "Registro ágil por bloques (±1, ±3, ±5) y mantenimiento",
                COLORES["azul_activo"],
                self.__abrir_porteria,
            ),
            (
                "Demo Dual en Vivo (Observer + State)",
                "Abre ambas ventanas conectadas en tiempo real",
                COLORES["verde"],
                self.__abrir_ambas,
            ),
        ]

        for titulo, sub, color, cmd in botones:
            btn = tk.Button(
                tarjeta,
                text=f"{titulo}\n{sub}",
                command=cmd,
                bg=color,
                fg="#FFFFFF",
                activebackground=COLORES["navy_oscuro"],
                activeforeground="#FFFFFF",
                font=FUENTE_CUERPO_BOLD,
                relief="flat",
                cursor="hand2",
                width=40,
                pady=8,
            )
            btn.pack(fill="x", pady=5)

        tk.Label(
            tarjeta,
            text="Programación IV · POO, State, Observer, Tkinter & JSON",
            font=FUENTE_PEQUENA,
            fg=COLORES["texto_secundario"],
            bg=COLORES["superficie"],
        ).pack(pady=(12, 0))

    def __abrir_estudiante(self) -> None:
        ventana = tk.Toplevel(self.root)
        VentanaEstudiante(ventana, self.__gestor)

    def __abrir_porteria(self) -> None:
        ventana = tk.Toplevel(self.root)
        VentanaPorteria(ventana, self.__gestor)

    def __abrir_ambas(self) -> None:
        v_est = tk.Toplevel(self.root)
        v_est.geometry("980x680+20+30")
        VentanaEstudiante(v_est, self.__gestor)

        v_por = tk.Toplevel(self.root)
        v_por.geometry("560x660+1015+30")
        VentanaPorteria(v_por, self.__gestor)


def main() -> None:
    root = tk.Tk()
    LanzadorUTPark(root)
    root.mainloop()


if __name__ == "__main__":
    main()

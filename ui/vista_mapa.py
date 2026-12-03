"""Interfaz 2: Mapa Semáforo interactivo del campus UTP (Implementa Observer)."""

from __future__ import annotations

import tkinter as tk

from modelos.parqueadero import Parqueadero
from modelos.vehiculo import Vehiculo
from patrones.observer import ObservadorParqueadero
from servicios.gestor_utpark import GestorUTPark
from ui.tema import (
    COLORES,
    FUENTE_CUERPO,
    FUENTE_CUERPO_BOLD,
    FUENTE_PEQUENA,
    FUENTE_SUBTITULO,
    FUENTE_TITULO,
    cargar_imagen,
)


class VistaMapaCampus(tk.Frame, ObservadorParqueadero):
    """Muestra el mapa del campus UTP con pines semáforo en vivo y ficha de detalle."""

    ANCHO_MAPA = 620
    ALTO_MAPA = 470

    def __init__(
        self,
        parent: tk.Misc,
        gestor: GestorUTPark,
        vehiculo_activo: Vehiculo,
    ) -> None:
        super().__init__(parent, bg=COLORES["fondo"])
        self.__gestor = gestor
        self.__vehiculo = vehiculo_activo
        self.__filtro_actual = tk.StringVar(value="Todos")
        self.__busqueda = tk.StringVar()
        self.__seleccionado_id: str | None = None
        self.__campus_img = cargar_imagen(
            "UTPark_Campus_Clean.png", ancho=self.ANCHO_MAPA, alto=self.ALTO_MAPA
        )

        self.__construir_ui()
        self.__gestor.suscribir_global(self)
        self.refrescar()

    def set_vehiculo(self, vehiculo: Vehiculo) -> None:
        self.__vehiculo = vehiculo
        self.refrescar()

    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        """Callback del Patrón Observer: actualiza mapa y detalle al cambiar cualquier lote."""
        if self.winfo_exists():
            self.after(0, self.refrescar)

    def __construir_ui(self) -> None:
        # Barra superior de búsqueda y filtros
        barra = tk.Frame(self, bg=COLORES["fondo"], padx=16, pady=10)
        barra.pack(fill="x")

        tk.Label(
            barra,
            text="Buscar bloque o lote:",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["fondo"],
        ).pack(side="left", padx=(0, 6))

        entry_busqueda = tk.Entry(
            barra,
            textvariable=self.__busqueda,
            font=FUENTE_CUERPO,
            bg="#FFFFFF",
            relief="solid",
            bd=1,
            width=26,
        )
        entry_busqueda.pack(side="left", ipady=4, padx=(0, 12))
        self.__busqueda.trace_add("write", lambda *_: self.refrescar())

        for opcion in ("Todos", "Mi vehículo", "Carros", "Motos", "Con cupos"):
            tk.Radiobutton(
                barra,
                text=opcion,
                variable=self.__filtro_actual,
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
                pady=5,
                bd=1,
                relief="solid",
                cursor="hand2",
            ).pack(side="left", padx=3)

        # Cuerpo principal: Mapa a la izquierda + Detalle a la derecha
        cuerpo = tk.Frame(self, bg=COLORES["fondo"], padx=16, pady=4)
        cuerpo.pack(fill="both", expand=True)

        marco_mapa = tk.Frame(
            cuerpo,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=8,
            pady=8,
        )
        marco_mapa.pack(side="left", fill="both", expand=False)

        self.__canvas = tk.Canvas(
            marco_mapa,
            width=self.ANCHO_MAPA,
            height=self.ALTO_MAPA,
            bg="#D9E8F6",
            highlightthickness=0,
        )
        self.__canvas.pack()

        # Leyenda inferior del semáforo
        leyenda = tk.Frame(marco_mapa, bg=COLORES["superficie"], pady=6)
        leyenda.pack(fill="x")
        items_leyenda = [
            (">10 cupos", COLORES["verde"]),
            ("3-10 cupos", COLORES["amarillo"]),
            ("1-2 cupos", COLORES["rojo"]),
            ("0 cupos", COLORES["navy_oscuro"]),
            ("Mant.", COLORES["gris"]),
        ]
        for texto, color in items_leyenda:
            pill = tk.Frame(leyenda, bg=COLORES["superficie"])
            pill.pack(side="left", padx=8)
            tk.Label(pill, bg=color, width=2, height=1).pack(side="left", padx=(0, 4))
            tk.Label(
                pill,
                text=texto,
                font=FUENTE_PEQUENA,
                fg=COLORES["navy"],
                bg=COLORES["superficie"],
            ).pack(side="left")

        # Panel lateral de detalle del parqueadero seleccionado
        self.__panel_detalle = tk.Frame(
            cuerpo,
            bg=COLORES["superficie"],
            highlightbackground=COLORES["borde"],
            highlightthickness=2,
            padx=18,
            pady=18,
            width=310,
        )
        self.__panel_detalle.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self.__panel_detalle.pack_propagate(False)

    def refrescar(self) -> None:
        """Redibuja los pines en el Canvas y actualiza la ficha lateral."""
        parqueaderos = self.__gestor.filtrar_parqueaderos(
            filtro=self.__filtro_actual.get(),
            texto_busqueda=self.__busqueda.get(),
            vehiculo_activo=self.__vehiculo,
        )
        if not self.__seleccionado_id and parqueaderos:
            self.__seleccionado_id = parqueaderos[0].id

        self.__canvas.delete("all")
        if self.__campus_img is not None:
            self.__canvas.create_image(0, 0, anchor="nw", image=self.__campus_img)
        else:
            self.__canvas.create_rectangle(
                20, 20, self.ANCHO_MAPA - 20, self.ALTO_MAPA - 20,
                fill="#D9E8F6", outline=COLORES["navy"], width=2
            )
            self.__canvas.create_text(
                self.ANCHO_MAPA // 2, 36,
                text="CAMPUS UTP — MAPA SEMÁFORO",
                fill=COLORES["navy"], font=FUENTE_SUBTITULO
            )

        for p in parqueaderos:
            x = int(p.pos_mapa[0] * self.ANCHO_MAPA)
            y = int(p.pos_mapa[1] * self.ALTO_MAPA)
            color = p.estado.color_hex()
            es_sel = p.id == self.__seleccionado_id

            if es_sel:
                self.__canvas.create_oval(
                    x - 24, y - 24, x + 24, y + 24,
                    fill="", outline=COLORES["azul_activo"], width=3
                )

            tag = f"pin_{p.id}"
            self.__canvas.create_oval(
                x - 16, y - 16, x + 16, y + 16,
                fill=color, outline="#FFFFFF", width=2, tags=(tag,)
            )
            self.__canvas.create_text(
                x, y,
                text=str(p.disponibles) if not p.en_mantenimiento else "M",
                fill="#FFFFFF",
                font=FUENTE_CUERPO_BOLD,
                tags=(tag,),
            )
            self.__canvas.create_text(
                x, y + 24,
                text=p.id.replace("P-", ""),
                fill=COLORES["navy_oscuro"],
                font=("Segoe UI", 8, "bold"),
                tags=(tag,),
            )
            self.__canvas.tag_bind(
                tag, "<Button-1>", lambda _e, pid=p.id: self.__seleccionar(pid)
            )

        self.__renderizar_detalle(parqueaderos)

    def __seleccionar(self, parqueadero_id: str) -> None:
        self.__seleccionado_id = parqueadero_id
        self.refrescar()

    def __renderizar_detalle(self, visibles: list[Parqueadero]) -> None:
        for widget in self.__panel_detalle.winfo_children():
            widget.destroy()

        elegido = None
        for p in visibles:
            if p.id == self.__seleccionado_id:
                elegido = p
                break
        if elegido is None and visibles:
            elegido = visibles[0]
            self.__seleccionado_id = elegido.id

        if elegido is None:
            tk.Label(
                self.__panel_detalle,
                text="Sin resultados",
                font=FUENTE_TITULO,
                fg=COLORES["navy"],
                bg=COLORES["superficie"],
            ).pack(pady=30)
            tk.Label(
                self.__panel_detalle,
                text="Prueba cambiando el filtro o limpiando el buscador.",
                font=FUENTE_CUERPO,
                fg=COLORES["texto_secundario"],
                bg=COLORES["superficie"],
                wraplength=250,
            ).pack()
            return

        color_estado = elegido.estado.color_hex()
        banner = tk.Frame(self.__panel_detalle, bg=color_estado, padx=14, pady=12)
        banner.pack(fill="x", pady=(0, 14))

        tk.Label(
            banner,
            text=elegido.nombre,
            font=FUENTE_SUBTITULO,
            fg="#FFFFFF",
            bg=color_estado,
            wraplength=250,
            justify="left",
        ).pack(anchor="w")
        tk.Label(
            banner,
            text=f"{elegido.estado.nombre().upper()} · {elegido.tipo_permitido}",
            font=FUENTE_PEQUENA,
            fg="#FFFFFF",
            bg=color_estado,
        ).pack(anchor="w", pady=(2, 0))

        # Caja grande de cupos disponibles
        caja = tk.Frame(self.__panel_detalle, bg=COLORES["superficie_suave"], padx=14, pady=12)
        caja.pack(fill="x", pady=(0, 12))
        tk.Label(
            caja,
            text=str(elegido.disponibles),
            font=("Segoe UI", 30, "bold"),
            fg=elegido.estado.color_texto_hex(),
            bg=COLORES["superficie_suave"],
        ).pack(side="right")
        tk.Label(
            caja,
            text=f"CUPOS DISPONIBLES\n(de {elegido.aforo_maximo} totales)",
            font=FUENTE_CUERPO_BOLD,
            fg=COLORES["navy"],
            bg=COLORES["superficie_suave"],
            justify="left",
        ).pack(side="left")

        detalles = [
            ("Bloque cercano:", elegido.bloque_cercano),
            ("Tiempo a pie:", f"{elegido.minutos_a_pie} min aprox."),
            ("Estado:", elegido.estado.mensaje()),
            ("Actualizado:", elegido.ultima_actualizacion),
        ]
        for k, v in detalles:
            fila = tk.Frame(self.__panel_detalle, bg=COLORES["superficie"])
            fila.pack(fill="x", pady=3)
            tk.Label(
                fila, text=k, font=FUENTE_CUERPO_BOLD, fg=COLORES["navy"], bg=COLORES["superficie"]
            ).pack(anchor="w")
            tk.Label(
                fila,
                text=v,
                font=FUENTE_CUERPO,
                fg=COLORES["texto_secundario"],
                bg=COLORES["superficie"],
                wraplength=260,
                justify="left",
            ).pack(anchor="w")

        # Verificación polimórfica de compatibilidad con el vehículo activo
        compatible = self.__vehiculo.es_compatible_con(elegido.tipo_permitido)
        bg_comp = "#DCFCE7" if compatible else "#FEE2E2"
        fg_comp = "#166534" if compatible else "#991B1B"
        txt_comp = (
            f"✓ Apto para tu {self.__vehiculo.tipo_vehiculo()} ({self.__vehiculo.placa})"
            if compatible
            else f"✕ No apto para {self.__vehiculo.tipo_vehiculo()} ({self.__vehiculo.placa})"
        )
        tk.Label(
            self.__panel_detalle,
            text=txt_comp,
            font=FUENTE_CUERPO_BOLD,
            bg=bg_comp,
            fg=fg_comp,
            padx=10,
            pady=8,
            wraplength=255,
        ).pack(fill="x", pady=(14, 0))

"""Módulo del parqueadero universitario (Contexto de State + Sujeto de Observer)."""

from __future__ import annotations

from datetime import datetime

from patrones.observer import ObservadorParqueadero
from patrones.state import EstadoSemaforo


class Parqueadero:
    """Representa un lote de parqueo del campus UTP con estado semáforo y observadores."""

    TIPOS_VALIDOS = ("CARROS", "MOTOS", "MIXTO")

    def __init__(
        self,
        parqueadero_id: str,
        nombre: str,
        bloque_cercano: str,
        tipo_permitido: str,
        aforo_maximo: int,
        ocupados: int = 0,
        en_mantenimiento: bool = False,
        minutos_a_pie: int = 3,
        pos_mapa: tuple[float, float] = (0.5, 0.5),
        ultima_actualizacion: str | None = None,
    ) -> None:
        tipo_norm = tipo_permitido.strip().upper()
        if tipo_norm not in self.TIPOS_VALIDOS:
            raise ValueError(f"Tipo permitido inválido: {tipo_permitido}")
        if aforo_maximo <= 0:
            raise ValueError("El aforo máximo debe ser mayor que cero.")
        if not (0 <= ocupados <= aforo_maximo):
            raise ValueError("Los cupos ocupados deben estar entre 0 y el aforo máximo.")

        self.__id = parqueadero_id.strip()
        self.__nombre = nombre.strip()
        self.__bloque_cercano = bloque_cercano.strip()
        self.__tipo_permitido = tipo_norm
        self.__aforo_maximo = int(aforo_maximo)
        self.__ocupados = int(ocupados)
        self.__en_mantenimiento = bool(en_mantenimiento)
        self.__minutos_a_pie = max(1, int(minutos_a_pie))
        self.__pos_mapa = (float(pos_mapa[0]), float(pos_mapa[1]))
        self.__ultima_actualizacion = (
            ultima_actualizacion or datetime.now().strftime("%H:%M:%S")
        )
        self.__observadores: list[ObservadorParqueadero] = []
        self.__estado: EstadoSemaforo = EstadoSemaforo.resolver_estado(
            self.disponibles, self.__en_mantenimiento
        )

    @property
    def id(self) -> str:
        return self.__id

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def bloque_cercano(self) -> str:
        return self.__bloque_cercano

    @property
    def tipo_permitido(self) -> str:
        return self.__tipo_permitido

    @property
    def aforo_maximo(self) -> int:
        return self.__aforo_maximo

    @property
    def ocupados(self) -> int:
        return self.__ocupados

    @property
    def disponibles(self) -> int:
        return self.__aforo_maximo - self.__ocupados

    @property
    def en_mantenimiento(self) -> bool:
        return self.__en_mantenimiento

    @property
    def minutos_a_pie(self) -> int:
        return self.__minutos_a_pie

    @property
    def pos_mapa(self) -> tuple[float, float]:
        return self.__pos_mapa

    @property
    def ultima_actualizacion(self) -> str:
        return self.__ultima_actualizacion

    @property
    def estado(self) -> EstadoSemaforo:
        return self.__estado

    @property
    def porcentaje_ocupacion(self) -> float:
        return (self.__ocupados / self.__aforo_maximo) * 100.0

    # --- Patrón Observer ---
    def suscribir(self, observador: ObservadorParqueadero) -> None:
        if observador not in self.__observadores:
            self.__observadores.append(observador)

    def desuscribir(self, observador: ObservadorParqueadero) -> None:
        if observador in self.__observadores:
            self.__observadores.remove(observador)

    def _notificar(self, evento: str) -> None:
        for obs in list(self.__observadores):
            obs.actualizar(self, evento)

    # --- Operaciones encapsuladas con validación y transición de State ---
    def registrar_ingreso(self, cantidad: int = 1) -> None:
        """Descuenta cupos disponibles cuando ingresan uno o más vehículos."""
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad de ingreso debe ser un entero positivo.")
        if self.__en_mantenimiento or not self.__estado.permite_ingreso():
            raise ValueError(
                f"{self.__nombre} no admite ingresos ({self.__estado.mensaje()})."
            )
        if cantidad > self.disponibles:
            raise ValueError(
                f"No hay suficientes cupos en {self.__nombre} "
                f"(disponibles: {self.disponibles}, solicitados: {cantidad})."
            )
        self.__ocupados += cantidad
        self.__actualizar_estado_y_notificar(f"Ingreso +{cantidad}")

    def registrar_salida(self, cantidad: int = 1) -> None:
        """Libera cupos cuando salen uno o más vehículos."""
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad de salida debe ser un entero positivo.")
        if cantidad > self.__ocupados:
            raise ValueError(
                f"No pueden salir {cantidad} vehículos de {self.__nombre} "
                f"(solo hay {self.__ocupados} ocupados)."
            )
        self.__ocupados -= cantidad
        self.__actualizar_estado_y_notificar(f"Salida -{cantidad}")

    def fijar_disponibles(self, disponibles: int) -> None:
        """Ajuste directo desde portería para calibrar el aforo en segundos."""
        if not isinstance(disponibles, int) or not (0 <= disponibles <= self.__aforo_maximo):
            raise ValueError(
                f"Los cupos disponibles deben estar entre 0 y {self.__aforo_maximo}."
            )
        self.__ocupados = self.__aforo_maximo - disponibles
        self.__actualizar_estado_y_notificar(f"Ajuste directo ({disponibles} disp.)")

    def cambiar_mantenimiento(self, activo: bool) -> None:
        """Activa o desactiva el modo mantenimiento del parqueadero."""
        self.__en_mantenimiento = bool(activo)
        etiqueta = "Mantenimiento activado" if self.__en_mantenimiento else "Reapertura"
        self.__actualizar_estado_y_notificar(etiqueta)

    def __actualizar_estado_y_notificar(self, evento: str) -> None:
        self.__ultima_actualizacion = datetime.now().strftime("%H:%M:%S")
        estado_anterior = self.__estado.nombre()
        self.__estado = EstadoSemaforo.resolver_estado(
            self.disponibles, self.__en_mantenimiento
        )
        if self.__estado.nombre() != estado_anterior:
            evento = f"{evento} -> Estado: {self.__estado.nombre()}"
        self._notificar(evento)

    def a_dict(self) -> dict:
        return {
            "id": self.__id,
            "nombre": self.__nombre,
            "bloque_cercano": self.__bloque_cercano,
            "tipo_permitido": self.__tipo_permitido,
            "aforo_maximo": self.__aforo_maximo,
            "ocupados": self.__ocupados,
            "en_mantenimiento": self.__en_mantenimiento,
            "minutos_a_pie": self.__minutos_a_pie,
            "pos_mapa": list(self.__pos_mapa),
            "ultima_actualizacion": self.__ultima_actualizacion,
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> Parqueadero:
        pos = datos.get("pos_mapa", [0.5, 0.5])
        return cls(
            parqueadero_id=datos["id"],
            nombre=datos["nombre"],
            bloque_cercano=datos["bloque_cercano"],
            tipo_permitido=datos["tipo_permitido"],
            aforo_maximo=datos["aforo_maximo"],
            ocupados=datos.get("ocupados", 0),
            en_mantenimiento=datos.get("en_mantenimiento", False),
            minutos_a_pie=datos.get("minutos_a_pie", 3),
            pos_mapa=(pos[0], pos[1]),
            ultima_actualizacion=datos.get("ultima_actualizacion"),
        )

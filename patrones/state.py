"""Patrón State para el semáforo de disponibilidad de cada parqueadero UTPark."""

from __future__ import annotations

from abc import ABC, abstractmethod


class EstadoSemaforo(ABC):
    """Clase base abstracta para los estados del semáforo de ocupación."""

    @abstractmethod
    def nombre(self) -> str:
        """Nombre corto del estado."""

    @abstractmethod
    def color_hex(self) -> str:
        """Color principal de fondo/pin según la identidad UTPark."""

    @abstractmethod
    def color_texto_hex(self) -> str:
        """Color de texto contrastante sobre el fondo del estado."""

    @abstractmethod
    def mensaje(self) -> str:
        """Mensaje descriptivo mostrado al estudiante y al guarda."""

    @abstractmethod
    def permite_ingreso(self) -> bool:
        """Indica si el parqueadero admite nuevos vehículos en este estado."""

    def es_critico(self) -> bool:
        """Indica si el estado debe disparar una alerta de ocupación crítica o cierre."""
        return False

    @staticmethod
    def resolver_estado(disponibles: int, en_mantenimiento: bool) -> EstadoSemaforo:
        """Evalúa las reglas de transición del semáforo y retorna el estado correspondiente."""
        if en_mantenimiento:
            return EstadoMantenimiento()
        if disponibles <= 0:
            return EstadoLleno()
        if disponibles <= 2:
            return EstadoRojo()
        if disponibles <= 10:
            return EstadoAmarillo()
        return EstadoVerde()


class EstadoVerde(EstadoSemaforo):
    """Más de 10 cupos disponibles."""

    def nombre(self) -> str:
        return "Disponible"

    def color_hex(self) -> str:
        return "#46B11B"

    def color_texto_hex(self) -> str:
        return "#13A409"

    def mensaje(self) -> str:
        return "Cupos amplios disponibles"

    def permite_ingreso(self) -> bool:
        return True


class EstadoAmarillo(EstadoSemaforo):
    """Entre 3 y 10 cupos disponibles."""

    def nombre(self) -> str:
        return "Moderado"

    def color_hex(self) -> str:
        return "#E3A70E"

    def color_texto_hex(self) -> str:
        return "#B57B00"

    def mensaje(self) -> str:
        return "Ocupación media — dirígete pronto"

    def permite_ingreso(self) -> bool:
        return True


class EstadoRojo(EstadoSemaforo):
    """Entre 1 y 2 cupos disponibles."""

    def nombre(self) -> str:
        return "Crítico"

    def color_hex(self) -> str:
        return "#CE1C24"

    def color_texto_hex(self) -> str:
        return "#CE1C24"

    def mensaje(self) -> str:
        return "Últimos cupos disponibles"

    def permite_ingreso(self) -> bool:
        return True

    def es_critico(self) -> bool:
        return True


class EstadoLleno(EstadoSemaforo):
    """0 cupos disponibles."""

    def nombre(self) -> str:
        return "Lleno"

    def color_hex(self) -> str:
        return "#07162A"

    def color_texto_hex(self) -> str:
        return "#07162A"

    def mensaje(self) -> str:
        return "Sin cupos disponibles"

    def permite_ingreso(self) -> bool:
        return False

    def es_critico(self) -> bool:
        return True


class EstadoMantenimiento(EstadoSemaforo):
    """Parqueadero cerrado temporalmente por mantenimiento o evento institucional."""

    def nombre(self) -> str:
        return "Mantenimiento"

    def color_hex(self) -> str:
        return "#64748B"

    def color_texto_hex(self) -> str:
        return "#475569"

    def mensaje(self) -> str:
        return "Cerrado temporalmente"

    def permite_ingreso(self) -> bool:
        return False

    def es_critico(self) -> bool:
        return True

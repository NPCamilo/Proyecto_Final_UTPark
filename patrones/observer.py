"""Patrón Observer para actualización en tiempo real de las vistas UTPark."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modelos.parqueadero import Parqueadero


class ObservadorParqueadero(ABC):
    """Interfaz que deben implementar las vistas y servicios que reaccionan a cambios en parqueaderos."""

    @abstractmethod
    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        """Recibe notificación cuando cambia la disponibilidad o el estado de un parqueadero."""

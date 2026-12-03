"""Registro de movimientos y alertas operativas de UTPark."""

from __future__ import annotations

from datetime import datetime


class RegistroMovimiento:
    """Representa un evento histórico de ingreso, salida o ajuste en portería."""

    def __init__(
        self,
        parqueadero_id: str,
        parqueadero_nombre: str,
        accion: str,
        delta: int,
        disponibles_post: int,
        estado_post: str,
        responsable: str,
        timestamp: str | None = None,
    ) -> None:
        self.__parqueadero_id = parqueadero_id
        self.__parqueadero_nombre = parqueadero_nombre
        self.__accion = accion
        self.__delta = int(delta)
        self.__disponibles_post = int(disponibles_post)
        self.__estado_post = estado_post
        self.__responsable = responsable
        self.__timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def parqueadero_id(self) -> str:
        return self.__parqueadero_id

    @property
    def parqueadero_nombre(self) -> str:
        return self.__parqueadero_nombre

    @property
    def accion(self) -> str:
        return self.__accion

    @property
    def delta(self) -> int:
        return self.__delta

    @property
    def disponibles_post(self) -> int:
        return self.__disponibles_post

    @property
    def estado_post(self) -> str:
        return self.__estado_post

    @property
    def responsable(self) -> str:
        return self.__responsable

    @property
    def timestamp(self) -> str:
        return self.__timestamp

    def a_dict(self) -> dict:
        return {
            "timestamp": self.__timestamp,
            "parqueadero_id": self.__parqueadero_id,
            "parqueadero_nombre": self.__parqueadero_nombre,
            "accion": self.__accion,
            "delta": self.__delta,
            "disponibles_post": self.__disponibles_post,
            "estado_post": self.__estado_post,
            "responsable": self.__responsable,
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> RegistroMovimiento:
        return cls(
            parqueadero_id=datos["parqueadero_id"],
            parqueadero_nombre=datos.get("parqueadero_nombre", datos["parqueadero_id"]),
            accion=datos["accion"],
            delta=datos["delta"],
            disponibles_post=datos["disponibles_post"],
            estado_post=datos.get("estado_post", ""),
            responsable=datos.get("responsable", "Portería"),
            timestamp=datos.get("timestamp"),
        )

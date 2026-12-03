"""Módulo de usuarios institucionales para UTPark."""

from __future__ import annotations

from abc import ABC, abstractmethod

from modelos.vehiculo import Vehiculo


class UsuarioUTP(ABC):
    """Clase base abstracta para los actores del sistema UTPark."""

    def __init__(self, nombre: str, correo: str) -> None:
        self.__nombre = ""
        self.__correo = ""
        self.nombre = nombre
        self.correo = correo

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        texto = valor.strip()
        if len(texto) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres.")
        self.__nombre = texto

    @property
    def correo(self) -> str:
        return self.__correo

    @correo.setter
    def correo(self, valor: str) -> None:
        correo_limpio = valor.strip().lower()
        if "@" not in correo_limpio or not correo_limpio.endswith("@utp.edu.co"):
            raise ValueError("Debe ingresar un correo institucional válido (@utp.edu.co).")
        if len(correo_limpio.split("@")[0]) < 2:
            raise ValueError("El usuario del correo institucional es demasiado corto.")
        self.__correo = correo_limpio

    @abstractmethod
    def rol(self) -> str:
        """Retorna el nombre del rol del usuario."""

    @abstractmethod
    def puede_modificar_cupos(self) -> bool:
        """Define polimórficamente si el usuario puede operar la consola de portería."""

    @abstractmethod
    def a_dict(self) -> dict:
        """Serializa el usuario a diccionario JSON."""

    @classmethod
    def desde_dict(cls, datos: dict) -> UsuarioUTP:
        """Reconstruye un usuario concreto desde un diccionario JSON."""
        tipo = datos.get("tipo", "")
        if tipo == "ConductorUTP":
            return ConductorUTP.desde_dict(datos)
        if tipo == "GuardaPorteria":
            return GuardaPorteria.desde_dict(datos)
        raise ValueError(f"Tipo de usuario desconocido: {tipo}")


class ConductorUTP(UsuarioUTP):
    """Estudiante, docente o administrativo que consulta parqueaderos y registra sus vehículos."""

    def __init__(
        self,
        nombre: str,
        correo: str,
        vehiculos: list[Vehiculo] | None = None,
    ) -> None:
        super().__init__(nombre, correo)
        self.__vehiculos: list[Vehiculo] = list(vehiculos) if vehiculos else []

    @property
    def vehiculos(self) -> tuple[Vehiculo, ...]:
        """Retorna una tupla inmutable para proteger la lista interna (encapsulamiento)."""
        return tuple(self.__vehiculos)

    def agregar_vehiculo(self, vehiculo: Vehiculo) -> None:
        """Agrega o actualiza un vehículo validando que la placa no se duplique."""
        if any(v.placa == vehiculo.placa for v in self.__vehiculos):
            raise ValueError(f"La placa {vehiculo.placa} ya está registrada en tu perfil.")
        self.__vehiculos.append(vehiculo)

    def obtener_vehiculo(self, placa: str) -> Vehiculo | None:
        """Busca un vehículo por placa dentro del perfil del conductor."""
        placa_norm = placa.strip().upper()
        for v in self.__vehiculos:
            if v.placa == placa_norm:
                return v
        return None

    def rol(self) -> str:
        return "Conductor"

    def puede_modificar_cupos(self) -> bool:
        return False

    def a_dict(self) -> dict:
        return {
            "tipo": "ConductorUTP",
            "nombre": self.nombre,
            "correo": self.correo,
            "vehiculos": [v.a_dict() for v in self.__vehiculos],
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> ConductorUTP:
        vehiculos = [Vehiculo.desde_dict(v) for v in datos.get("vehiculos", [])]
        return cls(datos["nombre"], datos["correo"], vehiculos)


class GuardaPorteria(UsuarioUTP):
    """Operador de portería autorizado para ajustar cupos en tiempo real."""

    def __init__(self, nombre: str, correo: str, codigo_turno: str = "T1") -> None:
        super().__init__(nombre, correo)
        self.__codigo_turno = codigo_turno.strip() or "T1"

    @property
    def codigo_turno(self) -> str:
        return self.__codigo_turno

    def rol(self) -> str:
        return "Guarda de Portería"

    def puede_modificar_cupos(self) -> bool:
        return True

    def a_dict(self) -> dict:
        return {
            "tipo": "GuardaPorteria",
            "nombre": self.nombre,
            "correo": self.correo,
            "codigo_turno": self.__codigo_turno,
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> GuardaPorteria:
        return cls(datos["nombre"], datos["correo"], datos.get("codigo_turno", "T1"))

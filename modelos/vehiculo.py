"""Módulo de vehículos para UTPark (Herencia, Encapsulamiento y Polimorfismo)."""

from __future__ import annotations

from abc import ABC, abstractmethod
import re


class Vehiculo(ABC):
    """Clase base abstracta que representa un vehículo en el campus UTP."""

    def __init__(self, placa: str, modelo: str, color: str) -> None:
        self.__placa = ""
        self.__modelo = ""
        self.__color = ""
        self.placa = placa
        self.modelo = modelo
        self.color = color

    @property
    def placa(self) -> str:
        """Retorna la placa normalizada en mayúsculas."""
        return self.__placa

    @placa.setter
    def placa(self, valor: str) -> None:
        placa_limpia = valor.strip().upper().replace("-", "").replace(" ", "")
        if not self.validar_placa(placa_limpia):
            raise ValueError(
                f"Placa inválida para {self.tipo_vehiculo()}: '{valor}'. "
                f"Formato esperado: {self.formato_esperado()}."
            )
        self.__placa = placa_limpia

    @property
    def modelo(self) -> str:
        """Retorna el modelo del vehículo."""
        return self.__modelo

    @modelo.setter
    def modelo(self, valor: str) -> None:
        texto = valor.strip()
        if not texto:
            raise ValueError("El modelo del vehículo no puede estar vacío.")
        self.__modelo = texto

    @property
    def color(self) -> str:
        """Retorna el color del vehículo."""
        return self.__color

    @color.setter
    def color(self, valor: str) -> None:
        texto = valor.strip()
        if not texto:
            raise ValueError("El color del vehículo no puede estar vacío.")
        self.__color = texto

    @abstractmethod
    def tipo_vehiculo(self) -> str:
        """Retorna el tipo legible del vehículo."""

    @abstractmethod
    def formato_esperado(self) -> str:
        """Retorna un ejemplo del formato de placa válido."""

    @abstractmethod
    def validar_placa(self, placa: str) -> bool:
        """Valida de forma polimórfica el formato de placa según el tipo de vehículo."""

    @abstractmethod
    def es_compatible_con(self, tipo_parqueadero: str) -> bool:
        """Indica si el vehículo puede ingresar a un parqueadero ('CARROS', 'MOTOS', 'MIXTO')."""

    def a_dict(self) -> dict:
        """Serializa el vehículo a un diccionario listo para JSON."""
        return {
            "tipo": self.__class__.__name__,
            "placa": self.__placa,
            "modelo": self.__modelo,
            "color": self.__color,
        }

    @classmethod
    def desde_dict(cls, datos: dict) -> Vehiculo:
        """Reconstruye una instancia concreta de Vehiculo desde un diccionario JSON."""
        mapa = {
            "Automovil": Automovil,
            "Motocicleta": Motocicleta,
        }
        clase = mapa.get(datos.get("tipo", ""))
        if clase is None:
            raise ValueError(f"Tipo de vehículo desconocido: {datos.get('tipo')}")
        return clase(datos["placa"], datos["modelo"], datos["color"])

    def __str__(self) -> str:
        return f"{self.tipo_vehiculo()} [{self.__placa}] - {self.__modelo} ({self.__color})"


class Automovil(Vehiculo):
    """Vehículo tipo automóvil (formato estándar colombiano: 3 letras + 3 dígitos, ej. ABC123)."""

    PATRON_PLACA = re.compile(r"^[A-Z]{3}[0-9]{3}$")

    def tipo_vehiculo(self) -> str:
        return "Automóvil"

    def formato_esperado(self) -> str:
        return "ABC123"

    def validar_placa(self, placa: str) -> bool:
        return bool(self.PATRON_PLACA.match(placa))

    def es_compatible_con(self, tipo_parqueadero: str) -> bool:
        return tipo_parqueadero.strip().upper() in ("CARROS", "MIXTO")


class Motocicleta(Vehiculo):
    """Vehículo tipo motocicleta (formato estándar colombiano: 3 letras + 2 dígitos + 1 letra, ej. ABC12D)."""

    PATRON_PLACA = re.compile(r"^[A-Z]{3}[0-9]{2}[A-Z]$")

    def tipo_vehiculo(self) -> str:
        return "Motocicleta"

    def formato_esperado(self) -> str:
        return "ABC12D"

    def validar_placa(self, placa: str) -> bool:
        return bool(self.PATRON_PLACA.match(placa))

    def es_compatible_con(self, tipo_parqueadero: str) -> bool:
        return tipo_parqueadero.strip().upper() in ("MOTOS", "MIXTO")

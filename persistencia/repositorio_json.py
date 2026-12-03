"""Persistencia en archivos JSON para el sistema UTPark."""

from __future__ import annotations

import json
from pathlib import Path

from modelos.movimiento import RegistroMovimiento
from modelos.parqueadero import Parqueadero
from modelos.usuario import ConductorUTP, GuardaPorteria, UsuarioUTP
from modelos.vehiculo import Automovil, Motocicleta


class RepositorioJSON:
    """Gestiona la lectura y escritura de parqueaderos, usuarios y movimientos en JSON."""

    def __init__(self, ruta_datos: str | Path | None = None) -> None:
        base = Path(ruta_datos) if ruta_datos else Path(__file__).resolve().parent.parent / "data"
        self.__ruta_datos = base
        self.__ruta_datos.mkdir(parents=True, exist_ok=True)
        self.__archivo_parqueaderos = self.__ruta_datos / "parqueaderos.json"
        self.__archivo_usuarios = self.__ruta_datos / "usuarios.json"
        self.__archivo_movimientos = self.__ruta_datos / "movimientos.json"

    @property
    def ruta_datos(self) -> Path:
        return self.__ruta_datos

    def cargar_parqueaderos(self) -> list[Parqueadero]:
        if not self.__archivo_parqueaderos.exists():
            iniciales = self._parqueaderos_por_defecto()
            self.guardar_parqueaderos(iniciales)
            return iniciales
        datos = self._leer_json(self.__archivo_parqueaderos, default=[])
        if not datos:
            iniciales = self._parqueaderos_por_defecto()
            self.guardar_parqueaderos(iniciales)
            return iniciales
        return [Parqueadero.desde_dict(item) for item in datos]

    def guardar_parqueaderos(self, parqueaderos: list[Parqueadero]) -> None:
        self._escribir_json(
            self.__archivo_parqueaderos, [p.a_dict() for p in parqueaderos]
        )

    def cargar_usuarios(self) -> list[UsuarioUTP]:
        if not self.__archivo_usuarios.exists():
            iniciales = self._usuarios_por_defecto()
            self.guardar_usuarios(iniciales)
            return iniciales
        datos = self._leer_json(self.__archivo_usuarios, default=[])
        return [UsuarioUTP.desde_dict(item) for item in datos]

    def guardar_usuarios(self, usuarios: list[UsuarioUTP]) -> None:
        self._escribir_json(self.__archivo_usuarios, [u.a_dict() for u in usuarios])

    def cargar_movimientos(self) -> list[RegistroMovimiento]:
        if not self.__archivo_movimientos.exists():
            self._escribir_json(self.__archivo_movimientos, [])
            return []
        datos = self._leer_json(self.__archivo_movimientos, default=[])
        return [RegistroMovimiento.desde_dict(item) for item in datos]

    def guardar_movimientos(self, movimientos: list[RegistroMovimiento]) -> None:
        self._escribir_json(
            self.__archivo_movimientos, [m.a_dict() for m in movimientos]
        )

    def _leer_json(self, ruta: Path, default: list) -> list:
        try:
            with ruta.open("r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except (json.JSONDecodeError, OSError):
            return default

    def _escribir_json(self, ruta: Path, contenido: list[dict]) -> None:
        with ruta.open("w", encoding="utf-8") as archivo:
            json.dump(contenido, archivo, ensure_ascii=False, indent=2)

    @staticmethod
    def _parqueaderos_por_defecto() -> list[Parqueadero]:
        """Datos semilla fieles al campus UTP y los mockups de UTPark."""
        return [
            Parqueadero(
                parqueadero_id="P-ROA",
                nombre="Parqueadero ROA (Blq. 13)",
                bloque_cercano="Bloque 13 - Biblioteca Jorge Roa",
                tipo_permitido="CARROS",
                aforo_maximo=45,
                ocupados=30,
                minutos_a_pie=2,
                pos_mapa=(0.59, 0.44),
            ),
            Parqueadero(
                parqueadero_id="P-MEC",
                nombre="Parqueadero Mecánica (Blq. 4)",
                bloque_cercano="Bloque 4 - Ingeniería Mecánica",
                tipo_permitido="CARROS",
                aforo_maximo=32,
                ocupados=26,
                minutos_a_pie=4,
                pos_mapa=(0.56, 0.28),
            ),
            Parqueadero(
                parqueadero_id="P-ADM",
                nombre="Parqueadero Administrativo",
                bloque_cercano="Bloque 1 - Administrativo",
                tipo_permitido="MIXTO",
                aforo_maximo=28,
                ocupados=26,
                minutos_a_pie=1,
                pos_mapa=(0.44, 0.62),
            ),
            Parqueadero(
                parqueadero_id="P-BAR",
                nombre="Parqueadero Bellas Artes",
                bloque_cercano="Bloque 12 - Bellas Artes",
                tipo_permitido="MOTOS",
                aforo_maximo=40,
                ocupados=40,
                minutos_a_pie=3,
                pos_mapa=(0.73, 0.56),
            ),
            Parqueadero(
                parqueadero_id="P-CB",
                nombre="Parqueadero Ciencias Básicas",
                bloque_cercano="Bloque 2 - Ciencias Básicas",
                tipo_permitido="MOTOS",
                aforo_maximo=55,
                ocupados=37,
                minutos_a_pie=2,
                pos_mapa=(0.42, 0.49),
            ),
            Parqueadero(
                parqueadero_id="P-JUL",
                nombre="Parqueadero La Julita",
                bloque_cercano="Bloque 14 - Medicina y Salud",
                tipo_permitido="MIXTO",
                aforo_maximo=35,
                ocupados=26,
                minutos_a_pie=5,
                pos_mapa=(0.24, 0.78),
            ),
        ]

    @staticmethod
    def _usuarios_por_defecto() -> list[UsuarioUTP]:
        return [
            ConductorUTP(
                nombre="Estudiante Demo UTP",
                correo="estudiante@utp.edu.co",
                vehiculos=[
                    Automovil("UTP456", "Chevrolet Spark GT", "Azul"),
                    Motocicleta("UTP78D", "Yamaha FZ 150", "Negro"),
                ],
            ),
            GuardaPorteria(
                nombre="Guarda Portería Principal",
                correo="porteria@utp.edu.co",
                codigo_turno="T1-MAÑANA",
            ),
        ]

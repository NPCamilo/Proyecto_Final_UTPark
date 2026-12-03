"""Servicio coordinador (Fachada) de la lógica de negocio de UTPark."""

from __future__ import annotations

from datetime import datetime

from modelos.movimiento import RegistroMovimiento
from modelos.parqueadero import Parqueadero
from modelos.usuario import ConductorUTP, GuardaPorteria, UsuarioUTP
from modelos.vehiculo import Vehiculo
from patrones.observer import ObservadorParqueadero
from persistencia.repositorio_json import RepositorioJSON


class GestorUTPark(ObservadorParqueadero):
    """Coordina parqueaderos, usuarios, movimientos, observadores y persistencia JSON."""

    def __init__(self, repositorio: RepositorioJSON | None = None) -> None:
        self.__repositorio = repositorio or RepositorioJSON()
        self.__parqueaderos: dict[str, Parqueadero] = {}
        self.__usuarios: dict[str, UsuarioUTP] = {}
        self.__movimientos: list[RegistroMovimiento] = []
        self.__alertas: list[str] = []
        self.__observadores_externos: list[ObservadorParqueadero] = []
        self.cargar_datos()

    def cargar_datos(self) -> None:
        """Carga o recarga el estado completo desde los archivos JSON."""
        parqueaderos = self.__repositorio.cargar_parqueaderos()
        self.__parqueaderos = {p.id: p for p in parqueaderos}
        for p in self.__parqueaderos.values():
            p.suscribir(self)
            for obs in self.__observadores_externos:
                p.suscribir(obs)

        usuarios = self.__repositorio.cargar_usuarios()
        self.__usuarios = {u.correo: u for u in usuarios}
        self.__movimientos = self.__repositorio.cargar_movimientos()

    def suscribir_global(self, observador: ObservadorParqueadero) -> None:
        """Suscribe una vista o componente a todos los parqueaderos del campus."""
        if observador not in self.__observadores_externos:
            self.__observadores_externos.append(observador)
        for p in self.__parqueaderos.values():
            p.suscribir(observador)

    def desuscribir_global(self, observador: ObservadorParqueadero) -> None:
        if observador in self.__observadores_externos:
            self.__observadores_externos.remove(observador)
        for p in self.__parqueaderos.values():
            p.desuscribir(observador)

    def actualizar(self, parqueadero: Parqueadero, evento: str) -> None:
        """Implementación de Observer: registra alertas críticas cuando cambia un lote."""
        if parqueadero.estado.es_critico():
            hora = datetime.now().strftime("%H:%M:%S")
            alerta = (
                f"[{hora}] {parqueadero.nombre}: {parqueadero.estado.nombre().upper()} "
                f"({parqueadero.disponibles} cupos) — {parqueadero.estado.mensaje()}"
            )
            self.__alertas.insert(0, alerta)
            self.__alertas = self.__alertas[:50]

    @property
    def parqueaderos(self) -> list[Parqueadero]:
        return list(self.__parqueaderos.values())

    @property
    def movimientos(self) -> list[RegistroMovimiento]:
        return list(reversed(self.__movimientos))

    @property
    def alertas(self) -> list[str]:
        return list(self.__alertas)

    @property
    def total_cupos_disponibles(self) -> int:
        return sum(p.disponibles for p in self.__parqueaderos.values() if not p.en_mantenimiento)

    @property
    def total_aforo(self) -> int:
        return sum(p.aforo_maximo for p in self.__parqueaderos.values())

    def obtener_parqueadero(self, parqueadero_id: str) -> Parqueadero:
        if parqueadero_id not in self.__parqueaderos:
            raise KeyError(f"No existe el parqueadero '{parqueadero_id}'.")
        return self.__parqueaderos[parqueadero_id]

    def obtener_conductores(self) -> list[ConductorUTP]:
        return [u for u in self.__usuarios.values() if isinstance(u, ConductorUTP)]

    def obtener_guarda_activo(self) -> GuardaPorteria:
        for u in self.__usuarios.values():
            if isinstance(u, GuardaPorteria):
                return u
        guarda = GuardaPorteria("Guarda Portería", "porteria@utp.edu.co")
        self.__usuarios[guarda.correo] = guarda
        self.__repositorio.guardar_usuarios(list(self.__usuarios.values()))
        return guarda

    def autenticar_o_registrar_conductor(
        self, nombre: str, correo: str, vehiculo: Vehiculo | None = None
    ) -> ConductorUTP:
        """Inicia sesión o registra un conductor UTP y persiste su vehículo en JSON."""
        correo_norm = correo.strip().lower()
        existente = self.__usuarios.get(correo_norm)
        if existente is not None:
            if not isinstance(existente, ConductorUTP):
                raise ValueError("El correo pertenece a una cuenta de portería.")
            existente.nombre = nombre
            if vehiculo is not None and existente.obtener_vehiculo(vehiculo.placa) is None:
                existente.agregar_vehiculo(vehiculo)
            self.__repositorio.guardar_usuarios(list(self.__usuarios.values()))
            return existente

        nuevo = ConductorUTP(nombre=nombre, correo=correo_norm)
        if vehiculo is not None:
            nuevo.agregar_vehiculo(vehiculo)
        self.__usuarios[nuevo.correo] = nuevo
        self.__repositorio.guardar_usuarios(list(self.__usuarios.values()))
        return nuevo

    def filtrar_parqueaderos(
        self,
        filtro: str = "Todos",
        texto_busqueda: str = "",
        vehiculo_activo: Vehiculo | None = None,
    ) -> list[Parqueadero]:
        """Filtra parqueaderos por categoría, texto de bloque/nombre y compatibilidad polimórfica."""
        resultado = list(self.__parqueaderos.values())
        filtro_norm = filtro.strip().lower()

        if filtro_norm == "carros":
            resultado = [p for p in resultado if p.tipo_permitido in ("CARROS", "MIXTO")]
        elif filtro_norm == "motos":
            resultado = [p for p in resultado if p.tipo_permitido in ("MOTOS", "MIXTO")]
        elif filtro_norm == "con cupos":
            resultado = [p for p in resultado if p.disponibles > 0 and not p.en_mantenimiento]
        elif filtro_norm == "mi vehículo" and vehiculo_activo is not None:
            resultado = [
                p for p in resultado if vehiculo_activo.es_compatible_con(p.tipo_permitido)
            ]

        termino = texto_busqueda.strip().lower()
        if termino:
            resultado = [
                p
                for p in resultado
                if termino in p.nombre.lower() or termino in p.bloque_cercano.lower()
            ]

        return sorted(resultado, key=lambda p: (-p.disponibles, p.minutos_a_pie))

    def operar_porteria(
        self, parqueadero_id: str, delta: int, guarda: GuardaPorteria
    ) -> Parqueadero:
        """Registra ingresos (delta < 0 en disponibles, es decir entran vehículos) o salidas."""
        if not guarda.puede_modificar_cupos():
            raise PermissionError("El usuario no tiene permisos de portería.")
        parqueadero = self.obtener_parqueadero(parqueadero_id)
        if delta > 0:
            parqueadero.registrar_ingreso(delta)
            accion = f"Ingreso (+{delta} veh.)"
        elif delta < 0:
            parqueadero.registrar_salida(abs(delta))
            accion = f"Salida ({delta} veh.)"
        else:
            raise ValueError("El cambio debe ser distinto de cero.")

        self._registrar_movimiento(parqueadero, accion, delta, guarda.nombre)
        return parqueadero

    def fijar_cupos_porteria(
        self, parqueadero_id: str, disponibles: int, guarda: GuardaPorteria
    ) -> Parqueadero:
        if not guarda.puede_modificar_cupos():
            raise PermissionError("El usuario no tiene permisos de portería.")
        parqueadero = self.obtener_parqueadero(parqueadero_id)
        antes = parqueadero.disponibles
        parqueadero.fijar_disponibles(disponibles)
        self._registrar_movimiento(
            parqueadero,
            f"Ajuste directo ({disponibles} disp.)",
            antes - disponibles,
            guarda.nombre,
        )
        return parqueadero

    def cambiar_mantenimiento_porteria(
        self, parqueadero_id: str, activo: bool, guarda: GuardaPorteria
    ) -> Parqueadero:
        if not guarda.puede_modificar_cupos():
            raise PermissionError("El usuario no tiene permisos de portería.")
        parqueadero = self.obtener_parqueadero(parqueadero_id)
        parqueadero.cambiar_mantenimiento(activo)
        accion = "Mantenimiento ON" if activo else "Mantenimiento OFF"
        self._registrar_movimiento(parqueadero, accion, 0, guarda.nombre)
        return parqueadero

    def _registrar_movimiento(
        self, parqueadero: Parqueadero, accion: str, delta: int, responsable: str
    ) -> None:
        mov = RegistroMovimiento(
            parqueadero_id=parqueadero.id,
            parqueadero_nombre=parqueadero.nombre,
            accion=accion,
            delta=delta,
            disponibles_post=parqueadero.disponibles,
            estado_post=parqueadero.estado.nombre(),
            responsable=responsable,
        )
        self.__movimientos.append(mov)
        self.__repositorio.guardar_parqueaderos(list(self.__parqueaderos.values()))
        self.__repositorio.guardar_movimientos(self.__movimientos)

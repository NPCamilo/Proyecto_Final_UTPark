# Etapa 2 — Casos de Uso, Tarjetas CRC y Diagrama de Clases (UTPark)

## 1. Casos de Uso

### CU-01: Iniciar sesión y configurar vehículo
* **Actor:** `ConductorUTP`
* **Precondición:** La aplicación UTPark Estudiante está abierta.
* **Flujo principal:**
  1. El conductor ingresa su correo institucional (`@utp.edu.co`) y su nombre (o selecciona un perfil guardado).
  2. Selecciona el tipo de vehículo (`Automovil` o `Motocicleta`) e ingresa placa, modelo y color.
  3. El sistema encapsula y valida el correo y el formato de la placa según el tipo de vehículo.
  4. El sistema guarda el perfil en JSON y abre el Mapa Semáforo.
* **Flujo alternativo:** Si el correo no termina en `@utp.edu.co` o la placa no cumple el formato del vehículo, el sistema muestra el error sin avanzar.

### CU-02: Consultar mapa semáforo del campus
* **Actor:** `ConductorUTP`
* **Precondición:** El conductor ha iniciado sesión.
* **Flujo principal:**
  1. El sistema muestra el mapa del campus UTP con los pines de cada parqueadero coloreados según su `EstadoSemaforo` (`Verde >10`, `Amarillo 3-10`, `Rojo 1-2`, `Oscuro 0`, `Gris Mantenimiento`).
  2. El conductor selecciona un pin en el mapa.
  3. El sistema muestra la ficha de detalle: nombre, tipo permitido, cupos disponibles, estado y tiempo estimado a pie.

### CU-03: Filtrar parqueaderos y buscar por bloque
* **Actor:** `ConductorUTP`
* **Precondición:** Existen parqueaderos cargados desde `RepositorioJSON`.
* **Flujo principal:**
  1. El conductor aplica un filtro (`Todos`, `Carros`, `Motos`, `Con cupos`) o escribe un bloque destino (ej. `Bloque 13`).
  2. `GestorUTPark` consulta los parqueaderos compatibles y calcula la distancia/tiempo estimado al bloque.
  3. La vista muestra las tarjetas ordenadas con su color semáforo actualizado.

### CU-04: Actualizar ocupación desde Portería
* **Actor:** `GuardaPorteria`
* **Precondición:** La consola UTPark Portería está abierta y hay un parqueadero seleccionado.
* **Flujo principal:**
  1. El guarda presiona un botón de bloque (`-1`, `-3`, `-5`, `+1`, `+3`, `+5`), ingresa un ajuste directo de cupos disponibles o activa/desactiva mantenimiento.
  2. `Parqueadero` valida la operación (encapsulamiento), actualiza `ocupados` y evalúa la transición de `EstadoSemaforo` (**Patrón State**).
  3. `Parqueadero` notifica a todos los observadores suscritos (**Patrón Observer**), actualizando el mapa, las tarjetas y generando alerta si entró en estado crítico/lleno.
  4. `GestorUTPark` registra el `RegistroMovimiento` y persiste en JSON.
* **Flujo alternativo:** Si se intenta ingresar más vehículos que los cupos disponibles o sacar más de los ocupados, se lanza un error controlado sin alterar el estado.

### CU-05: Consultar alertas e historial de movimientos
* **Actores:** `ConductorUTP`, `GuardaPorteria`
* **Precondición:** Se han registrado cambios de ocupación o estado.
* **Flujo principal:**
  1. El usuario abre la vista de Alertas / Historial.
  2. El sistema muestra las alertas en vivo generadas por el observador y la bitácora histórica cargada desde JSON.

---

## 2. Tarjetas CRC

| Clase: `Vehiculo` *(ABC)* | Subclases: `Automovil`, `Motocicleta` |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Encapsular y validar `placa`, `modelo` y `color`. | • `ConductorUTP` |
| • Validar el formato de placa de forma polimórfica (`validar_placa()`). | • `Parqueadero` |
| • Indicar polimórficamente si es compatible con un parqueadero (`es_compatible_con(tipo_lote)`). | |

| Clase: `UsuarioUTP` *(ABC)* | Subclases: `ConductorUTP`, `GuardaPorteria` |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Encapsular `nombre`, `correo` y rol del usuario. | • `Vehiculo` |
| • Validar credenciales institucionales (`@utp.edu.co` para conductores). | • `GestorUTPark` |
| • Definir permisos de forma polimórfica (`puede_modificar_cupos()`). | |

| Clase: `Parqueadero` *(Contexto State + Sujeto Observer)* | |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Encapsular `id`, `nombre`, `bloque_cercano`, `tipo_permitido`, `aforo_maximo` y `ocupados`. | • `EstadoSemaforo` |
| • Registrar ingresos, salidas, ajuste directo y mantenimiento validando invariantes (`0 <= ocupados <= aforo_maximo`). | • `ObservadorParqueadero` |
| • Delegar color, etiqueta y permiso de ingreso a su `EstadoSemaforo` actual y actualizar transiciones. | • `Vehiculo` |
| • Mantener lista de observadores y notificarles cada cambio. | |

| Clase: `EstadoSemaforo` *(ABC — Patrón State)* | Subclases: `EstadoVerde`, `EstadoAmarillo`, `EstadoRojo`, `EstadoLleno`, `EstadoMantenimiento` |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Definir interfaz polimórfica: `nombre()`, `color_hex()`, `mensaje()`, `permite_ingreso()`. | • `Parqueadero` |
| • Calcular la transición automática según `disponibles` y bandera de mantenimiento. | |

| Clase: `ObservadorParqueadero` *(ABC — Patrón Observer)* | Implementadores: Vistas Tkinter, `GestorAlertas` |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Definir el contrato `actualizar(parqueadero, evento)` para reaccionar a cambios en tiempo real. | • `Parqueadero` |

| Clase: `RegistroMovimiento` | |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Representar un evento inmutable de ingreso, salida, ajuste o cambio de mantenimiento con `timestamp`, `parqueadero_id`, `delta`, `disponibles_resultantes` y `responsable`. | • `GestorUTPark` |
| • Serializarse y reconstruirse desde diccionario JSON. | |

| Clase: `RepositorioJSON` | |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Leer y escribir de forma segura los archivos `.json` (`parqueaderos.json`, `usuarios.json`, `movimientos.json`). | • `Parqueadero`, `UsuarioUTP`, `RegistroMovimiento` |
| • Cargar datos iniciales por defecto del campus UTP si no existen archivos previos. | |

| Clase: `GestorUTPark` *(Fachada / Controlador)* | |
| :--- | :--- |
| **Responsabilidades** | **Colaboradores** |
| • Coordinar los casos de uso entre la UI y los modelos sin mezclar lógica de negocio en Tkinter. | • `Parqueadero`, `UsuarioUTP`, `Vehiculo` |
| • Buscar/filtrar parqueaderos por vehículo o bloque y estimar tiempos a pie. | • `RepositorioJSON` |
| • Registrar movimientos y disparar la persistencia automática en JSON. | • `RegistroMovimiento` |

---

## 3. Diagrama de Clases (UML)

```mermaid
classDiagram
    class UsuarioUTP {
        <<abstract>>
        #_nombre: str
        #_correo: str
        +nombre() str
        +correo() str
        +puede_modificar_cupos()* bool
    }

    class ConductorUTP {
        -__vehiculos: list~Vehiculo~
        +agregar_vehiculo(v: Vehiculo)
        +vehiculos() tuple~Vehiculo~
        +puede_modificar_cupos() bool
    }

    class GuardaPorteria {
        -__codigo_turno: str
        +puede_modificar_cupos() bool
    }

    UsuarioUTP <|-- ConductorUTP
    UsuarioUTP <|-- GuardaPorteria

    class Vehiculo {
        <<abstract>>
        #_placa: str
        #_modelo: str
        #_color: str
        +placa() str
        +validar_placa()* bool
        +es_compatible_con(tipo_lote: str)* bool
    }

    class Automovil {
        +validar_placa() bool
        +es_compatible_con(tipo_lote: str) bool
    }

    class Motocicleta {
        +validar_placa() bool
        +es_compatible_con(tipo_lote: str) bool
    }

    Vehiculo <|-- Automovil
    Vehiculo <|-- Motocicleta
    ConductorUTP "1" o-- "0..*" Vehiculo

    class ObservadorParqueadero {
        <<interface>>
        +actualizar(parqueadero: Parqueadero, evento: str)*
    }

    class Parqueadero {
        -__id: str
        -__nombre: str
        -__bloque_cercano: str
        -__tipo_permitido: str
        -__aforo_maximo: int
        -__ocupados: int
        -__en_mantenimiento: bool
        -__estado: EstadoSemaforo
        -__observadores: list~ObservadorParqueadero~
        +disponibles() int
        +estado() EstadoSemaforo
        +registrar_ingreso(cantidad: int)
        +registrar_salida(cantidad: int)
        +fijar_disponibles(cantidad: int)
        +cambiar_mantenimiento(activo: bool)
        +suscribir(obs: ObservadorParqueadero)
        +desuscribir(obs: ObservadorParqueadero)
        -notificar(evento: str)
        -evaluar_estado()
    }

    class EstadoSemaforo {
        <<abstract>>
        +nombre()* str
        +color_hex()* str
        +mensaje()* str
        +permite_ingreso()* bool
    }

    class EstadoVerde
    class EstadoAmarillo
    class EstadoRojo
    class EstadoLleno
    class EstadoMantenimiento

    EstadoSemaforo <|-- EstadoVerde
    EstadoSemaforo <|-- EstadoAmarillo
    EstadoSemaforo <|-- EstadoRojo
    EstadoSemaforo <|-- EstadoLleno
    EstadoSemaforo <|-- EstadoMantenimiento

    Parqueadero *-- EstadoSemaforo
    Parqueadero o-- ObservadorParqueadero

    class RegistroMovimiento {
        -__timestamp: str
        -__parqueadero_id: str
        -__accion: str
        -__delta: int
        -__disponibles_post: int
        -__responsable: str
        +a_dict() dict
    }

    class RepositorioJSON {
        -__ruta_datos: Path
        +cargar_parqueaderos() list~Parqueadero~
        +guardar_parqueaderos(lista: list~Parqueadero~)
        +cargar_usuarios() list~UsuarioUTP~
        +guardar_usuarios(lista: list~UsuarioUTP~)
        +cargar_movimientos() list~RegistroMovimiento~
        +guardar_movimientos(lista: list~RegistroMovimiento~)
    }

    class GestorUTPark {
        -__parqueaderos: dict~str, Parqueadero~
        -__repositorio: RepositorioJSON
        -__movimientos: list~RegistroMovimiento~
        +filtrar_parqueaderos(tipo: str, solo_con_cupos: bool) list~Parqueadero~
        +operar_porteria(parqueadero_id: str, delta: int, guarda: GuardaPorteria)
        +fijar_cupos_porteria(parqueadero_id: str, disponibles: int, guarda: GuardaPorteria)
        +registrar_conductor(nombre: str, correo: str, vehiculo: Vehiculo) ConductorUTP
    }

    GestorUTPark o-- Parqueadero
    GestorUTPark --> RepositorioJSON
    GestorUTPark o-- RegistroMovimiento
    GestorUTPark ..> ObservadorParqueadero : conecta vistas
```

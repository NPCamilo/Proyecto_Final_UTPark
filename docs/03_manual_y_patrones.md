# Etapa 3 y 4 — Interfaces Gráficas, Patrones de Diseño y Manual de Uso (UTPark)

## 1. Descripción de las Interfaces Gráficas (5 pantallas)

El sistema implementa **5 interfaces gráficas en Tkinter** divididas en dos variantes operativas conectadas al mismo núcleo de dominio:

### Variante A — UTPark Estudiante (`app_estudiante.py`)
1. **Interfaz 1 — Acceso Institucional y Perfil de Vehículo (`ui/vista_login.py`):**
   * Presenta la marca **UTPark** (`UTPark_Logo_Para_Fondo_Claro.png`) y el eslogan *"No busques un lugar, encuéntralo"*.
   * Permite seleccionar un perfil guardado desde JSON o registrar un conductor nuevo validando correo `@utp.edu.co`, tipo de vehículo (`Automóvil` o `Motocicleta`), placa, modelo y color.
2. **Interfaz 2 — Mapa Semáforo del Campus UTP (`ui/vista_mapa.py`):**
   * Renderiza el mapa oficial del campus (`UTPark_Campus_Clean.png`) en un `tk.Canvas` con pines interactivos en vivo.
   * Cada pin muestra los cupos disponibles y adopta automáticamente el color de su `EstadoSemaforo` (`Verde >10`, `Amarillo 3-10`, `Rojo 1-2`, `Oscuro 0`, `Gris Mantenimiento`).
   * Al seleccionar un pin se actualiza la ficha lateral con tiempo a pie, última actualización y validación polimórfica de compatibilidad con el vehículo del estudiante.
3. **Interfaz 3 — Lista de Parqueaderos y Buscador por Bloque (`ui/vista_lista.py`):**
   * Inspirada en `08_Lista_Parqueaderos_UTP.svg`: muestra tarjetas por parqueadero con barra superior semáforo, contador de cupos, tipo permitido (`CARROS`, `MOTOS`, `MIXTO`), buscador por bloque y filtros rápidos.
4. **Interfaz 4 — Alertas en Vivo e Historial (`ui/vista_alertas.py`):**
   * Lista superior de alertas críticas generadas automáticamente por el patrón **Observer** cuando un lote pasa a estado Rojo, Lleno o Mantenimiento.
   * Tabla `ttk.Treeview` con la bitácora histórica persistida en `data/movimientos.json`.

### Variante B — UTPark Portería (`app_porteria.py`)
5. **Interfaz 5 — Consola Ágil de Portería (`ui/ventana_porteria.py`):**
   * Ventana independiente para el guarda de portería.
   * Incluye selector de parqueadero, tarjeta de estado semáforo en vivo, botones rápidos por bloque (`+1`, `+3`, `+5` ingresos / `-1`, `-3`, `-5` salidas), ajuste directo de cupos disponibles exactos, interruptor de mantenimiento y resumen de últimos movimientos.

---

## 2. Implementación de los Patrones de Diseño

### Patrón State (`patrones/state.py` + `modelos/parqueadero.py`)
* **Contexto:** `Parqueadero` mantiene una referencia privada `self.__estado: EstadoSemaforo`.
* **Estado abstracto:** `EstadoSemaforo` define `nombre()`, `color_hex()`, `color_texto_hex()`, `mensaje()`, `permite_ingreso()` y `es_critico()`.
* **Estados concretos:** `EstadoVerde`, `EstadoAmarillo`, `EstadoRojo`, `EstadoLleno` y `EstadoMantenimiento`.
* **Transición:** Cada vez que el guarda registra ingresos, salidas, ajuste directo o mantenimiento, `Parqueadero` invoca `EstadoSemaforo.resolver_estado(self.disponibles, self.__en_mantenimiento)` y delega el comportamiento visual y de negocio al nuevo estado sin condicionales dispersos en la UI.

### Patrón Observer (`patrones/observer.py` + `servicios/gestor_utpark.py` + Vistas UI)
* **Sujeto observable:** `Parqueadero` mantiene `self.__observadores: list[ObservadorParqueadero]` con `suscribir()`, `desuscribir()` y `_notificar(evento)`.
* **Observadores concretos:**
  * `GestorUTPark` (genera alertas automáticas cuando `parqueadero.estado.es_critico()` es verdadero).
  * `VistaMapaCampus`, `VistaListaParqueaderos`, `VistaAlertasHistorial` y `VentanaPorteria` (refrescan su interfaz gráfica automáticamente mediante `after(0, self.refrescar)`).

---

## 3. Manual de Uso del Programa

Desde la carpeta `Proyecto_Final_UTPark`:

```bash
# Lanzador principal (permite abrir Estudiante, Portería o Demo Dual en vivo)
python main.py

# O ejecutar cada variante de forma independiente:
python app_estudiante.py
python app_porteria.py
```

### Flujo recomendado para demostración (Demo Dual en Vivo)
1. Ejecuta `python main.py` y haz clic en **"Demo Dual en Vivo (Observer + State)"**.
2. En la ventana izquierda (**UTPark Estudiante**), inicia sesión con el perfil demo (`estudiante@utp.edu.co`) o registra tu propio vehículo.
3. En la ventana derecha (**Consola Portería**), selecciona `Parqueadero ROA (Blq. 13)` y presiona **`+5 Ingreso(s)`** o **`+3 Ingreso(s)`**.
4. Observa cómo el pin en el Mapa, las tarjetas en Lista, el panel de Alertas y los archivos `.json` en `data/` se actualizan automáticamente en tiempo real.

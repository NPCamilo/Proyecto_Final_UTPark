# Etapa 1 — Alcance y Requerimientos (UTPark)

## 1. Visión del Sistema
**UTPark** es una aplicación de escritorio desarrollada en Python (`tkinter`) para la gestión inteligente y consulta en tiempo real de los parqueaderos del campus de la Universidad Tecnológica de Pereira (UTP).

El sistema opera con **dos variantes de interfaz** conectadas al mismo núcleo de dominio y persistencia en JSON:
1. **UTPark Estudiante / Conductor:** Consulta del mapa semáforo del campus, listado de parqueaderos, búsqueda por bloque académico, filtros por tipo de vehículo y alertas en vivo.
2. **UTPark Portería (Guarda):** Consola operativa ágil para registrar ingresos y salidas por bloques (`±1`, `±3`, `±5`), ajustar cupos directamente y cambiar el estado operativo (ej. mantenimiento).

---

## 2. Requerimientos Funcionales (RF)

| ID | Nombre | Descripción |
| :--- | :--- | :--- |
| **RF1** | Autenticación y perfil de vehículo | El conductor ingresa con su correo institucional `@utp.edu.co` y registra o selecciona su vehículo (`Automovil` o `Motocicleta`) con validación de placa. |
| **RF2** | Mapa Semáforo del Campus | Visualizar los parqueaderos del campus sobre un mapa interactivo con pines de color dinámico según disponibilidad (`Verde >10`, `Amarillo 3-10`, `Rojo 1-2`, `Oscuro 0`, `Gris Mantenimiento`). |
| **RF3** | Filtros y buscador por bloque | Filtrar parqueaderos por tipo (`Todos`, `Carros`, `Motos`, `Con cupos`) y buscar por bloque cercano (ej. Bloque 13, Bloque 4) mostrando tiempo estimado a pie. |
| **RF4** | Consola de Portería (asignación por bloques) | El guarda selecciona un parqueadero y puede sumar/descontar cupos en bloque (`±1`, `±3`, `±5`), fijar la cantidad exacta disponible o activar/desactivar el modo mantenimiento. |
| **RF5** | Actualización en vivo y alertas (Observer) | Cualquier cambio de disponibilidad realizado en portería notifica automáticamente a las vistas activas y genera una alerta cuando un lote entra en estado crítico o lleno. |
| **RF6** | Persistencia en JSON | Guardar y cargar automáticamente el estado de los parqueaderos, usuarios/vehículos registrados e historial de movimientos en archivos `.json`. |

---

## 3. Requerimientos No Funcionales (RNF)

| ID | Categoría | Descripción |
| :--- | :--- | :--- |
| **RNF1** | Tecnología | Implementación modular en Python 3 usando librería estándar (`tkinter`, `json`, `abc`, `datetime`, `re`) y `Pillow` para recursos gráficos. |
| **RNF2** | Arquitectura | Separación estricta entre lógica de negocio (modelos, patrones, persistencia) e interfaz gráfica (`tkinter`). |
| **RNF3** | Rendimiento | Respuesta inmediata (< 1 segundo) al actualizar estados, notificar observadores y persistir cambios en JSON. |
| **RNF4** | Usabilidad | Interfaz gráfica cómoda y consistente con la identidad visual de UTPark, con al menos 4 pantallas diferenciadas y mensajes claros ante errores de validación. |

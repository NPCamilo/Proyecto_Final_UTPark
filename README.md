# Proyecto Final — UTPark (Programación IV)

Sistema de gestión inteligente y consulta en tiempo real de parqueaderos universitarios para el campus de la **Universidad Tecnológica de Pereira (UTP)**, desarrollado en Python con **Programación Orientada a Objetos**, patrones **State** y **Observer**, interfaz gráfica en **Tkinter** y persistencia en **JSON**.

---

## Estructura Modular

```text
Proyecto_Final_UTPark/
├── assets/                    # Logos oficiales e imagen del campus UTPark
├── data/                      # Persistencia JSON (parqueaderos, usuarios, movimientos)
├── docs/
│   ├── 01_requerimientos.md   # Alcance, requerimientos funcionales y no funcionales
│   ├── 02_diseno_poo.md       # Casos de uso, tarjetas CRC y diagrama de clases UML
│   └── 03_manual_y_patrones.md# Interfaces, patrones State/Observer y manual de uso
├── modelos/
│   ├── vehiculo.py            # Vehiculo (ABC), Automovil, Motocicleta
│   ├── usuario.py             # UsuarioUTP (ABC), ConductorUTP, GuardaPorteria
│   ├── parqueadero.py         # Parqueadero (Contexto State + Sujeto Observer)
│   └── movimiento.py          # RegistroMovimiento
├── patrones/
│   ├── state.py               # EstadoSemaforo y 5 estados concretos
│   └── observer.py            # Interfaz ObservadorParqueadero
├── persistencia/
│   └── repositorio_json.py    # Lectura/escritura JSON y datos semilla del campus
├── servicios/
│   └── gestor_utpark.py       # Fachada coordinadora y generador de alertas
├── ui/
│   ├── tema.py                # Paleta UTPark, estilos ttk y cargador Pillow
│   ├── vista_login.py         # Interfaz 1: Login institucional y vehículo
│   ├── vista_mapa.py          # Interfaz 2: Mapa semáforo interactivo
│   ├── vista_lista.py         # Interfaz 3: Lista de lotes y buscador por bloque
│   ├── vista_alertas.py       # Interfaz 4: Alertas en vivo e historial Treeview
│   ├── ventana_estudiante.py  # Contenedor variante Estudiante
│   └── ventana_porteria.py    # Interfaz 5: Variante Consola de Portería
├── app_estudiante.py          # Ejecución independiente: UTPark Estudiante
├── app_porteria.py            # Ejecución independiente: UTPark Portería
└── main.py                    # Lanzador principal unificado (incluye Demo Dual)
```

---

## Ejecución

Desde la carpeta `Proyecto_Final_UTPark`:

```bash
python main.py
```

También pueden ejecutarse por separado:
```bash
python app_estudiante.py
python app_porteria.py
```

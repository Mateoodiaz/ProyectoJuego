# Batalla Naval Simplificada

Proyecto integrador de primer nivel · Lógica de Programación · UIDE · Paralelo C

Equipo: Los 404

## Descripción del juego

Batalla Naval Simplificada es un juego por turnos para dos jugadores, con un tablero de 4x4 y tres barcos por jugador.

El objetivo consiste en hundir los tres barcos del rival mediante disparos realizados con coordenadas desde A1 hasta D4.

El proyecto cuenta con un modo local y una implementación del modo multijugador mediante sockets TCP en una red LAN.

## Integrantes

- Ingrid Muzo
- Emilio Orozco
- Luis Mateo Ñacata Díaz

## Reglas del juego

- Cada jugador debe colocar tres barcos.
- Las coordenadas deben estar entre A1 y D4.
- No se pueden colocar barcos en casillas ocupadas.
- No se permiten disparos repetidos.
- Cada jugador realiza un disparo válido por ronda.
- Gana el jugador que hunda los tres barcos del rival.
- Si ambos jugadores hunden los tres barcos en la misma ronda, se declara un empate.

## Cómo ejecutarlo

Requisitos: Python 3 y Windows para los efectos de sonido de winsound. Desde la carpeta del repositorio, instalar las dependencias gráficas:

```bash
py -m pip install customtkinter pillow
```

### Interfaz gráfica (modo local y multijugador)

```bash
py interfaz.py
```

En modo local, ambos jugadores utilizan la misma computadora. En multijugador, abrir el juego en ambas máquinas, seleccionar Crear partida en el servidor y Unirse a partida en el cliente, ingresando la IP del servidor.

### Modo terminal

```bash
py juego.py
```

Para jugar por red en terminal, ejecutar `py server.py` primero y `py client.py` después. En `client.py`, configurar HOST con la IP del servidor (127.0.0.1 para pruebas en la misma computadora).

### Configuración de red

| Elemento | Configuración |
|---|---|
| Servidor (VM1) | 192.168.50.10 |
| Cliente (VM2) | 192.168.50.11 |
| Máscara | 255.255.255.0 |
| Adaptadores | NAT y red interna |
| Red interna | JUEGO-LAN |
| Protocolo | TCP |
| Puerto | 5000 |

Permitir el puerto TCP 5000 en el firewall del servidor y comprobar la conectividad entre las máquinas.

## Estructura del repositorio

| Archivo | Qué hace |
|---|---|
| `juego.py` | Menú y partida local en terminal. |
| `game_logic.py` | Reglas, validaciones y resultados. |
| `server.py` | Servidor TCP en terminal. |
| `client.py` | Cliente TCP en terminal. |
| `interfaz.py` | Interfaz gráfica y modo local. |
| `multijugador.py` | Control de partidas gráficas por red. |
| `red_gui.py` | Comunicación TCP, mensajes JSON e hilos. |
| `assets/` | Recursos gráficos y sonoros. |
| `diseno/` | Diagramas RAPTOR de la Fase 2. |
| `README.md` | Documentación. |
| `LICENSE` | Licencia MIT. |

## Del diseño al código

| Función | Archivo | Recibe | Devuelve | Diagrama de la Fase 2 |
|---|---|---|---|---|
| `crear_jugador()` | game_logic.py | Ningún parámetro | Diccionario con el estado del jugador | DF1 |
| `validar_coordenada()` | game_logic.py | Coordenada | True o False | DF2 |
| `colocar_barco()` | game_logic.py | Jugador y coordenada | Mensaje de validación o colocación | DF1 y DF2 |
| `validar_disparo()` | game_logic.py | Jugador y coordenada | Resultado de la validación | DF2 |
| `procesar_disparo()` | game_logic.py | Atacante, rival y coordenada | Impacto, Agua o mensaje de error | DF1 y DF2 |
| `determinar_ganador()` | game_logic.py | Jugador 1 y Jugador 2 | Ganador, empate o continuación | DF3 |
| `ingresar_barcos()` | juego.py | Jugador y nombre | No devuelve un valor explícito | DF1 |
| `realizar_turno()` | juego.py | Atacante, rival y nombre | Resultado del disparo válido | DF1 y DF2 |
| `jugar()` | juego.py | Ningún parámetro | No devuelve un valor explícito | DF1 |
| `menu()` | juego.py | Ningún parámetro | No devuelve un valor explícito | DF1 |

## Cambios desde la Fase 3

- Se implementó una partida completa en modo local.
- Se organizaron las operaciones del juego mediante funciones.
- Se reemplazaron las cadenas de coordenadas por listas.
- Se utilizaron diccionarios para almacenar el estado de los jugadores.
- Se separó la lógica del juego de la interacción con el usuario.
- Se eliminaron las instrucciones input y print de game_logic.py.
- Se reutilizaron las mismas funciones para ambos jugadores.
- Se implementaron las conexiones mediante sockets TCP.
- El servidor utiliza las funciones de game_logic.py para procesar las jugadas.
- Se eliminó la comprobación redundante del resultado del disparo en el servidor.

## Cambios de la Fase 5

- Se incorporó la interfaz gráfica con CustomTkinter, indicadores de turno, progreso, música y mensajes visuales.
- Se incorporó el multijugador gráfico con comunicación TCP y JSON.
- Se añadió try/except ValueError para las entradas numéricas del menú de terminal.
- Se verificaron las validaciones y el manejo de desconexiones sin colapso del servidor.
- Se actualizaron las direcciones IP y se realizaron pruebas en las máquinas virtuales.

## Pruebas de funcionamiento — Fase 5

Resultados reportados por el equipo durante las pruebas:

| Caso | Resultado obtenido | Estado |
|---|---|---|
| CP01 Victoria J1 | Victoria 3-2 | Aprobado |
| CP02 Victoria J2 | Victoria J2, 2-3 | Aprobado |
| CP03 Empate | 3-3 | Aprobado |
| CP04 Formato inválido | Mensaje de entrada inválida | Aprobado |
| CP05 Coordenada inválida | Coordenada rechazada | Aprobado |
| CP06 Disparo repetido | Disparo rechazado | Aprobado |
| CP07 Menú inválido | Solicita opción válida | Aprobado |
| CP08 Entrada vacía | Solicita nuevamente la entrada | Aprobado |
| CP09 Salir | Cierre ordenado | Aprobado |
| CP10 Desconexión del cliente | Aviso sin Traceback | Aprobado |
| CP11 Barco repetido | Posición rechazada | Aprobado |
| CP12 Partida LAN | Comunicación y sincronización correctas | Aprobado |
| CP13 IP incorrecta | Aviso de conexión fallida | Aprobado |

El documento de pruebas de la Fase 5 contiene las tablas detalladas y los anexos.

## Video demostrativo — Fase 5

Enlace: [Ver video demostrativo](https://drive.google.com/file/d/1RZUeRRdZ9nGpB7JL1L_puvaWXziWQv25/view)

Presentación del juego, partida local completa, validaciones y resultado final, con participación de los tres integrantes.

## Video explicativo - Fase 4

Enlace: [(https://drive.google.com/file/d/1aPMG1A_c4TMMbWQAECPpzYg2QFr1q-uz/view?usp=drivesdk)]

En el video de la Fase 4 se demuestra una partida completa en modo local, incluyendo una jugada inválida y la explicación de dos funciones de game_logic.py.

## Licencia

Este proyecto se distribuye bajo la licencia MIT. El texto completo se encuentra en el archivo LICENSE.

## Declaración de autoría

Declaramos que el proyecto fue desarrollado por los integrantes del equipo Los 404 con el apoyo de las herramientas mencionadas en la sección de créditos.

El equipo es responsable de revisar, comprender y comprobar el funcionamiento del código presentado.

## Créditos

| Recurso | Autor o fuente | Dónde se usa | Licencia |
|---|---|---|---|
| Python 3 | Python Software Foundation | Desarrollo y ejecución del juego | PSF License |
| Biblioteca socket | Biblioteca estándar de Python | Comunicación TCP entre servidor y cliente | PSF License |
| Plantilla README | Docente de Lógica de Programación - UIDE | Organización de la documentación | Material académico, licencia no especificada |

### Uso de IA

| Herramienta | Para qué la usamos | Qué revisamos o cambiamos nosotros |
|---|---|---|
| ChatGPT (OpenAI) | Apoyo en la generación y organización del código, implementación de funciones, sockets TCP y documentación. | Incorporamos el código al proyecto, realizamos pruebas del modo local, revisamos las validaciones y modificamos la función realizar_turno para evitar repetir la lógica en el servidor. |

### Recursos adicionales de la versión gráfica

| Recurso | Fuente | Uso | Licencia |
|---|---|---|---|
| CustomTkinter | Proyecto CustomTkinter | Interfaz gráfica | MIT |
| Pillow | Proyecto Pillow | Carga de imágenes | HPND |
| tkinter, pathlib, threading, queue, json, winsound | Biblioteca estándar de Python | Interfaz, archivos, comunicación y sonido | PSF License |
| Fondo del menú | Imagen generada con IA (OpenAI) | Diseño visual | Revisar condiciones de uso aplicables |
| Música de fondo | PENDIENTE: completar fuente y autor | Ambientación | PENDIENTE: verificar licencia |

## Privacidad y seguridad

La comunicación utiliza TCP en la red de pruebas e intercambia datos de la partida, como coordenadas, flotas, turnos y resultados. Las direcciones IP permiten establecer la conexión. No se solicitan contraseñas ni datos personales para jugar. El protocolo no incorpora cifrado ni autenticación, por lo que se recomienda utilizarlo únicamente en una red de confianza. El equipo declara que no ha incorporado intencionalmente software malicioso ni vulnerabilidades.

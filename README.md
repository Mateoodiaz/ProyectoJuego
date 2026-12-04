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
- Luis Ñacata 

## Reglas del juego

- Cada jugador debe colocar tres barcos.
- Las coordenadas deben estar entre A1 y D4.
- No se pueden colocar barcos en casillas ocupadas.
- No se permiten disparos repetidos.
- Cada jugador realiza un disparo válido por ronda.
- Gana el jugador que hunda los tres barcos del rival.
- Si ambos jugadores hunden los tres barcos en la misma ronda, se declara un empate.

## Cómo ejecutarlo

Requiere Python 3.

### Modo local

Desde la carpeta del repositorio, ejecutar:

```bash
python juego.py
```

Seleccionar la opción Jugar, colocar los barcos de ambos jugadores y realizar los disparos por turnos.

### Modo multijugador

En la máquina virtual del Jugador 1, ejecutar:

```bash
python server.py
```

En la máquina virtual del Jugador 2, ejecutar:

```bash
python client.py
```

El servidor debe iniciarse antes que el cliente.

### Configuración de red

| Elemento | Configuración |
|---|---|
| Servidor (VM1) | 192.168.10.66 |
| Cliente (VM2) | 192.168.10.67 |
| Protocolo | TCP |
| Puerto del servidor | 5000 |

Las direcciones IP corresponden al diseño de red establecido en las fases anteriores y deben comprobarse antes de ejecutar el modo multijugador.

Para realizar una prueba en una sola computadora, se puede cambiar temporalmente la variable HOST de client.py a 127.0.0.1.

## Estructura del repositorio

| Archivo | Qué hace | Estado |
|---|---|---|
| `juego.py` | Menú principal, interacción y partida completa en modo local. | Implementado y probado |
| `game_logic.py` | Funciones de validación, colocación de barcos, disparos y ganador. | Implementado y probado en modo local |
| `server.py` | Servidor TCP que controla la partida multijugador. | Implementado y probado en localhost |
| `client.py` | Cliente TCP que envía coordenadas y recibe resultados. | Implementado y probado en localhost |
| `diseno/` | Diagramas RAPTOR de la Fase 2. | Conservados |
| `README.md` | Documentación del proyecto. | Actualizado |
| `LICENSE` | Licencia MIT. | Conservado |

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

## Pruebas de funcionamiento

| Prueba | Estado |
|---|---|
| Menú principal | Correcto |
| Colocación de barcos | Correcto |
| Coordenadas inválidas | Correcto |
| Colocación repetida | Correcto |
| Disparos repetidos | Correcto |
| Detección de impactos | Correcto |
| Disparos al agua | Correcto |
| Victoria del Jugador 1 | Correcto |
| Victoria del Jugador 2 | Correcto |
| Empate | Correcto |
| Conexión TCP local | Correcto |
| Partida completa multijugador en localhost | Correcto |
| Partida completa multijugador | Pendiente |

## Video explicativo - Fase 4

Enlace: [(https://drive.google.com/file/d/1aPMG1A_c4TMMbWQAECPpzYg2QFr1q-uz/view?usp=drivesdk)]

En el video se demostrará una partida completa en modo local, incluyendo una jugada inválida y la explicación de dos funciones de game_logic.py.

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
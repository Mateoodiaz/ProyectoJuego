
import customtkinter as ctk

from red_gui import ConexionRed
from game_logic import (
    crear_jugador,
    colocar_barco,
    procesar_disparo,
    determinar_ganador
)


FONDO = "#091827"
PANEL = "#12283B"
AZUL = "#176B9C"
AZUL_CLARO = "#60A5FA"
CASILLA = "#193D54"
GRIS = "#8FAAC0"
BLANCO = "#F1F5F9"
VERDE = "#70D6A0"
ROJO = "#A33D43"
AGUA = "#315E78"


class Multijugador:

    def __init__(self, app):

        self.app = app
        self.red = None
        self.activo = True
        self.anfitrion = False
        self.numero = 0

        self.jugadores = [
            crear_jugador(),
            crear_jugador()
        ]

        self.jugador = crear_jugador()
        self.flota_confirmada = False
        self.flota_rival_lista = False

        self.turno = 0
        self.ronda = 1
        self.en_batalla = False
        self.finalizado = False
        self.disparo_pendiente = False

        self.disparos_propios = {}
        self.disparos_recibidos = {}

        self.hundidos = 0
        self.perdidos = 0

        self.botones_colocacion = {}
        self.botones_ataque = {}

        self.mostrar_menu()


    # ======================================
    # MENU MULTIJUGADOR
    # ======================================

    def mostrar_menu(self):

        pantalla = self.app.nueva_pantalla()

        centro = ctk.CTkFrame(
            pantalla,
            fg_color="transparent"
        )

        centro.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.app.etiqueta(
            centro,
            "MULTIJUGADOR",
            42,
            BLANCO,
            True
        ).pack(pady=9)

        self.app.etiqueta(
            centro,
            "Batalla Naval en red local",
            18,
            GRIS
        ).pack(pady=(0, 25))

        self.app.boton(
            centro,
            "CREAR PARTIDA",
            self.crear_partida,
            AZUL,
            320,
            55
        ).pack(pady=10)

        self.app.etiqueta(
            centro,
            "Dirección IP del servidor:",
            15
        ).pack(pady=(20, 5))

        self.entrada_ip = ctk.CTkEntry(
            centro,
            width=320,
            height=45,
            font=("Arial", 17),
            justify="center"
        )

        self.entrada_ip.pack(pady=5)
        self.entrada_ip.insert(0, "127.0.0.1")

        self.app.boton(
            centro,
            "UNIRSE A PARTIDA",
            self.unirse_partida,
            CASILLA,
            320,
            55
        ).pack(pady=10)

        self.app.boton(
            centro,
            "VOLVER AL MENÚ",
            self.salir,
            CASILLA,
            320
        ).pack(pady=9)

        self.app.creditos(pantalla)


    # ======================================
    # CONEXION
    # ======================================

    def crear_partida(self):

        self.anfitrion = True
        self.numero = 0
        self.red = ConexionRed()

        self.mostrar_espera(
            "CREANDO PARTIDA",
            "Esperando al Jugador 2..."
        )

        self.red.crear_partida()
        self.revisar_eventos()


    def unirse_partida(self):

        ip = self.entrada_ip.get().strip()

        if not ip:
            return

        self.anfitrion = False
        self.numero = 1
        self.red = ConexionRed()

        self.mostrar_espera(
            "CONECTANDO",
            f"Conectando con {ip}:5000..."
        )

        self.red.unirse_partida(ip)
        self.revisar_eventos()


    def mostrar_espera(self, titulo, mensaje):

        pantalla = self.app.nueva_pantalla()

        centro = ctk.CTkFrame(
            pantalla,
            fg_color="transparent"
        )

        centro.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.app.etiqueta(
            centro,
            titulo,
            36,
            AZUL_CLARO,
            True
        ).pack(pady=20)

        self.estado = self.app.etiqueta(
            centro,
            mensaje,
            18,
            GRIS
        )

        self.estado.pack(pady=9)

        self.app.etiqueta(
            centro,
            "Protocolo TCP | Puerto 5000",
            15,
            GRIS
        ).pack(pady=10)

        self.app.boton(
            centro,
            "CANCELAR",
            self.salir,
            CASILLA
        ).pack(pady=25)

        self.app.creditos(pantalla)


    # ======================================
    # EVENTOS DE RED
    # ======================================

    def revisar_eventos(self):

        if not self.activo:
            return

        for evento in self.red.obtener_eventos():

            if not self.activo:
                return

            tipo = evento.get("tipo")

            if tipo == "esperando":

                self.estado.configure(
                    text=evento["mensaje"]
                )

            elif tipo == "conectado":

                self.mostrar_colocacion()

            elif tipo == "mensaje":

                self.procesar_mensaje(
                    evento["datos"]
                )

            elif tipo in ("error", "desconectado"):

                if not self.finalizado:

                    self.mostrar_error(
                        evento.get(
                            "mensaje",
                            "Conexión perdida"
                        )
                    )

                    return

        if self.activo:

            self.app.after(
                50,
                self.revisar_eventos
            )


    # ======================================
    # COLOCACION DE BARCOS
    # ======================================

    def mostrar_colocacion(self):

        pantalla = self.app.nueva_pantalla()

        self.app.etiqueta(
            pantalla,
            "PREPARA TU FLOTA",
            34,
            BLANCO,
            True
        ).pack(pady=10)

        self.app.etiqueta(
            pantalla,
            f"JUGADOR {self.numero + 1} | EN LÍNEA",
            21,
            VERDE,
            True
        ).pack()

        self.app.etiqueta(
            pantalla,
            "Selecciona tres casillas diferentes.",
            15,
            GRIS
        ).pack(pady=10)

        tablero, self.botones_colocacion = (
            self.app.crear_tablero(
                pantalla,
                self.seleccionar_barco
            )
        )

        tablero.pack(pady=5)

        self.contador = self.app.etiqueta(
            pantalla,
            "Barcos colocados: 0/3",
            18,
            BLANCO,
            True
        )

        self.contador.pack(pady=8)

        self.mensaje = self.app.etiqueta(
            pantalla,
            "Selecciona una casilla",
            15,
            GRIS
        )

        self.mensaje.pack(pady=5)

        self.boton_confirmar = self.app.boton(
            pantalla,
            "CONFIRMAR FLOTA",
            self.confirmar_flota
        )

        self.boton_confirmar.configure(
            state="disabled"
        )

        self.boton_confirmar.pack(pady=5)

        self.app.boton(
            pantalla,
            "REINICIAR FLOTA",
            self.reiniciar_flota,
            CASILLA
        ).pack(pady=5)

        self.app.boton(
            pantalla,
            "ABANDONAR PARTIDA",
            self.confirmar_salida,
            CASILLA
        ).pack(pady=5)

        self.app.creditos(pantalla)


    def seleccionar_barco(self, coord):

        if self.flota_confirmada:
            return

        resultado = colocar_barco(
            self.jugador,
            coord
        )

        if resultado == "Barco colocado":

            self.botones_colocacion[coord].configure(
                text="⚓",
                fg_color=AZUL,
                hover_color=AZUL
            )

            self.app.sonido("barco")
            cantidad = len(self.jugador["barcos"])

            self.contador.configure(
                text=f"Barcos colocados: {cantidad}/3"
            )

            self.mensaje.configure(
                text="Barco colocado correctamente",
                text_color=VERDE
            )

            if cantidad == 3:

                self.boton_confirmar.configure(
                    state="normal"
                )

                self.mensaje.configure(
                    text="¡Flota preparada!"
                )

        else:

            self.mensaje.configure(
                text=resultado,
                text_color="#F87171"
            )


    def reiniciar_flota(self):

        if self.flota_confirmada:
            return

        self.jugador = crear_jugador()
        self.mostrar_colocacion()


    def confirmar_flota(self):

        if len(self.jugador["barcos"]) != 3:
            return

        if self.flota_confirmada:
            return

        self.flota_confirmada = True

        if self.anfitrion:

            self.jugadores[0] = self.jugador

        else:

            self.red.enviar({
                "accion": "flota",
                "barcos": self.jugador["barcos"]
            })

        self.mostrar_espera(
            "FLOTA PREPARADA",
            "Esperando que el otro jugador termine..."
        )

        if self.anfitrion:
            self.comprobar_inicio()


    def comprobar_inicio(self):

        if not self.anfitrion:
            return

        if self.en_batalla:
            return

        if (
            self.flota_confirmada
            and self.flota_rival_lista
        ):

            self.en_batalla = True

            self.red.enviar({
                "accion": "inicio",
                "turno": 0,
                "ronda": 1
            })

            self.mostrar_batalla()


    # ======================================
    # PANTALLA DE BATALLA
    # ======================================

    def mostrar_batalla(self):

        pantalla = self.app.nueva_pantalla()

        mi_turno = self.turno == self.numero

        self.app.etiqueta(
            pantalla,
            f"RONDA {self.ronda} | JUGADOR {self.numero + 1}",
            18,
            GRIS,
            True
        ).pack(pady=5)

        self.app.etiqueta(
            pantalla,
            "TU TURNO" if mi_turno
            else "TURNO DEL ENEMIGO",
            32,
            VERDE if mi_turno else AZUL_CLARO,
            True
        ).pack(pady=8)

        paneles = ctk.CTkFrame(
            pantalla,
            fg_color="transparent"
        )

        paneles.pack(pady=10)

        # Tablero propio

        propio = ctk.CTkFrame(
            paneles,
            fg_color=PANEL,
            corner_radius=15
        )

        propio.grid(
            row=0,
            column=0,
            padx=12
        )

        self.app.etiqueta(
            propio,
            "TU FLOTA",
            21,
            BLANCO,
            True
        ).pack(pady=7)

        tablero, botones = (
            self.app.crear_tablero(propio)
        )

        tablero.pack(padx=15, pady=5)

        for coord, boton in botones.items():

            if coord in self.disparos_recibidos:

                resultado = self.disparos_recibidos[coord]

                boton.configure(
                    text="✹" if resultado == "Impacto"
                    else "≋",
                    fg_color=ROJO if resultado == "Impacto"
                    else AGUA
                )

            elif coord in self.jugador["barcos"]:

                boton.configure(
                    text="⚓",
                    fg_color=AZUL
                )

            boton.configure(state="disabled")

        self.app.etiqueta(
            propio,
            f"Barcos disponibles: {3 - self.perdidos}/3",
            16,
            GRIS
        ).pack(pady=7)

        # Tablero enemigo

        enemigo = ctk.CTkFrame(
            paneles,
            fg_color=PANEL,
            corner_radius=15
        )

        enemigo.grid(
            row=0,
            column=1,
            padx=12
        )

        self.app.etiqueta(
            enemigo,
            "TABLERO ENEMIGO",
            21,
            BLANCO,
            True
        ).pack(pady=7)

        tablero, self.botones_ataque = (
            self.app.crear_tablero(
                enemigo,
                self.disparar
            )
        )

        tablero.pack(padx=15, pady=5)

        for coord, boton in self.botones_ataque.items():

            if coord in self.disparos_propios:

                resultado = self.disparos_propios[coord]

                boton.configure(
                    text="✹" if resultado == "Impacto" else "≋",
                    fg_color=ROJO if resultado == "Impacto"
                    else AGUA
                )

                boton.configure(state="disabled")

            elif not mi_turno or self.disparo_pendiente:

                boton.configure(state="disabled")

        self.app.etiqueta(
            enemigo,
            f"Enemigos hundidos: {self.hundidos}/3",
            16,
            GRIS
        ).pack(pady=7)

        self.app.progreso(propio, "Estado de flota", 3 - self.perdidos, AZUL_CLARO)
        self.app.progreso(enemigo, "Progreso de ataque", self.hundidos, VERDE)
        self.app.leyenda(pantalla)

        self.mensaje_batalla = self.app.etiqueta(
            pantalla,
            "Selecciona una casilla para disparar."
            if mi_turno else
            "Esperando el disparo del otro jugador...",
            17,
            BLANCO,
            True
        )

        self.mensaje_batalla.pack(pady=9)

        self.app.boton(
            pantalla,
            "ABANDONAR PARTIDA",
            self.confirmar_salida,
            CASILLA
        ).pack(pady=10)

        self.app.creditos(pantalla)


    # ======================================
    # ENVIAR DISPARO
    # ======================================

    def disparar(self, coord):

        if self.finalizado or not self.en_batalla:
            return

        if self.turno != self.numero:
            return

        if self.disparo_pendiente:
            return

        if coord in self.disparos_propios:
            return

        self.disparo_pendiente = True

        for boton in self.botones_ataque.values():

            boton.configure(state="disabled")

        if self.anfitrion:

            self.procesar_disparo_servidor(
                0,
                coord
            )

        else:

            self.red.enviar({
                "accion": "disparo",
                "coord": coord
            })


    # ======================================
    # LOGICA CENTRAL DEL SERVIDOR
    # ======================================

    def procesar_disparo_servidor(self, atacante, coord):

        if not self.anfitrion:
            return

        if not self.en_batalla or self.finalizado:
            return

        if atacante != self.turno:
            return

        if not isinstance(coord, str):
            return

        jugador = self.jugadores[atacante]
        rival = self.jugadores[1 - atacante]

        resultado = procesar_disparo(
            jugador,
            rival,
            coord
        )

        if resultado not in ("Impacto", "Agua"):

            if atacante == 0:

                self.disparo_pendiente = False
                self.mostrar_batalla()

                self.mensaje_batalla.configure(
                    text=resultado,
                    text_color="#F87171"
                )

            else:

                self.red.enviar({
                    "accion": "jugada_invalida",
                    "mensaje": resultado
                })

            return

        ganador = "La partida continua"
        ronda_jugada = self.ronda

        if atacante == 0:

            self.turno = 1

        else:

            ganador = determinar_ganador(
                self.jugadores[0],
                self.jugadores[1]
            )

            if ganador == "La partida continua":

                self.turno = 0
                self.ronda += 1

        datos = {
            "accion": "resultado",
            "atacante": atacante,
            "coord": coord,
            "resultado": resultado,
            "turno": self.turno,
            "ronda": self.ronda,
            "ronda_jugada": ronda_jugada,
            "ganador": ganador,
            "puntos": [
                self.jugadores[0]["hundidos"],
                self.jugadores[1]["hundidos"]
            ]
        }

        self.red.enviar(datos)
        self.aplicar_resultado(datos)


    # ======================================
    # SINCRONIZACION DE RESULTADOS
    # ======================================

    def aplicar_resultado(self, datos):

        atacante = datos["atacante"]
        coord = datos["coord"]
        resultado = datos["resultado"]

        if atacante == self.numero:

            self.disparos_propios[coord] = resultado

        else:

            self.disparos_recibidos[coord] = resultado

        self.hundidos = datos["puntos"][self.numero]
        self.perdidos = datos["puntos"][1 - self.numero]

        self.turno = datos["turno"]
        self.ronda = datos["ronda"]
        self.disparo_pendiente = False
        if datos["ganador"] == "La partida continua":
            self.app.sonido(resultado)

        if datos["ganador"] != "La partida continua":

            self.finalizado = True
            self.en_batalla = False

            self.mostrar_resultado(
                datos["ganador"],
                datos["ronda_jugada"],
                datos["puntos"]
            )

            return

        self.mostrar_batalla()

        quien = (
            "Tu disparo"
            if atacante == self.numero
            else "Disparo enemigo"
        )

        estado = (
            "Tu turno"
            if self.turno == self.numero
            else "Esperando al rival"
        )

        self.mensaje_batalla.configure(
            text=f"{quien} en {coord}: {resultado} | {estado}",
            text_color=VERDE if resultado == "Impacto"
            else AZUL_CLARO
        )


    # ======================================
    # INTERPRETAR MENSAJES JSON
    # ======================================

    def procesar_mensaje(self, datos):

        accion = datos.get("accion")

        if accion == "flota" and self.anfitrion:

            if self.flota_rival_lista:
                return

            barcos = datos.get("barcos")

            if not isinstance(barcos, list):
                return

            if len(barcos) != 3:
                return

            jugador = crear_jugador()

            for coord in barcos:

                if not isinstance(coord, str):
                    return

                resultado = colocar_barco(
                    jugador,
                    coord
                )

                if resultado != "Barco colocado":
                    return

            self.jugadores[1] = jugador
            self.flota_rival_lista = True

            self.comprobar_inicio()

        elif accion == "inicio" and not self.anfitrion:

            if not self.flota_confirmada:
                return

            self.en_batalla = True
            self.turno = datos["turno"]
            self.ronda = datos["ronda"]

            self.mostrar_batalla()

        elif accion == "disparo" and self.anfitrion:

            self.procesar_disparo_servidor(
                1,
                datos.get("coord")
            )

        elif accion == "resultado" and not self.anfitrion:

            if self.en_batalla:
                self.aplicar_resultado(datos)

        elif accion == "jugada_invalida" and not self.anfitrion:

            self.disparo_pendiente = False
            self.mostrar_batalla()

            self.mensaje_batalla.configure(
                text=datos["mensaje"],
                text_color="#F87171"
            )


    # ======================================
    # RESULTADO FINAL
    # ======================================

    def mostrar_resultado(self, ganador, ronda, puntos):
        empate = ganador == "Empate"
        victoria = ganador == f"Ganador: Jugador {self.numero + 1}"
        titulo = "¡EMPATE!" if empate else "¡VICTORIA!" if victoria else "DERROTA"
        color = "#FBBF24" if empate else VERDE if victoria else "#F87171"
        evento = "empate" if empate else "victoria" if victoria else "derrota"
        self.app.tarjeta_resultado(titulo, ganador, ronda, puntos, color, evento, self.salir)
        self.activo = False
        self.red.cerrar()

    # ======================================
    # ERRORES Y DESCONEXIONES
    # ======================================

    def mostrar_error(self, mensaje):

        self.activo = False

        if self.red is not None:
            self.red.cerrar()

        pantalla = self.app.nueva_pantalla()

        centro = ctk.CTkFrame(
            pantalla,
            fg_color="transparent"
        )

        centro.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        self.app.etiqueta(
            centro,
            "CONEXIÓN INTERRUMPIDA",
            30,
            "#F87171",
            True
        ).pack(pady=20)

        self.app.etiqueta(
            centro,
            mensaje,
            16,
            GRIS
        ).pack(pady=9)

        self.app.boton(
            centro,
            "VOLVER AL MENÚ",
            self.salir
        ).pack(pady=25)


    def confirmar_salida(self):
        from tkinter import messagebox
        if messagebox.askyesno("Abandonar partida", "¿Deseas abandonar la partida? Se perderá el progreso.", parent=self.app):
            self.salir()

    def salir(self):

        self.activo = False

        if self.red is not None:
            self.red.cerrar()
            self.red = None

        self.app.mostrar_menu()

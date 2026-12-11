import customtkinter as ctk
from pathlib import Path
from PIL import Image
from tkinter import messagebox
import threading
try:
    import winsound
except ImportError:
    winsound = None

# linea que agg
from multijugador import Multijugador

from game_logic import (
    crear_jugador,
    colocar_barco,
    procesar_disparo,
    determinar_ganador,
)

# ==========================================
# CONFIGURACION GENERAL
# ==========================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

FONDO = "#091827"
PANEL = "#12283B"
AZUL = "#176B9C"
AZUL_CLARO = "#60A5FA"
CASILLA = "#193D54"
HOVER = "#245777"
BLANCO = "#F1F5F9"
GRIS = "#8FAAC0"
VERDE = "#70D6A0"
ROJO = "#A33D43"
AGUA = "#315E78"

COORDENADAS = [letra + str(numero) for numero in range(1, 5) for letra in "ABCD"]


# ==========================================
# APLICACION PRINCIPAL
# ==========================================


class BatallaNaval(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Batalla Naval | Los 404")
        self.geometry("1000x740")
        self.minsize(850, 740)
        self.configure(fg_color=FONDO)

        self.pantalla = None
        self.aviso = None
        self.sonido_activo = True
        self.multijugador = None
        self.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)

        self.jugadores = []
        self.turno = 0
        self.ronda = 1
        self.disparo_realizado = False

        self.mostrar_menu()
        self.musica_fondo()

    # ======================================
    # FUNCIONES DE INTERFAZ
    # ======================================

    def nueva_pantalla(self):

        if self.pantalla is not None:
            self.pantalla.destroy()

        self.pantalla = ctk.CTkFrame(self, fg_color="transparent")

        self.pantalla.pack(fill="both", expand=True, padx=25, pady=9)

        return self.pantalla

    def etiqueta(self, padre, texto, tamano=16, color=BLANCO, negrita=False):

        estilo = "bold" if negrita else "normal"

        return ctk.CTkLabel(
            padre, text=texto, font=("Segoe UI", tamano, estilo), text_color=color
        )

    def boton(self, padre, texto, comando, color=AZUL, ancho=280, alto=45):

        return ctk.CTkButton(
            padre,
            text=texto,
            command=comando,
            width=ancho,
            height=alto,
            font=("Segoe UI", 15, "bold"),
            fg_color=color,
            hover_color=HOVER,
            corner_radius=10,
        )

    def creditos(self, padre):

        pie = ctk.CTkFrame(padre, fg_color=FONDO)
        pie.pack(side="bottom", fill="x", pady=4)
        self.etiqueta(pie, "Equipo Los 404 | UIDE - 2026", 12, GRIS).pack(side="left", padx=10)
        control = self.boton(pie, "Sonido: ON" if self.sonido_activo else "Sonido: OFF", lambda: self.alternar_sonido(control), CASILLA, 115, 28)
        control.pack(side="right", padx=10)

    def alternar_sonido(self, control):
        self.sonido_activo = not self.sonido_activo
        control.configure(text="Sonido: ON" if self.sonido_activo else "Sonido: OFF")
        self.musica_fondo()

    def musica_fondo(self):
        if winsound is None:
            return
        try:
            if self.sonido_activo:
                ruta = Path(__file__).resolve().parent / "assets" / "sonidos" / "musica_fondo.wav"
                if ruta.is_file():
                    winsound.PlaySound(str(ruta), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP | winsound.SND_NODEFAULT)
            else:
                winsound.PlaySound(None, 0)
        except RuntimeError:
            pass

    def sonido(self, evento):
        if not self.sonido_activo or winsound is None:
            return
        tonos = {"Impacto": [(900, 45), (460, 65), (180, 150), (95, 100)],
                 "Agua": [(900, 45), (460, 65), (760, 45), (530, 55), (350, 90)],
                 "victoria": [(523, 110), (659, 110), (784, 110), (1047, 280)],
                 "derrota": [(392, 160), (330, 160), (262, 300)],
                 "empate": [(440, 130), (523, 130), (440, 220)],
                 "barco": [(660, 45), (880, 65)]}
        def reproducir():
            try:
                for frecuencia, duracion in tonos.get(evento, []):
                    if not self.sonido_activo:
                        break
                    winsound.Beep(frecuencia, duracion)
            except RuntimeError:
                pass
        threading.Thread(target=reproducir, daemon=True).start()

    def leyenda(self, padre):
        fila = ctk.CTkFrame(padre, fg_color="transparent")
        fila.pack(pady=3)
        for texto, color in [("⚓ Barco", AZUL_CLARO), ("✹ Impacto", "#F87171"), ("≋ Agua", "#91C8ED")]:
            self.etiqueta(fila, texto, 14, color, True).pack(side="left", padx=12)

    def progreso(self, padre, texto, cantidad, color):
        bloque = ctk.CTkFrame(padre, fg_color="transparent")
        bloque.pack(pady=5, fill="x", padx=20)
        self.etiqueta(bloque, texto, 14, GRIS, True).pack()
        barra = ctk.CTkProgressBar(bloque, height=8, progress_color=color,
                                   fg_color="#294256")
        barra.pack(fill="x", pady=5)
        barra.set(cantidad / 3)
        return barra

    def tarjeta_resultado(self, titulo, detalle, ronda, puntos, color, evento,
                          volver, repetir=None):
        pantalla = self.nueva_pantalla()
        centro = ctk.CTkFrame(pantalla, fg_color=PANEL, corner_radius=22,
                              border_width=2, border_color=color)
        centro.place(relx=.5, rely=.48, anchor="center")
        simbolo = {"victoria": "★", "derrota": "✕", "empate": "="}[evento]
        self.etiqueta(centro, simbolo, 58, color, True).pack(pady=(18, 0))
        self.etiqueta(centro, titulo, 38, color, True).pack(padx=55, pady=4)
        self.etiqueta(centro, detalle, 18, BLANCO, True).pack(pady=5)
        self.etiqueta(centro, f"{puntos[0]}  —  {puntos[1]}", 48, BLANCO, True).pack(pady=6)
        self.etiqueta(centro, f"JUGADOR 1       JUGADOR 2  |  Rondas: {ronda}", 14, GRIS).pack(padx=35)
        for i, cantidad in enumerate(puntos):
            self.progreso(centro, f"Jugador {i+1}: {cantidad}/3 hundidos", cantidad, AZUL_CLARO if i == 0 else VERDE)
        if repetir is not None:
            self.boton(centro, "VOLVER A JUGAR", repetir).pack(pady=(12, 4))
        self.boton(centro, "MENÚ PRINCIPAL", volver, CASILLA).pack(pady=(8, 20))
        self.creditos(pantalla)
        self.sonido(evento)

    def cerrar_aplicacion(self):
        self.sonido_activo = False
        self.musica_fondo()
        if self.multijugador is not None:
            self.multijugador.activo = False
            if self.multijugador.red is not None:
                self.multijugador.red.cerrar()
        self.destroy()

    # ======================================
    # MENU PRINCIPAL
    # ======================================

    def mostrar_menu(self):

        pantalla = self.nueva_pantalla()

        ruta = Path(__file__).resolve().parent / "assets" / "fondos" / "menu_principal.png"
        try:
            with Image.open(ruta) as imagen:
                self.fondo_menu = ctk.CTkImage(imagen.copy(), size=(1100, 760))
            ctk.CTkLabel(pantalla, text="", image=self.fondo_menu).place(relx=0, rely=0, relwidth=1, relheight=1)
        except (OSError, ValueError):
            pass  # El juego funciona también sin la imagen.
        menu = ctk.CTkFrame(pantalla, fg_color=PANEL, corner_radius=20, border_width=1, border_color="#31546B")

        menu.place(relx=0.5, rely=0.5, anchor="center")

        self.etiqueta(menu, "⚓ BATALLA NAVAL", 40, BLANCO, True).pack(padx=35, pady=(22, 5))

        self.etiqueta(menu, "LOS 404 | EDICIÓN TÁCTICA", 17, GRIS).pack(pady=(0, 35))

        self.boton(menu, "JUGAR MODO LOCAL", self.iniciar_local, AZUL, 320, 55).pack(
            pady=8
        )

        self.boton(
            menu, "MULTIJUGADOR", self.mostrar_multijugador, CASILLA, 320, 55
        ).pack(pady=8)

        self.boton(
            menu, "INSTRUCCIONES", self.mostrar_instrucciones, CASILLA, 320, 55
        ).pack(pady=8)

        self.boton(menu, "SALIR", self.cerrar_aplicacion, "#792F3B", 320, 55).pack(pady=(8, 22))

        self.creditos(pantalla)

    # ======================================
    # INSTRUCCIONES
    # ======================================

    def mostrar_instrucciones(self):

        pantalla = self.nueva_pantalla()

        self.etiqueta(pantalla, "CÓMO JUGAR", 36, BLANCO, True).pack(pady=20)

        reglas = [
            ("1. EL TABLERO", "Cada jugador dispone de un tablero de 4 x 4."),
            ("2. PREPARA TU FLOTA", "Coloca tres barcos en casillas diferentes."),
            ("3. ATACA AL ENEMIGO", "Selecciona una casilla del tablero enemigo."),
            ("4. JUGADAS VÁLIDAS", "No puedes disparar dos veces a la misma casilla."),
            ("5. TURNOS", "Cada jugador realiza un disparo válido por ronda."),
            (
                "6. VICTORIA O EMPATE",
                "Gana quien hunda los tres barcos enemigos.\n"
                "Si ambos lo consiguen en la misma ronda, hay empate.",
            ),
        ]

        for titulo, descripcion in reglas:

            self.etiqueta(pantalla, titulo, 18, AZUL_CLARO, True).pack(pady=(10, 2))

            self.etiqueta(pantalla, descripcion, 15).pack()

        self.boton(pantalla, "VOLVER AL MENÚ", self.mostrar_menu).pack(pady=25)

        self.creditos(pantalla)

    # ======================================
    # MULTIJUGADOR - PENDIENTE DE INTEGRACION
    # ======================================

    def mostrar_multijugador(self):
        self.multijugador = Multijugador(self)

    # ======================================
    # INICIAR PARTIDA LOCAL
    # ======================================

    def iniciar_local(self):

        self.jugadores = [crear_jugador(), crear_jugador()]

        self.turno = 0
        self.ronda = 1
        self.disparo_realizado = False

        self.mostrar_colocacion()

    # ======================================
    # CREAR TABLERO INTERACTIVO
    # ======================================

    def crear_tablero(self, padre, comando=None):

        tablero = ctk.CTkFrame(padre, fg_color="transparent")

        botones = {}

        # Letras de las columnas

        for columna, letra in enumerate("ABCD"):

            self.etiqueta(tablero, letra, 16, GRIS, True).grid(
                row=0, column=columna + 1, pady=5
            )

        # Numeros y casillas

        for fila in range(1, 5):

            self.etiqueta(tablero, str(fila), 16, GRIS, True).grid(
                row=fila, column=0, padx=8
            )

            for columna, letra in enumerate("ABCD"):

                coord = letra + str(fila)

                boton = ctk.CTkButton(
                    tablero,
                    text=coord,
                    width=66,
                    height=46,
                    font=("Segoe UI Symbol", 18, "bold"),
                    fg_color=CASILLA,
                    hover_color=HOVER,
                    corner_radius=8,
                    border_width=1,
                    border_color="#31546B",
                    text_color_disabled=BLANCO,
                    command=lambda c=coord: (comando(c) if comando else None),
                )

                boton.grid(row=fila, column=columna + 1, padx=4, pady=4)

                botones[coord] = boton

        return tablero, botones

    # ======================================
    # COLOCACION DE BARCOS
    # ======================================

    def mostrar_colocacion(self):

        pantalla = self.nueva_pantalla()

        jugador = self.jugadores[self.turno]

        self.etiqueta(pantalla, "PREPARA TU FLOTA", 34, BLANCO, True).pack(pady=(10, 5))

        self.etiqueta(
            pantalla, f"JUGADOR {self.turno + 1}", 23, AZUL_CLARO, True
        ).pack()

        self.etiqueta(pantalla, "Selecciona tres casillas diferentes.", 15, GRIS).pack(
            pady=10
        )

        tablero, self.botones_colocacion = self.crear_tablero(
            pantalla, self.seleccionar_barco
        )

        tablero.pack(pady=5)

        self.contador = self.etiqueta(
            pantalla, "Barcos colocados: 0/3", 18, BLANCO, True
        )

        self.contador.pack(pady=8)

        self.mensaje = self.etiqueta(pantalla, "Selecciona una casilla", 15, GRIS)

        self.mensaje.pack(pady=5)

        self.boton_confirmar = self.boton(
            pantalla, "CONFIRMAR FLOTA", self.confirmar_flota
        )

        self.boton_confirmar.configure(state="disabled")

        self.boton_confirmar.pack(pady=5)

        self.boton(pantalla, "REINICIAR FLOTA", self.reiniciar_flota, CASILLA).pack(
            pady=5
        )

        self.boton(pantalla, "VOLVER AL MENÚ", self.confirmar_salida, CASILLA).pack(
            pady=5
        )

        self.creditos(pantalla)

    def seleccionar_barco(self, coord):

        jugador = self.jugadores[self.turno]

        resultado = colocar_barco(jugador, coord)

        if resultado == "Barco colocado":

            self.botones_colocacion[coord].configure(
                text="⚓", fg_color=AZUL, hover_color=AZUL
            )

            self.sonido("barco")
            cantidad = len(jugador["barcos"])

            self.contador.configure(text=f"Barcos colocados: {cantidad}/3")

            self.mensaje.configure(
                text="Barco colocado correctamente", text_color=VERDE
            )

            if cantidad == 3:

                self.mensaje.configure(text="¡Flota preparada!", text_color=VERDE)

                self.boton_confirmar.configure(state="normal")

        else:

            self.mensaje.configure(text=resultado, text_color="#F87171")

    def reiniciar_flota(self):

        self.jugadores[self.turno] = crear_jugador()

        self.mostrar_colocacion()

    def confirmar_flota(self):

        jugador = self.jugadores[self.turno]

        if len(jugador["barcos"]) != 3:
            return

        if self.turno == 0:

            self.turno = 1

            self.mostrar_privacidad(
                "JUGADOR 2",
                "Jugador 1, entrega el control al Jugador 2.",
                self.mostrar_colocacion,
            )

        else:

            self.turno = 0

            self.mostrar_privacidad(
                "COMIENZA LA BATALLA",
                "Jugador 1, prepárate para atacar.",
                self.mostrar_batalla,
            )

    # ======================================
    # PANTALLA DE PRIVACIDAD
    # ======================================

    def mostrar_privacidad(self, titulo, descripcion, siguiente):

        pantalla = self.nueva_pantalla()

        centro = ctk.CTkFrame(pantalla, fg_color="transparent")

        centro.place(relx=0.5, rely=0.5, anchor="center")

        self.etiqueta(centro, "CAMBIO DE JUGADOR", 20, GRIS, True).pack(pady=9)

        self.etiqueta(centro, titulo, 40, AZUL_CLARO, True).pack(pady=9)

        self.etiqueta(centro, descripcion, 17).pack(pady=9)

        self.etiqueta(
            centro, "Presiona continuar cuando estés preparado.", 15, GRIS
        ).pack(pady=10)

        self.boton(centro, "CONTINUAR", siguiente, AZUL, 300, 55).pack(pady=25)

        self.creditos(pantalla)

    # ======================================
    # PANTALLA DE BATALLA
    # ======================================

    def mostrar_batalla(self):

        pantalla = self.nueva_pantalla()

        self.disparo_realizado = False

        jugador = self.jugadores[self.turno]
        rival = self.jugadores[1 - self.turno]

        self.etiqueta(pantalla, f"RONDA {self.ronda} | JUGADOR {self.turno + 1}", 17, GRIS, True).pack(pady=3)

        self.etiqueta(
            pantalla, "TU TURNO", 32, VERDE, True
        ).pack(pady=5)

        paneles = ctk.CTkFrame(pantalla, fg_color="transparent")

        paneles.pack(pady=7)

        # Panel de la flota propia

        panel_propio = ctk.CTkFrame(paneles, fg_color=PANEL, corner_radius=15)

        panel_propio.grid(row=0, column=0, padx=12, pady=5)

        self.etiqueta(panel_propio, "TU FLOTA", 21, BLANCO, True).pack(pady=7)

        tablero_propio, botones_propios = self.crear_tablero(panel_propio)

        tablero_propio.pack(padx=15, pady=5)

        for coord, boton in botones_propios.items():

            if coord in rival["disparos"]:

                if coord in jugador["barcos"]:

                    boton.configure(text="✹", fg_color=ROJO)

                else:

                    boton.configure(text="≋", fg_color=AGUA)

            elif coord in jugador["barcos"]:

                boton.configure(text="⚓", fg_color=AZUL)

            boton.configure(state="disabled")

        disponibles = 3 - rival["hundidos"]

        self.etiqueta(
            panel_propio, f"Barcos disponibles: {disponibles}/3", 16, GRIS
        ).pack(pady=7)

        # Panel del tablero enemigo

        panel_enemigo = ctk.CTkFrame(paneles, fg_color=PANEL, corner_radius=15)

        panel_enemigo.grid(row=0, column=1, padx=12, pady=5)

        self.etiqueta(panel_enemigo, "TABLERO ENEMIGO", 21, BLANCO, True).pack(pady=7)

        tablero_enemigo, self.botones_ataque = self.crear_tablero(
            panel_enemigo, self.disparar
        )

        tablero_enemigo.pack(padx=15, pady=5)

        for coord in jugador["disparos"]:

            boton = self.botones_ataque[coord]

            if coord in rival["barcos"]:

                boton.configure(text="✹", fg_color=ROJO, hover_color=ROJO, state="disabled")

            else:

                boton.configure(text="≋", fg_color=AGUA, hover_color=AGUA, state="disabled")

        self.contador_hundidos = self.etiqueta(
            panel_enemigo, f"Enemigos hundidos: {jugador['hundidos']}/3", 16, GRIS
        )

        self.contador_hundidos.pack(pady=7)

        self.progreso(panel_propio, "Estado de flota", disponibles, AZUL_CLARO)
        self.barra_hundidos = self.progreso(panel_enemigo, "Progreso de ataque", jugador["hundidos"], VERDE)
        self.leyenda(pantalla)

        # Informacion del turno

        self.mensaje_batalla = self.etiqueta(
            pantalla, "Selecciona una casilla enemiga para disparar.", 17, BLANCO, True
        )

        self.mensaje_batalla.pack(pady=8)

        self.boton_turno = self.boton(pantalla, "SIGUIENTE TURNO", self.siguiente_turno)

        self.boton_turno.configure(state="disabled")

        self.boton_turno.pack(pady=5)

        self.boton(pantalla, "ABANDONAR PARTIDA", self.confirmar_salida, CASILLA).pack(
            pady=5
        )

        self.creditos(pantalla)

    # ======================================
    # PROCESAR DISPAROS
    # ======================================

    def disparar(self, coord):

        if self.disparo_realizado:
            return

        jugador = self.jugadores[self.turno]
        rival = self.jugadores[1 - self.turno]

        resultado = procesar_disparo(jugador, rival, coord)

        if resultado == "Impacto":

            self.botones_ataque[coord].configure(text="✹", fg_color=ROJO)

            self.mensaje_batalla.configure(
                text=f"¡IMPACTO EN {coord}! Barco enemigo hundido.", text_color=VERDE
            )

        elif resultado == "Agua":

            self.botones_ataque[coord].configure(text="≋", fg_color=AGUA)

            self.mensaje_batalla.configure(
                text=f"Disparo en {coord}: AGUA", text_color=AZUL_CLARO
            )

        else:

            self.mensaje_batalla.configure(text=resultado, text_color="#F87171")

            return

        self.sonido(resultado)
        self.disparo_realizado = True
        self.barra_hundidos.set(jugador["hundidos"] / 3)

        self.contador_hundidos.configure(
            text=f"Enemigos hundidos: {jugador['hundidos']}/3"
        )

        # Impedir mas disparos durante este turno

        for boton in self.botones_ataque.values():

            boton.configure(state="disabled")

        self.boton_turno.configure(state="normal")

    # ======================================
    # CONTROL DE TURNOS Y RONDAS
    # ======================================

    def siguiente_turno(self):

        if not self.disparo_realizado:
            return

        if self.turno == 0:

            self.turno = 1

        else:

            resultado = determinar_ganador(self.jugadores[0], self.jugadores[1])

            if resultado != "La partida continua":

                self.mostrar_resultado(resultado)
                return

            self.turno = 0
            self.ronda += 1

        self.mostrar_privacidad(
            f"JUGADOR {self.turno + 1}",
            "Entrega el control al siguiente jugador.",
            self.mostrar_batalla,
        )

    # ======================================
    # RESULTADO FINAL
    # ======================================

    def mostrar_resultado(self, resultado):
        empate = resultado == "Empate"
        self.tarjeta_resultado("¡EMPATE!" if empate else "¡VICTORIA!",
            "Fuerzas igualadas" if empate else resultado,
            self.ronda, [j["hundidos"] for j in self.jugadores],
            "#FBBF24" if empate else VERDE, "empate" if empate else "victoria",
            self.mostrar_menu, self.iniciar_local)

    # ======================================
    # CONFIRMAR ABANDONO DE PARTIDA
    # ======================================

    def confirmar_salida(self):

        # Cuadro de confirmacion dentro de la ventana

        if self.aviso is not None:

            if self.aviso.winfo_exists():
                return

        self.aviso = ctk.CTkFrame(
            self.pantalla,
            fg_color=PANEL,
            border_width=2,
            border_color=AZUL,
            corner_radius=15,
        )

        self.aviso.place(relx=0.5, rely=0.5, anchor="center", relwidth=1, relheight=1)

        centro = ctk.CTkFrame(self.aviso, fg_color="transparent")

        centro.place(relx=0.5, rely=0.5, anchor="center")

        self.etiqueta(centro, "¿ABANDONAR PARTIDA?", 25, BLANCO, True).pack(
            padx=30, pady=(25, 10)
        )

        self.etiqueta(centro, "Se perderá el progreso actual.", 15, GRIS).pack(pady=10)

        self.boton(centro, "SÍ, ABANDONAR", self.mostrar_menu, ROJO).pack(pady=8)

        self.boton(centro, "CANCELAR", self.aviso.destroy, CASILLA).pack(pady=(8, 25))


# ==========================================
# EJECUTAR APLICACION
# ==========================================

if __name__ == "__main__":

    aplicacion = BatallaNaval()
    aplicacion.mainloop()

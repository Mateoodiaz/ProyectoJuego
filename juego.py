
# Proyecto integrador - Fase 4
# Batalla Naval Simplificada
# Equipo Los 404

from game_logic import (
    crear_jugador,
    colocar_barco,
    procesar_disparo,
    determinar_ganador
)


# DF1 - Colocacion de barcos
def ingresar_barcos(jugador, nombre):

    print("\n--- Barcos del", nombre, "---")

    while len(jugador["barcos"]) < 3:

        numero = len(jugador["barcos"]) + 1

        coord = input(f"Coordenada del barco {numero}: ")
        coord = coord.strip().upper()

        resultado = colocar_barco(jugador, coord)

        print(resultado)

    print("Tres barcos colocados correctamente.")

    input("Presione Enter para continuar...")
    print("\n" * 40)


# DF1 y DF2 - Turno de un jugador
def realizar_turno(atacante, rival, nombre):

    print("\n--- Turno del", nombre, "---")
    print("Disparos anteriores:", atacante["disparos"])

    valido = False

    while not valido:

        coord = input("Ingrese una coordenada (A1-D4): ")
        coord = coord.strip().upper()

        resultado = procesar_disparo(atacante, rival, coord)

        print(resultado)

        if resultado == "Impacto" or resultado == "Agua":
            valido = True

    print("Barcos enemigos hundidos:", atacante["hundidos"])


# DF1 - Partida completa
def jugar():

    jugador1 = crear_jugador()
    jugador2 = crear_jugador()

    print("\n===== NUEVA PARTIDA =====")
    print("Tablero: 4x4")
    print("Coordenadas disponibles: A1-D4")
    print("Cada jugador debe colocar tres barcos.")

    ingresar_barcos(jugador1, "Jugador 1")
    ingresar_barcos(jugador2, "Jugador 2")

    resultado = "La partida continua"
    ronda = 1

    while resultado == "La partida continua":

        print("\n===== RONDA", ronda, "=====")

        realizar_turno(jugador1, jugador2, "Jugador 1")
        realizar_turno(jugador2, jugador1, "Jugador 2")

        resultado = determinar_ganador(jugador1, jugador2)

        ronda += 1

    print("\n===== FIN DE LA PARTIDA =====")
    print("Barcos hundidos por J1:", jugador1["hundidos"])
    print("Barcos hundidos por J2:", jugador2["hundidos"])
    print(resultado)


# DF1 - Menu principal
def menu():

    opcion = ""

    while opcion != "2":

        print("\n===== BATALLA NAVAL =====")
        print("1. Jugar")
        print("2. Salir")

        opcion = input("Seleccione una opcion: ")

        if opcion == "1":
            jugar()

        elif opcion == "2":
            print("Saliendo del juego...")

        else:
            print("Opcion invalida")


if __name__ == "__main__":
    menu()

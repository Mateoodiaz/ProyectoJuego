
# Proyecto integrador - Fase 4
# Batalla Naval Simplificada
# Equipo Los 404
# Servidor - Jugador 1

import socket

from game_logic import (
    crear_jugador,
    colocar_barco,
    procesar_disparo,
    determinar_ganador
)

from juego import ingresar_barcos, realizar_turno

HOST = "0.0.0.0"
PORT = 5000


# Enviar un mensaje al cliente
def enviar(conexion, mensaje):
    conexion.sendall((mensaje + "\n").encode("utf-8"))


# Recibir un mensaje completo del cliente
def recibir(entrada):
    mensaje = entrada.readline()

    if mensaje == "":
        raise ConnectionError("El cliente se desconecto")

    return mensaje.strip().upper()


# Colocacion de barcos del cliente
def recibir_barcos(conexion, entrada, jugador):

    while len(jugador["barcos"]) < 3:

        numero = len(jugador["barcos"]) + 1

        enviar(conexion, f"ENTRADA|Coordenada del barco {numero}: ")

        coord = recibir(entrada)

        resultado = colocar_barco(jugador, coord)

        enviar(conexion, "MENSAJE|" + resultado)

    enviar(conexion, "MENSAJE|Tres barcos colocados correctamente")


# Turno del jugador remoto
def turno_cliente(conexion, entrada, atacante, rival):

    valido = False

    while not valido:

        enviar(conexion, "ENTRADA|Ingrese una coordenada (A1-D4): ")

        coord = recibir(entrada)

        resultado = procesar_disparo(atacante, rival, coord)

        enviar(conexion, "MENSAJE|" + resultado)

        if resultado == "Impacto" or resultado == "Agua":

            valido = True

            print("Disparo del Jugador 2:", coord)
            print("Resultado:", resultado)

    enviar(
        conexion,
        f"MENSAJE|Barcos enemigos hundidos: {atacante['hundidos']}"
    )


# Partida multijugador
def jugar_red(conexion, entrada):

    jugador1 = crear_jugador()
    jugador2 = crear_jugador()

    enviar(conexion, "MENSAJE|Bienvenido a Batalla Naval")
    enviar(conexion, "MENSAJE|Eres el Jugador 2")

    enviar(conexion, "MENSAJE|Esperando los barcos del Jugador 1")

    ingresar_barcos(jugador1, "Jugador 1")

    recibir_barcos(conexion, entrada, jugador2)

    resultado = "La partida continua"
    ronda = 1

    while resultado == "La partida continua":

        print("\n===== RONDA", ronda, "=====")

        enviar(conexion, f"MENSAJE|===== RONDA {ronda} =====")

        enviar(conexion, "MENSAJE|Esperando disparo del Jugador 1")

        realizar_turno(jugador1, jugador2, "Jugador 1")

        coord = jugador1["disparos"][-1]

        if coord in jugador2["barcos"]:
            mensaje = "Impacto"
        else:
            mensaje = "Agua"

        enviar(
            conexion,
            f"MENSAJE|Disparo del Jugador 1: {coord} - {mensaje}"
        )

        print("\nEsperando disparo del Jugador 2...")

        turno_cliente(conexion, entrada, jugador2, jugador1)

        resultado = determinar_ganador(jugador1, jugador2)

        ronda += 1

    print("\n===== FIN DE LA PARTIDA =====")
    print(resultado)

    enviar(conexion, "FIN|" + resultado)


# Configuracion del servidor
def iniciar_servidor():

    try:

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:

            servidor.bind((HOST, PORT))
            servidor.listen(1)

            print("===== SERVIDOR BATALLA NAVAL =====")
            print("Puerto:", PORT)
            print("Esperando conexion del cliente...")

            conexion, direccion = servidor.accept()

            with conexion:

                print("Cliente conectado:", direccion)

                with conexion.makefile("r", encoding="utf-8") as entrada:

                    jugar_red(conexion, entrada)

            print("Conexion finalizada")

    except OSError as error:

        print("Error de conexion:", error)


if __name__ == "__main__":
    iniciar_servidor()

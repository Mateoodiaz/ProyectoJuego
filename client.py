
# Proyecto integrador - Fase 4
# Batalla Naval Simplificada
# Equipo Los 404
# Cliente - Jugador 2

import socket

HOST = "127.0.0.1"
PORT = 5000


# Enviar una coordenada al servidor
def enviar(conexion, mensaje):

    conexion.sendall((mensaje + "\n").encode("utf-8"))


# Recibir y procesar los mensajes del servidor
def jugar_cliente(conexion, entrada):

    while True:

        mensaje = entrada.readline()

        if mensaje == "":
            print("El servidor cerro la conexion")
            break

        mensaje = mensaje.rstrip("\r\n")

        tipo, contenido = mensaje.split("|", 1)

        if tipo == "ENTRADA":

            coord = input(contenido)
            coord = coord.strip().upper()

            enviar(conexion, coord)

        elif tipo == "MENSAJE":

            print(contenido)

        elif tipo == "FIN":

            print("\n===== FIN DE LA PARTIDA =====")
            print(contenido)
            break


# Conexion con el servidor
def iniciar_cliente():

    try:

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:

            print("===== CLIENTE BATALLA NAVAL =====")
            print("Conectando al servidor...")

            cliente.connect((HOST, PORT))

            print("Conexion establecida correctamente")

            with cliente.makefile("r", encoding="utf-8") as entrada:

                jugar_cliente(cliente, entrada)

        print("Conexion finalizada")

    except OSError as error:

        print("Error de conexion:", error)


if __name__ == "__main__":
    iniciar_cliente()

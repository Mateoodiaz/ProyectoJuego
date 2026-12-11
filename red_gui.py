
import socket
import threading
import queue
import json


PUERTO = 5000


class ConexionRed:

    def __init__(self):

        self.servidor = None
        self.conexion = None
        self.eventos = queue.Queue()
        self.activo = True
        self.conectado = False
        self.bloqueo = threading.Lock()


    # ======================================
    # CREAR PARTIDA
    # ======================================

    def crear_partida(self, puerto=PUERTO):

        hilo = threading.Thread(
            target=self._servidor,
            args=(puerto,),
            daemon=True
        )

        hilo.start()


    def _servidor(self, puerto):

        try:

            self.servidor = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            self.servidor.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_REUSEADDR,
                1
            )

            self.servidor.bind(("0.0.0.0", puerto))
            self.servidor.listen(1)
            self.servidor.settimeout(1)

            self.eventos.put({
                "tipo": "esperando",
                "mensaje": "Esperando al Jugador 2..."
            })

            while self.activo:

                try:

                    conexion, direccion = self.servidor.accept()

                    self.conexion = conexion
                    self.conectado = True

                    self.eventos.put({
                        "tipo": "conectado",
                        "ip": direccion[0]
                    })

                    self._recibir_mensajes()
                    break

                except socket.timeout:
                    continue

        except OSError as error:

            if self.activo:

                self.eventos.put({
                    "tipo": "error",
                    "mensaje": str(error)
                })

        finally:

            self.cerrar()


    # ======================================
    # UNIRSE A UNA PARTIDA
    # ======================================

    def unirse_partida(self, ip, puerto=PUERTO):

        hilo = threading.Thread(
            target=self._cliente,
            args=(ip, puerto),
            daemon=True
        )

        hilo.start()


    def _cliente(self, ip, puerto):

        try:

            self.conexion = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            self.conexion.settimeout(8)

            self.conexion.connect((ip, puerto))

            if not self.activo:
                self.cerrar()
                return

            self.conexion.settimeout(None)

            self.conectado = True

            self.eventos.put({
                "tipo": "conectado",
                "ip": ip
            })

            self._recibir_mensajes()

        except OSError as error:

            if self.activo:

                self.eventos.put({
                    "tipo": "error",
                    "mensaje": str(error)
                })

        finally:

            self.cerrar()


    # ======================================
    # ENVIAR MENSAJES
    # ======================================

    def enviar(self, datos):

        if not self.conectado:
            return False

        try:

            mensaje = json.dumps(datos) + "\n"

            with self.bloqueo:

                self.conexion.sendall(
                    mensaje.encode("utf-8")
                )

            return True

        except OSError as error:

            if self.activo:

                self.eventos.put({
                    "tipo": "error",
                    "mensaje": str(error)
                })

            self.cerrar()

            return False


    # ======================================
    # RECIBIR MENSAJES
    # ======================================

    def _recibir_mensajes(self):

        try:

            with self.conexion.makefile(
                "r",
                encoding="utf-8"
            ) as entrada:

                while self.activo:

                    mensaje = entrada.readline()

                    if not mensaje:
                        break

                    datos = json.loads(mensaje)

                    if isinstance(datos, dict):

                        self.eventos.put({
                            "tipo": "mensaje",
                            "datos": datos
                        })

        except (OSError, ValueError) as error:

            if self.activo:

                self.eventos.put({
                    "tipo": "error",
                    "mensaje": str(error)
                })

        finally:

            if self.activo:

                self.eventos.put({
                    "tipo": "desconectado",
                    "mensaje": "El otro jugador se desconectó."
                })

            self.conectado = False


    # ======================================
    # CONSULTAR EVENTOS
    # ======================================

    def obtener_eventos(self):

        eventos = []

        while True:

            try:

                eventos.append(
                    self.eventos.get_nowait()
                )

            except queue.Empty:

                break

        return eventos


    # ======================================
    # CERRAR CONEXION
    # ======================================

    def cerrar(self):

        self.activo = False
        self.conectado = False

        if self.conexion is not None:

            try:

                self.conexion.shutdown(
                    socket.SHUT_RDWR
                )

            except OSError:
                pass

            try:

                self.conexion.close()

            except OSError:
                pass

        if self.servidor is not None:

            try:

                self.servidor.close()

            except OSError:
                pass

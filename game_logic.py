
# Proyecto integrador - Fase 4
# Batalla Naval Simplificada
# Equipo Los 404


# DF1 - Crear el estado de un jugador
def crear_jugador():
    return {
        "barcos": [],
        "disparos": [],
        "hundidos": 0
    }


# DF2 - Validar el formato de la coordenada
def validar_coordenada(coord):
    if len(coord) != 2:
        return False

    if not ("A" <= coord[0] <= "D"):
        return False

    if not ("1" <= coord[1] <= "4"):
        return False

    return True


# DF1 - Colocar un barco
def colocar_barco(jugador, coord):
    if not validar_coordenada(coord):
        return "Coordenada invalida"

    if coord in jugador["barcos"]:
        return "Casilla ocupada"

    if len(jugador["barcos"]) >= 3:
        return "Ya tiene tres barcos"

    jugador["barcos"].append(coord)

    return "Barco colocado"


# DF2 - Validar un disparo
def validar_disparo(jugador, coord):
    if not validar_coordenada(coord):
        return "Coordenada invalida"

    if coord in jugador["disparos"]:
        return "Casilla repetida"

    return "Valida"


# DF1 - Procesar el disparo
def procesar_disparo(atacante, rival, coord):
    resultado = validar_disparo(atacante, coord)

    if resultado != "Valida":
        return resultado

    atacante["disparos"].append(coord)

    if coord in rival["barcos"]:
        atacante["hundidos"] += 1
        return "Impacto"

    return "Agua"


# DF3 - Determinar el fin de la partida
def determinar_ganador(jugador1, jugador2):
    if jugador1["hundidos"] == 3 and jugador2["hundidos"] == 3:
        return "Empate"

    elif jugador1["hundidos"] == 3:
        return "Ganador: Jugador 1"

    elif jugador2["hundidos"] == 3:
        return "Ganador: Jugador 2"

    else:
        return "La partida continua"

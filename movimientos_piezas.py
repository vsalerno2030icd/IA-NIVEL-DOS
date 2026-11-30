"""Movimientos para el tablero de listas que utiliza el equipo."""

# Mayúsculas: blancas. Minúsculas: negras. Punto: casilla vacía.
# Las filas y columnas van de 0 a 7; la fila 0 corresponde a la fila 8 del ajedrez.
# turno_ia = True indica negras, incluso en una partida entre dos personas.
# Una jugada se guarda como (fila_origen, columna_origen, fila_destino, columna_destino).


def dentro_del_tablero(fila, columna):
    return 0 <= fila < 8 and 0 <= columna < 8


def es_aliada(pieza, turno_ia):
    if pieza == ".":
        return False
    if turno_ia:
        return pieza.islower()
    return pieza.isupper()


def es_enemiga(pieza, turno_ia):
    if pieza == ".":
        return False
    if turno_ia:
        return pieza.isupper()
    return pieza.islower()


def copiar_tablero(tablero):
    copia = []
    for fila in tablero:
        nueva_fila = []
        for pieza in fila:
            nueva_fila.append(pieza)
        copia.append(nueva_fila)
    return copia


def movimientos_peon(tablero, fila, columna, turno_ia):
    """Avances de una o dos casillas y capturas diagonales, según el color."""
    movimientos = []
    if turno_ia:
        paso = 1
        fila_inicial = 1
    else:
        paso = -1
        fila_inicial = 6

    siguiente_fila = fila + paso
    if dentro_del_tablero(siguiente_fila, columna):
        # El peón avanza si no hay otra pieza delante.
        if tablero[siguiente_fila][columna] == ".":
            movimientos.append((fila, columna, siguiente_fila, columna))
            if fila == fila_inicial and tablero[fila + 2 * paso][columna] == ".":
                movimientos.append((fila, columna, fila + 2 * paso, columna))

        # Para capturar se mueve una casilla en diagonal.
        for cambio_columna in [-1, 1]:
            siguiente_columna = columna + cambio_columna
            if dentro_del_tablero(siguiente_fila, siguiente_columna):
                pieza = tablero[siguiente_fila][siguiente_columna]
                if es_enemiga(pieza, turno_ia):
                    movimientos.append((fila, columna, siguiente_fila, siguiente_columna))
    return movimientos


def movimientos_caballo(tablero, fila, columna, turno_ia):
    """El caballo salta en L y puede pasar por encima de otras piezas."""
    movimientos = []
    saltos = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
              (1, -2), (1, 2), (2, -1), (2, 1)]
    for cambio_fila, cambio_columna in saltos:
        nueva_fila = fila + cambio_fila
        nueva_columna = columna + cambio_columna
        if dentro_del_tablero(nueva_fila, nueva_columna):
            if not es_aliada(tablero[nueva_fila][nueva_columna], turno_ia):
                movimientos.append((fila, columna, nueva_fila, nueva_columna))
    return movimientos


def movimientos_en_direcciones(tablero, fila, columna, turno_ia, direcciones):
    """Recorre cada dirección hasta llegar al borde o encontrar una pieza."""
    movimientos = []
    for cambio_fila, cambio_columna in direcciones:
        nueva_fila = fila + cambio_fila
        nueva_columna = columna + cambio_columna
        while dentro_del_tablero(nueva_fila, nueva_columna):
            pieza = tablero[nueva_fila][nueva_columna]
            if pieza == ".":
                movimientos.append((fila, columna, nueva_fila, nueva_columna))
            elif es_enemiga(pieza, turno_ia):
                movimientos.append((fila, columna, nueva_fila, nueva_columna))
                break  # Se puede capturar, pero no atravesar esa pieza.
            else:
                break  # Una pieza del mismo color bloquea el camino.
            nueva_fila += cambio_fila
            nueva_columna += cambio_columna
    return movimientos


def movimientos_torre(tablero, fila, columna, turno_ia):
    """La torre se mueve por filas y columnas."""
    direcciones = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    return movimientos_en_direcciones(tablero, fila, columna, turno_ia, direcciones)


def movimientos_alfil(tablero, fila, columna, turno_ia):
    """El alfil se mueve por las diagonales."""
    direcciones = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    return movimientos_en_direcciones(tablero, fila, columna, turno_ia, direcciones)


def movimientos_dama(tablero, fila, columna, turno_ia):
    """La dama reúne los movimientos de la torre y el alfil."""
    movimientos = movimientos_torre(tablero, fila, columna, turno_ia)
    movimientos.extend(movimientos_alfil(tablero, fila, columna, turno_ia))
    return movimientos


def movimientos_rey(tablero, fila, columna, turno_ia):
    """Propone los pasos del rey; la seguridad se revisa en la función principal."""
    movimientos = []
    for cambio_fila in [-1, 0, 1]:
        for cambio_columna in [-1, 0, 1]:
            if cambio_fila != 0 or cambio_columna != 0:
                nueva_fila = fila + cambio_fila
                nueva_columna = columna + cambio_columna
                if dentro_del_tablero(nueva_fila, nueva_columna):
                    if not es_aliada(tablero[nueva_fila][nueva_columna], turno_ia):
                        movimientos.append((fila, columna, nueva_fila, nueva_columna))
    return movimientos


def obtener_movimientos_basicos(tablero, fila, columna, turno_ia=True):
    """Revisa cómo se mueve la pieza, sin comprobar todavía la seguridad del rey."""
    if not dentro_del_tablero(fila, columna):
        return []
    if not es_aliada(tablero[fila][columna], turno_ia):
        return []

    pieza = tablero[fila][columna].lower()
    if pieza == "p":
        return movimientos_peon(tablero, fila, columna, turno_ia)
    elif pieza == "c":
        return movimientos_caballo(tablero, fila, columna, turno_ia)
    elif pieza == "t":
        return movimientos_torre(tablero, fila, columna, turno_ia)
    elif pieza == "a":
        return movimientos_alfil(tablero, fila, columna, turno_ia)
    elif pieza == "d":
        return movimientos_dama(tablero, fila, columna, turno_ia)
    elif pieza == "r":
        return movimientos_rey(tablero, fila, columna, turno_ia)
    return []


def pieza_ataca_casilla(tablero, fila, columna, fila_destino, columna_destino):
    """Comprueba ataques, incluso a casillas vacías o protegidas por una aliada."""
    if not dentro_del_tablero(fila, columna):
        return False
    if not dentro_del_tablero(fila_destino, columna_destino):
        return False
    if fila == fila_destino and columna == columna_destino:
        return False

    pieza = tablero[fila][columna]
    tipo = pieza.lower()
    cambio_fila = fila_destino - fila
    cambio_columna = columna_destino - columna

    # Un peón amenaza diagonales aunque estén vacías; nunca amenaza de frente.
    if tipo == "p":
        if pieza.islower():
            paso = 1
        else:
            paso = -1
        return cambio_fila == paso and abs(cambio_columna) == 1
    elif tipo == "c":
        salto_vertical = abs(cambio_fila) == 2 and abs(cambio_columna) == 1
        salto_horizontal = abs(cambio_fila) == 1 and abs(cambio_columna) == 2
        return salto_vertical or salto_horizontal
    elif tipo == "r":
        return abs(cambio_fila) <= 1 and abs(cambio_columna) <= 1

    misma_recta = cambio_fila == 0 or cambio_columna == 0
    misma_diagonal = abs(cambio_fila) == abs(cambio_columna)
    if tipo == "t":
        direccion_valida = misma_recta
    elif tipo == "a":
        direccion_valida = misma_diagonal
    elif tipo == "d":
        direccion_valida = misma_recta or misma_diagonal
    else:
        return False

    if not direccion_valida:
        return False

    paso_fila = 0
    if cambio_fila > 0:
        paso_fila = 1
    elif cambio_fila < 0:
        paso_fila = -1
    paso_columna = 0
    if cambio_columna > 0:
        paso_columna = 1
    elif cambio_columna < 0:
        paso_columna = -1

    nueva_fila = fila + paso_fila
    nueva_columna = columna + paso_columna
    while nueva_fila != fila_destino or nueva_columna != columna_destino:
        if tablero[nueva_fila][nueva_columna] != ".":
            return False
        nueva_fila += paso_fila
        nueva_columna += paso_columna
    return True


def casilla_atacada(tablero, fila, columna, turno_ia):
    """turno_ia indica el color de las piezas que atacan."""
    for fila_origen in range(8):
        for columna_origen in range(8):
            pieza = tablero[fila_origen][columna_origen]
            if es_aliada(pieza, turno_ia):
                if pieza_ataca_casilla(tablero, fila_origen, columna_origen, fila, columna):
                    return True
    return False


def buscar_rey(tablero, bando_objetivo):
    if bando_objetivo == "negras":
        rey = "r"
    else:
        rey = "R"
    for fila in range(8):
        for columna in range(8):
            if tablero[fila][columna] == rey:
                return (fila, columna)
    return None


def piezas_amenazando_rey(tablero, bando_rey):
    amenazas = []
    posicion_rey = buscar_rey(tablero, bando_rey)
    if posicion_rey is None:
        return amenazas

    fila_rey, columna_rey = posicion_rey
    atacan_negras = bando_rey == "blancas"
    for fila in range(8):
        for columna in range(8):
            pieza = tablero[fila][columna]
            if es_aliada(pieza, atacan_negras):
                if pieza_ataca_casilla(tablero, fila, columna, fila_rey, columna_rey):
                    amenazas.append((pieza, fila, columna))
    return amenazas


def rey_en_jaque(tablero, turno_ia):
    if turno_ia:
        bando = "negras"
    else:
        bando = "blancas"
    posicion_rey = buscar_rey(tablero, bando)
    if posicion_rey is None:
        return True  # Sin rey propio, el tablero no permite jugadas legales.
    fila, columna = posicion_rey
    return casilla_atacada(tablero, fila, columna, not turno_ia)


def ejecutar_movimiento(tablero, jugada):
    """Modifica el tablero. La jugada debe haberse validado antes de llamar aquí."""
    fila_origen, columna_origen, fila_destino, columna_destino = jugada
    pieza = tablero[fila_origen][columna_origen]
    # Conservamos la coronación automática a dama de la versión del equipo.
    if pieza == "P" and fila_destino == 0:
        pieza = "D"
    elif pieza == "p" and fila_destino == 7:
        pieza = "d"
    tablero[fila_destino][columna_destino] = pieza
    tablero[fila_origen][columna_origen] = "."


def obtener_movimientos_pieza(tablero, f, c, turno_ia=True):
    """Devuelve jugadas que respetan el movimiento y dejan a salvo al rey propio."""
    movimientos_legales = []
    movimientos_basicos = obtener_movimientos_basicos(tablero, f, c, turno_ia)
    for jugada in movimientos_basicos:
        fila_origen, columna_origen, fila_destino, columna_destino = jugada
        # El rey se amenaza para dar jaque; la partida termina con jaque mate.
        if tablero[fila_destino][columna_destino].lower() != "r":
            copia = copiar_tablero(tablero)
            ejecutar_movimiento(copia, jugada)
            if not rey_en_jaque(copia, turno_ia):
                movimientos_legales.append(jugada)
    return movimientos_legales

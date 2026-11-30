# Ajedrez en Python

El programa utiliza un tablero de listas y permite jugar contra otra persona
o contra los dos niveles de IA del equipo.

## Ejecutar en Visual Studio Code

Abre la carpeta del repositorio en VS Code y ejecuta
`prueba02_ajedrez_2.py` con Python 3. También puedes usar la terminal:

```powershell
python prueba02_ajedrez_2.py
```

`movimientos_piezas.py` debe estar en la misma carpeta. El juego utiliza la
biblioteca estándar de Python y no requiere instalar paquetes adicionales.

Puedes escribir jugadas como `e2 e4`, `peon e4`, `p e4` o `caballo c3`.
Cuando dos piezas puedan llegar al mismo destino, indica origen y destino.
Escribe `salir` para volver al menú.

## Aporte de movimientos

`movimientos_piezas.py` contiene las reglas que consultan tanto el jugador
como los bots. `prueba02_ajedrez_2.py` importa esas funciones y conserva el
tablero, el menú y las estrategias de IA del equipo.

| Función | Regla principal |
| --- | --- |
| `movimientos_peon` | Avance de una casilla; dos desde el inicio si el camino está libre; captura diagonal. |
| `movimientos_caballo` | Ocho saltos en L, con posibilidad de saltar otras piezas. |
| `movimientos_torre` | Recorrido por filas y columnas. |
| `movimientos_alfil` | Recorrido por diagonales. |
| `movimientos_dama` | Reúne los movimientos de torre y alfil. |
| `movimientos_rey` | Propone pasos de una casilla en las ocho direcciones. |

Estas funciones proponen los movimientos de cada pieza. Para obtener jugadas
legales se usa `obtener_movimientos_pieza`, que también comprueba la
seguridad del rey propio.

Las torres, los alfiles y las damas se detienen al encontrar otra pieza.
Pueden capturar una enemiga, pero no atravesarla ni capturar una aliada.

### Representación y uso

El tablero es una lista de ocho listas de ocho elementos. Las mayúsculas
representan blancas; las minúsculas, negras; el punto, una casilla vacía.
Los índices van de 0 a 7: e2 corresponde a `[6][4]` y e4 a `[4][4]`.

Una jugada se guarda como una tupla:

```python
(fila_origen, columna_origen, fila_destino, columna_destino)
```

Se conservó `turno_ia` como nombre del parámetro para facilitar la integración:
`False` significa blancas y `True` significa negras, también en el modo de
dos jugadores.

```python
from prueba02_ajedrez_2 import crear_tablero
from movimientos_piezas import obtener_movimientos_pieza, ejecutar_movimiento

tablero = crear_tablero()
opciones = obtener_movimientos_pieza(tablero, 6, 4, turno_ia=False)
jugada = (6, 4, 4, 4)

if jugada in opciones:
    ejecutar_movimiento(tablero, jugada)
```

`ejecutar_movimiento` modifica el tablero y debe recibir una jugada que ya
haya sido validada. Para consultar opciones sin modificar la partida,
`obtener_movimientos_pieza` simula cada propuesta en una copia del tablero.
Solo acepta las que dejan a salvo al rey y descarta la captura del rey rival.
La partida puede terminar por jaque mate o por ahogado.

Las amenazas se comprueban con `pieza_ataca_casilla`. Un peón amenaza en
diagonal aunque esa casilla esté vacía; su avance de frente no es un ataque.
Separar esa comprobación permite detectar el jaque sin tratar la captura
del rey como una jugada permitida.

### Corrida en frío: e2 a e4

| Paso | Valor o resultado |
| --- | --- |
| Consultar e2 | `fila=6`, `columna=4`, pieza `P`. |
| Elegir sentido | Blancas: `paso=-1`, `fila_inicial=6`. |
| Avance simple | e3, `[5][4]`, está vacía: se agrega `(6, 4, 5, 4)`. |
| Avance doble | e4, `[4][4]`, está vacía y el peón está en su fila inicial: se agrega `(6, 4, 4, 4)`. |
| Capturas | d3 y f3 están vacías: no se agregan capturas. |
| Revisar seguridad | Se simula cada avance y se comprueba que el rey blanco quede a salvo. |
| Ejecutar e2 a e4 | `[6][4]` queda con `"."` y `[4][4]` queda con `"P"`. |

El módulo usa funciones, parámetros, listas anidadas, tuplas, condicionales,
ciclos `for` y `while`, `break`, `append`, `extend`, `range` y `abs`.

## Alcance de las reglas

Incluye los movimientos normales de las seis piezas, bloqueos, capturas,
comprobación de jaque, jaque mate y tablas por ahogado. Conserva la
coronación automática a dama del programa original.

No incluye enroque, captura al paso, elección de otra pieza al coronar ni
otras causas de tablas. Estas reglas especiales tampoco estaban
implementadas en las dos versiones recibidas del equipo.

## Pruebas

`test_movimientos.py` contiene pruebas de apoyo separadas del juego:

```powershell
python -m unittest -v test_movimientos
```

Las 32 pruebas verifican movimientos de blancas y negras, bloqueos,
capturas, coronación, protección del rey, jaque mate, ahogado, entrada de
jugadas y partidas por consola con ambos bots. También verifican los
conteos de 20, 400 y 8902 secuencias desde la posición inicial a uno, dos
y tres medios turnos, respectivamente.

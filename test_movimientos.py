"""Pruebas de apoyo. Este archivo no forma parte del código del jugador o la IA."""

import contextlib
import io
import unittest
from unittest.mock import patch

import prueba02_ajedrez_2 as juego
import movimientos_piezas as movimientos


def tablero_con_piezas(piezas):
    tablero = [["."] * 8 for _ in range(8)]
    for casilla, pieza in piezas.items():
        fila, columna = juego.notacion_a_coord(casilla)
        tablero[fila][columna] = pieza
    return tablero


def destinos(tablero, origen, negras=False, basicos=False):
    fila, columna = juego.notacion_a_coord(origen)
    funcion = movimientos.obtener_movimientos_pieza
    if basicos:
        funcion = movimientos.obtener_movimientos_basicos
    return {juego.coord_a_notacion(f, c)
            for _, _, f, c in funcion(tablero, fila, columna, negras)}


def todas_las_jugadas(tablero, negras):
    jugadas = []
    for fila in range(8):
        for columna in range(8):
            jugadas.extend(movimientos.obtener_movimientos_pieza(tablero, fila, columna, negras))
    return jugadas


class PruebasMovimientos(unittest.TestCase):
    def test_posicion_inicial_veinte_jugadas_por_color(self):
        for negras in (False, True):
            self.assertEqual(len(todas_las_jugadas(juego.crear_tablero(), negras)), 20)

    def test_arbol_inicial_hasta_tres_medios_turnos(self):
        def contar(tablero, negras, profundidad):
            if profundidad == 0:
                return 1
            total = 0
            for jugada in todas_las_jugadas(tablero, negras):
                copia = movimientos.copiar_tablero(tablero)
                movimientos.ejecutar_movimiento(copia, jugada)
                total += contar(copia, not negras, profundidad - 1)
            return total

        for profundidad, esperado in ((1, 20), (2, 400), (3, 8902)):
            self.assertEqual(contar(juego.crear_tablero(), False, profundidad), esperado)

    def test_peones_avanzan_en_sentidos_opuestos(self):
        tablero = juego.crear_tablero()
        self.assertEqual(destinos(tablero, "e2"), {"e3", "e4"})
        self.assertEqual(destinos(tablero, "e7", True), {"e6", "e5"})

    def test_peon_bloqueado_no_avanza_ni_salta(self):
        tablero = tablero_con_piezas({"e2": "P", "e3": "c", "e1": "R", "a8": "r"})
        self.assertEqual(destinos(tablero, "e2"), set())

    def test_peon_con_segunda_casilla_ocupada_solo_avanza_una(self):
        tablero = tablero_con_piezas({"e2": "P", "e4": "c", "e1": "R", "a8": "r"})
        self.assertEqual(destinos(tablero, "e2"), {"e3"})

    def test_peon_fuera_del_inicio_no_avanza_dos(self):
        tablero = tablero_con_piezas({"e3": "P", "e1": "R", "a8": "r"})
        self.assertEqual(destinos(tablero, "e3"), {"e4"})

    def test_peon_captura_en_diagonal_sin_capturar_de_frente(self):
        tablero = tablero_con_piezas({"e4": "P", "d5": "c", "e5": "p", "f5": "A"})
        self.assertEqual(destinos(tablero, "e4", basicos=True), {"d5"})
        tablero = tablero_con_piezas({"e5": "p", "d4": "C", "e4": "P", "f4": "a"})
        self.assertEqual(destinos(tablero, "e5", True, True), {"d4"})

    def test_peones_en_los_bordes_no_salen_del_tablero(self):
        for casilla, pieza, negras in (("a8", "P", False), ("h1", "p", True)):
            tablero = tablero_con_piezas({casilla: pieza})
            self.assertEqual(destinos(tablero, casilla, negras, True), set())

    def test_caballo_salta_y_no_captura_aliadas(self):
        tablero = juego.crear_tablero()
        self.assertEqual(destinos(tablero, "b1"), {"a3", "c3"})
        tablero = tablero_con_piezas({"d4": "C", "c6": "P", "e6": "p"})
        self.assertEqual(destinos(tablero, "d4", basicos=True),
                         {"b3", "b5", "c2", "e2", "e6", "f3", "f5"})

    def test_torre_se_detiene_ante_aliadas_y_despues_de_capturar(self):
        tablero = tablero_con_piezas({"d4": "T", "d6": "P", "f4": "p"})
        self.assertEqual(destinos(tablero, "d4", basicos=True),
                         {"d5", "d3", "d2", "d1", "c4", "b4", "a4", "e4", "f4"})

    def test_alfil_se_detiene_ante_aliadas_y_despues_de_capturar(self):
        tablero = tablero_con_piezas({"d4": "A", "f6": "P", "b6": "p"})
        self.assertEqual(destinos(tablero, "d4", basicos=True),
                         {"e5", "c5", "b6", "c3", "b2", "a1", "e3", "f2", "g1"})

    def test_dama_combina_rectas_y_diagonales(self):
        tablero = tablero_con_piezas({"d4": "D"})
        opciones = destinos(tablero, "d4", basicos=True)
        self.assertEqual(len(opciones), 27)
        self.assertTrue({"d8", "h4", "a1", "h8", "a7", "g1"} <= opciones)
        self.assertNotIn("e6", opciones)

    def test_rey_avanza_una_casilla_y_respeta_el_borde(self):
        tablero = tablero_con_piezas({"a1": "R"})
        self.assertEqual(destinos(tablero, "a1", basicos=True), {"a2", "b1", "b2"})
        tablero = tablero_con_piezas({"d4": "R"})
        self.assertEqual(len(destinos(tablero, "d4", basicos=True)), 8)

    def test_coordenadas_invalidas_casillas_vacias_y_turno_ajeno(self):
        tablero = juego.crear_tablero()
        for fila, columna in ((-1, 0), (8, 0), (0, -1), (0, 8), (3, 3), (0, 0)):
            self.assertEqual(movimientos.obtener_movimientos_pieza(tablero, fila, columna, False), [])

    def test_copia_no_comparte_filas_y_consulta_no_modifica_tablero(self):
        tablero = juego.crear_tablero()
        original = movimientos.copiar_tablero(tablero)
        todas_las_jugadas(tablero, False)
        self.assertEqual(tablero, original)
        copia = movimientos.copiar_tablero(tablero)
        movimientos.ejecutar_movimiento(copia, (6, 4, 4, 4))
        self.assertEqual(tablero[6][4], "P")
        self.assertEqual(copia[6][4], ".")
        self.assertEqual(copia[4][4], "P")

    def test_coronacion_de_ambos_colores_incluso_capturando(self):
        for origen, destino, piezas, esperado in (
            ("a7", "a8", {"a7": "P"}, "D"),
            ("a2", "a1", {"a2": "p"}, "d"),
            ("a7", "b8", {"a7": "P", "b8": "t"}, "D"),
            ("a2", "b1", {"a2": "p", "b1": "T"}, "d"),
        ):
            tablero = tablero_con_piezas(piezas)
            jugada = juego.notacion_a_coord(origen) + juego.notacion_a_coord(destino)
            movimientos.ejecutar_movimiento(tablero, jugada)
            fila, columna = juego.notacion_a_coord(destino)
            self.assertEqual(tablero[fila][columna], esperado)

    def test_peon_amenaza_diagonales_vacias_y_no_el_frente(self):
        for origen, pieza, negras, diagonales, frente in (
            ("e4", "P", False, ("d5", "f5"), "e5"),
            ("e5", "p", True, ("d4", "f4"), "e4"),
        ):
            tablero = tablero_con_piezas({origen: pieza})
            for casilla in diagonales:
                self.assertTrue(movimientos.casilla_atacada(tablero, *juego.notacion_a_coord(casilla), negras))
            self.assertFalse(movimientos.casilla_atacada(tablero, *juego.notacion_a_coord(frente), negras))

    def test_piezas_protegidas_y_camino_bloqueado(self):
        tablero = tablero_con_piezas({"d4": "T", "d6": "P"})
        self.assertTrue(movimientos.casilla_atacada(tablero, *juego.notacion_a_coord("d6"), False))
        self.assertFalse(movimientos.casilla_atacada(tablero, *juego.notacion_a_coord("d7"), False))

    def test_pieza_clavada_no_puede_descubrir_al_rey(self):
        tablero = tablero_con_piezas({"e1": "R", "e2": "T", "e8": "t", "a8": "r"})
        opciones = destinos(tablero, "e2")
        self.assertNotIn("f2", opciones)
        self.assertIn("e3", opciones)
        self.assertIn("e8", opciones)

    def test_en_jaque_se_puede_interponer_una_pieza(self):
        tablero = tablero_con_piezas({"e1": "R", "d2": "A", "e8": "t", "a8": "r"})
        self.assertTrue(movimientos.rey_en_jaque(tablero, False))
        self.assertEqual(destinos(tablero, "d2"), {"e3"})

    def test_rey_no_entra_en_diagonal_de_peon_ni_junto_al_otro_rey(self):
        tablero = tablero_con_piezas({"e3": "R", "e5": "p", "a8": "r"})
        self.assertNotIn("d4", destinos(tablero, "e3"))
        self.assertNotIn("f4", destinos(tablero, "e3"))
        self.assertIn("e4", destinos(tablero, "e3"))
        tablero = tablero_con_piezas({"e1": "R", "e3": "r"})
        self.assertFalse({"d2", "e2", "f2"} & destinos(tablero, "e1"))

    def test_rey_no_captura_pieza_protegida(self):
        tablero = tablero_con_piezas({"e1": "R", "e2": "t", "e8": "t", "a8": "r"})
        self.assertNotIn("e2", destinos(tablero, "e1"))

    def test_se_detecta_jaque_sin_permitir_capturar_al_rey(self):
        tablero = tablero_con_piezas({"a1": "R", "e1": "T", "e8": "r"})
        self.assertEqual(movimientos.piezas_amenazando_rey(tablero, "negras"), [("T", 7, 4)])
        self.assertNotIn("e8", destinos(tablero, "e1"))

    def test_ataques_de_piezas_clavadas_tambien_limitan_al_rey(self):
        tablero = tablero_con_piezas({"c4": "R", "e1": "T", "e7": "c", "e8": "r"})
        self.assertEqual(destinos(tablero, "e7", True), set())
        self.assertNotIn("d5", destinos(tablero, "c4"))

    def test_entradas_con_nombres_abreviaturas_y_coordenadas(self):
        for texto in ("peon e4", "peón e4", "p e4", "e2 e4", "p e2 e4", " E2 -> E4 ", "e4"):
            jugada, error = juego.resolver_jugada_ajedrez(juego.crear_tablero(), False, texto)
            self.assertIsNone(error, texto)
            self.assertEqual(jugada, (6, 4, 4, 4), texto)
        for texto, esperado in (("c c3", (7, 1, 5, 2)), ("caballo c3", (7, 1, 5, 2))):
            self.assertEqual(juego.resolver_jugada_ajedrez(juego.crear_tablero(), False, texto), (esperado, None))
        tablero = tablero_con_piezas({"c1": "A", "e1": "R", "a8": "r"})
        self.assertEqual(juego.resolver_jugada_ajedrez(tablero, False, "a e3"), ((7, 2, 5, 4), None))

    def test_entrada_invalida_ambigua_o_que_deja_al_rey_en_jaque(self):
        for texto in ("", "z9", "e2 e5", "e7 e5", "torre e2 e4"):
            jugada, error = juego.resolver_jugada_ajedrez(juego.crear_tablero(), False, texto)
            self.assertIsNone(jugada, texto)
            self.assertTrue(error, texto)
        tablero = tablero_con_piezas({"a1": "T", "h1": "T", "e2": "R", "a8": "r"})
        jugada, error = juego.resolver_jugada_ajedrez(tablero, False, "torre d1")
        self.assertIsNone(jugada)
        self.assertIn("Varias", error)
        tablero = tablero_con_piezas({"e1": "R", "e2": "T", "e8": "t", "a8": "r"})
        self.assertIsNone(juego.resolver_jugada_ajedrez(tablero, False, "e2 f2")[0])

    def test_jaque_mate_del_loco_y_estado_de_partida(self):
        tablero = juego.crear_tablero()
        for negras, texto in ((False, "f2 f3"), (True, "e7 e5"), (False, "g2 g4"), (True, "d8 h4")):
            jugada, error = juego.resolver_jugada_ajedrez(tablero, negras, texto)
            self.assertIsNone(error)
            movimientos.ejecutar_movimiento(tablero, jugada)
        self.assertTrue(movimientos.rey_en_jaque(tablero, False))
        self.assertEqual(todas_las_jugadas(tablero, False), [])
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(juego.evaluar_estado_turno(tablero, False, "pvp", None))
        self.assertIn("JAQUE MATE", salida.getvalue())

    def test_ahogado_es_tablas(self):
        tablero = tablero_con_piezas({"a8": "r", "b6": "D", "c6": "R"})
        self.assertFalse(movimientos.rey_en_jaque(tablero, True))
        self.assertEqual(todas_las_jugadas(tablero, True), [])
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            self.assertTrue(juego.evaluar_estado_turno(tablero, True, "bot", juego.BOTS_DISPONIBLES["1"]))
        self.assertIn("AHOGADO / TABLAS", salida.getvalue())

    def test_ambos_bots_respetan_el_jaque_sin_modificar_el_tablero(self):
        tablero = tablero_con_piezas({"a1": "R", "e1": "T", "e8": "r", "b7": "p"})
        original = movimientos.copiar_tablero(tablero)
        legales = todas_las_jugadas(tablero, True)
        self.assertTrue(legales)
        for funcion in (juego.ia_nivel_1, juego.ia_nivel_2):
            self.assertIn(funcion(tablero), legales)
            self.assertEqual(tablero, original)

    def test_ambos_bots_devuelven_none_sin_jugadas(self):
        for dama in ("b6", "b7"):
            tablero = tablero_con_piezas({"a8": "r", dama: "D", "c6": "R"})
            for funcion in (juego.ia_nivel_1, juego.ia_nivel_2):
                self.assertIsNone(funcion(tablero))

    def test_partida_pvp_completa_por_consola(self):
        salida = io.StringIO()
        with patch("builtins.input", side_effect=["f2 f3", "e7 e5", "g2 g4", "d8 h4"]):
            with contextlib.redirect_stdout(salida):
                juego.jugar_partida("pvp")
        self.assertIn("JAQUE MATE", salida.getvalue())
        self.assertIn("Gana Negras", salida.getvalue())

    def test_menu_y_partida_con_cada_bot(self):
        for nivel in ("1", "2"):
            salida = io.StringIO()
            with patch("builtins.input", side_effect=["2", nivel, "p e4", "salir", "3"]):
                with contextlib.redirect_stdout(salida):
                    juego.mostrar_menu()
            self.assertIn("movió", salida.getvalue())
            self.assertIn("Hasta luego", salida.getvalue())


if __name__ == "__main__":
    unittest.main()

# ==============================================================================
# Universidad Nacional Autónoma de México
# Facultad de Ingeniería - Ingeniería en Computación
# Inteligencia Artificial - Grupo 01
#
# Nombre: videojuego.py - Integración del proyecto final "Escape del laberinto"
#
# Autores:
# - Carlos Roberto Vázquez Villegas
# - Leonardo González García
#
# Descripción:
# Organiza la ejecución por turnos de los 3 niveles del juego en un tablero de
# 10x10 celdas:
#   - Nivel 1: Agente perseguidor con Búsqueda A* (nivel1.py)
#   - Nivel 2: Agente perseguidor con Búsqueda Adversarial con Minimax (nivel2.py)
#   - Nivel 3: Agente guardián basado en Conocimiento Lógico (nivel3.py)
# ==============================================================================

# Importamos los módulos desarrollados para cada nivel del videjuego
from nivel1 import *
from nivel2 import *
from nivel3 import *

# ------------------------------------------------------------------------------
# 1. VISUALIZACIÓN EN CONSOLA
# ------------------------------------------------------------------------------

# Imprime el tablero 10x10 en consola: (1,1) es la esquina inferior izquierda y (10,10) la superior derecha 
def mostrar_tablero(ancho, alto, pos_jugador, pos_agente, pos_meta, muros):
    print("\n" + "=" * 25)

    for y in range(alto, 0, -1):
        fila = ""

        for x in range(1, ancho + 1):
            pos = (x, y)

            if pos == pos_jugador and pos == pos_agente:
                fila += "X "  # Captura
            elif pos == pos_jugador:
                fila += "P "  # Jugador
            elif pos == pos_agente:
                fila += "G "  # Agente perseguidor
            elif pos == pos_meta:
                fila += "E "  # Salida / Meta
            elif pos in muros:
                fila += "# "  # Obstáculo
            else:
                fila += ". "  # Celda libre

        print(fila)

    print("=" * 25)

# ------------------------------------------------------------------------------
# 2. CONTROL DEL JUGADOR HUMANO
# ------------------------------------------------------------------------------
# Solicita la dirección al usuario (W/A/S/D) y valida que el movimiento sea legal
def obtener_movimiento_jugador(pos_jugador, ancho, alto, muros):
    movimientos = {
        'w': (0, 1),   # Arriba
        's': (0, -1),  # Abajo
        'a': (-1, 0),  # Izquierda
        'd': (1, 0)    # Derecha
    }

    x, y = pos_jugador

    while True:
        entrada = input(
            "Tu turno (W=Arriba, S=Abajo, A=Izquierda, D=Derecha): "
        ).strip().lower()

        if entrada in movimientos:
            dx, dy = movimientos[entrada]
            nueva_pos = (x + dx, y + dy)

            # Validamos límites del tablero 10x10 y que no sea un muro
            nx, ny = nueva_pos

            if (
                1 <= nx <= ancho
                and 1 <= ny <= alto
                and nueva_pos not in muros
            ):
                return nueva_pos
            else:
                print("Movimiento inválido: choca con un muro o sale del tablero.")
        else:
            print("Tecla no válida. Usa W, A, S o D.")

# ------------------------------------------------------------------------------
# 3. BUCLE PRINCIPAL DE UN NIVEL
# ------------------------------------------------------------------------------
# Administra el flujo de partida por turnos para un nivel específico
def jugar_nivel(num_nivel, pos_inicial_agente, mapa_config):
    ancho = 10
    alto = 10
    pos_jugador = (1, 1)
    pos_meta = (10, 10)
    pos_agente = pos_inicial_agente
    muros = mapa_config["muros"]

    # 1. Definimos la función sucesora vinculada a los muros de este nivel 
    def sucesor_fn_nivel(estado): 
        return sucesor_fn(estado, muros)

    # 2. Construimos el problema para pasarlo a A* y Minimax 
    problema = { 
        "ancho": ancho, 
        "alto": alto, 
        "muros": muros, 
        "funcion_sucesora": sucesor_fn_nivel, 
        "costo_accion": lambda e, a, es: 1 
    }

    # Estado específico para Nivel 3 (patrullaje)
    idx_patrulla = 0

    print(f"\n==========================================")
    print(f" INICIANDO NIVEL {num_nivel}")
    print(f"==========================================")

    turno = 1

    while True:
        print(f"\n--- Turno {turno} ---")

        mostrar_tablero(
            ancho, alto, pos_jugador, pos_agente, pos_meta, muros
        )

        # -----------------------------------------------------
        # TURNO DEL JUGADOR
        # -----------------------------------------------------
        pos_jugador = obtener_movimiento_jugador(
            pos_jugador, ancho, alto, muros
        )

        # Comprobamos si el jugador llegó a la meta
        if pos_jugador == pos_meta:
            mostrar_tablero(
                ancho, alto, pos_jugador, pos_agente, pos_meta, muros
            )
            print(f"\n¡Felicidades! Has superado el Nivel {num_nivel}.")
            return True

        # Comprobamos si el jugador se movió a la celda del agente (suicidio/captura)
        if pos_jugador == pos_agente:
            mostrar_tablero(
                ancho, alto, pos_jugador, pos_agente, pos_meta, muros
            )
            print(
                f"\nEL AGENTE TE HA CAPTURADO. HAS PERDIDO EN EL NIVEL {num_nivel}."
            )
            return False

        # -----------------------------------------------------
        # TURNO DEL AGENTE PERSEGUIDOR
        # -----------------------------------------------------
        if num_nivel == 1:
            # Nivel 1: Algoritmo A*
            pos_agente = obtener_siguiente_paso_a_estrella(
                problema, pos_agente, pos_jugador
            )

        elif num_nivel == 2:
            # Nivel 2: Minimax con Poda Alfa-Beta
            estado_juego = {
                "pos_agente": pos_agente,
                "pos_jugador": pos_jugador
            }
            pos_agente = obtener_movimiento_minimax(
                estado_juego, problema, profundidad_max=4
            )

        elif num_nivel == 3:
            # Nivel 3: Agente Lógico (Patrullaje + Inferencia)
            pos_agente, idx_patrulla = turno_agente_nivel3(
                pos_agente, idx_patrulla, pos_jugador, muros
            )

        # Comprobamos si el agente capturó al jugador
        if pos_agente == pos_jugador:
            mostrar_tablero(
                ancho, alto, pos_jugador, pos_agente, pos_meta, muros
            )
            print(
                f"\nEL AGENTE TE HA CAPTURADO. HAS PERDIDO EN EL NIVEL {num_nivel}."
            )
            return False

        turno += 1

# ------------------------------------------------------------------------------
# 4. SECUENCIA CONSECUTIVA DEL JUEGO
# ------------------------------------------------------------------------------

# Define los escenarios y ejecuta la secuencia fija de los tres niveles
def ejecutar_videojuego():

    # Definición correcta de obstáculos según el Anexo de IA-PF.pdf
    escenarios = {
        1: {
            "pos_agente": (8, 10),
            "muros": {
                (5, 10), (6, 9), (3, 8), (7, 7), (4, 6),
                (6, 5), (7, 5), (3, 4), (4, 4), (7, 3),
                (4, 2), (7, 2), (4, 1)
            }
        },
        2: {
            "pos_agente": (7, 10),
            "muros": {
                (2, 9), (3, 9), (7, 9), (4, 8), (7, 8),
                (2, 7), (4, 7), (2, 6), (6, 6), (7, 6),
                (4, 5), (1, 4), (2, 4), (4, 4), (6, 4),
                (7, 4), (8, 4), (4, 3), (2, 2), (3, 2),
                (6, 2), (9, 2), (6, 1)
            }
        },
        3: {
            "pos_agente": (8, 9),
            "muros": {
                (7, 10), (7, 9), (5, 8), (7, 7), (4, 6),
                (6, 5), (2, 4), (3, 4), (6, 4), (6, 3),
                (3, 2), (4, 2)
            }
        }
    }

    print("==========================================")
    print(" PROYECTO FINAL IA: ESCAPE DEL LABERINTO")
    print("==========================================")

    # Secuencia fija de los tres niveles
    for nivel in [1, 2, 3]:
        exito = jugar_nivel(
            nivel,
            escenarios[nivel]["pos_agente"],
            escenarios[nivel]
        )

        if not exito:
            print("\nJuego Terminado. Debes reiniciar desde el Nivel 1 para ganar.")
            return

    print(
        "\n¡HAS COMPLETADO LOS TRES NIVELES CONSECUTIVAMENTE! ¡VICTORIA TOTAL!"
    )

# Punto de entrada para ejecutar el videojuego desde consola
if __name__ == "__main__":
    ejecutar_videojuego()
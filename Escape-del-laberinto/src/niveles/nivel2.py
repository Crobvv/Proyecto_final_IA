# ==============================================================================
# Universidad Nacional Autónoma de México
# Facultad de Ingeniería - Ingeniería en Computación
# Inteligencia Artificial - Grupo 01
#
# Nombre: nivel2.py 
#
# Autores:
# - Carlos Roberto Vázquez Villegas
# - Leonardo González García
#
# Descripción:
# Implementa el algoritmo de búsqueda adversarial Minimax con Poda Alfa-Beta
# y Profundidad Limitada (acotada a 4 movimientos). El agente perseguidor (MAX)
# evalúa las posibles respuestas del jugador (MIN) en el tablero 10x10 para 
# interceptarlo antes de que alcance la salida (10, 10).
# ==============================================================================

# ------------------------------------------------------------------------------
# 1.- DEFINICIÓN DEL ENTORNO Y ACCIONES (GRIDWORLD)
# ------------------------------------------------------------------------------

# Movimientos posibles en el tablero con sus desplazamiento en (dx, dy)
acciones = {
    "arriba": (0, 1),
    "abajo": (0, -1),
    "izquierda": (-1, 0),
    "derecha": (1, 0)
}

# Verifica que la posición (x, y) no exceda los limites del tablero 10x10 y no sea un muro
def es_valido(x, y, muros=set(), ancho=10, alto=10):
    return (1 <= x <= ancho and 1 <= y <= alto and (x, y) not in muros)

# Genera los movimientos legales y posiciones resultantes desde una casilla dada
def movimientos_validos(posicion, muros=set()):
    x, y = posicion
    validos = []

    for accion, (dx, dy) in acciones.items():
        nx, ny = x + dx, y + dy

        if es_valido(nx, ny, muros):
            validos.append((accion, (nx, ny)))

    return validos

# ------------------------------------------------------------------------------
# 2.- TEST TERMINAL, UTILIDAD Y EVAUACIÓN HEURÍSTICA
# ------------------------------------------------------------------------------

# Determina si el estado acutal del juego es terminal (captura o escape de la meta)
def test_terminal(estado_juego):
    pos_agente = estado_juego["pos_agente"]
    pos_jugador = estado_juego["pos_jugador"]

    return (pos_agente == pos_jugador) or (pos_jugador == (10, 10))

# Asigna el valor numérico de utilidad exacta a un estado terminal
def utilidad(estado_juego):
    pos_agente = estado_juego["pos_agente"]
    pos_jugador = estado_juego["pos_jugador"]

    if pos_agente == pos_jugador:
        return 1000
    elif pos_jugador == (10, 10):
        return -1000
    return 0

# Evalúa heurísticamente los estados no terminales al llegar al límite de profundidad
def eval_estado_persecucion(estado_juego):
    if test_terminal(estado_juego):
        return utilidad(estado_juego)
    
    x_a, y_a = estado_juego["pos_agente"]
    x_j, y_j = estado_juego["pos_jugador"]

    distancia = abs(x_a - x_j) + abs(y_a - y_j)

    # A menor distancia, mayor utilidad para MAX
    return 100 - distancia

# ------------------------------------------------------------------------------
# 3. RECURSIÓN MINIMAX CON PODA ALFA-BETA Y PROFUNDIDAD LIMITADA
# ------------------------------------------------------------------------------

# Calcula el valor máximo que puede asegurar MAX (Agente perseguidor) aplicando poda beta.
def max_valor_ab(estado_juego, alfa, beta, profundidad, problema):

    # Evaluación de estado terminal
    if test_terminal(estado_juego):
        return utilidad(estado_juego)

    # Corte por profundidad límite alcanzada
    if profundidad == 0:
        return eval_estado_persecucion(estado_juego)

    v = -float('inf')
    muros = problema.get("muros", set())

    # Generación y evaluación de alternativas para MAX (Agente perseguidor)
    for accion, pos_sucesor in movimientos_validos(estado_juego["pos_agente"], muros):
        nuevo_estado = {
            "pos_agente": pos_sucesor,
            "pos_jugador": estado_juego["pos_jugador"]
        }

        v = max(v, min_valor_ab(nuevo_estado, alfa, beta, profundidad - 1, problema))

        # Poda Beta
        if v >= beta:
            return v

        alfa = max(alfa, v)

    return v

# Calcula el valor mínimo al que puede aspirar MIN (Jugador humano) aplicando poda alfa.
def min_valor_ab(estado_juego, alfa, beta, profundidad, problema):

    # Evaluación de estado terminal
    if test_terminal(estado_juego):
        return utilidad(estado_juego)

    # Corte por profundidad límite alcanzada
    if profundidad == 0:
        return eval_estado_persecucion(estado_juego)

    v = float('inf')
    muros = problema.get("muros", set())

    # Generación y evaluación de respuestas para MIN (Jugador humano)
    for accion, pos_sucesor in movimientos_validos(estado_juego["pos_jugador"], muros):
        nuevo_estado = {
            "pos_agente": estado_juego["pos_agente"],
            "pos_jugador": pos_sucesor
        }

        v = min(v, max_valor_ab(nuevo_estado, alfa, beta, profundidad - 1, problema))

        # Poda Alfa
        if v <= alfa:
            return v

        beta = min(beta, v)

    return v

# Función de decisión Minimax con Poda Alfa-Beta que selecciona la mejor jugada para MAX.
def decision_alfa_beta_lim(estado_juego, problema, profundidad_max=4):
    alfa = -float('inf')
    beta = float('inf')
    mejor_valor = -float('inf')
    mejor_movimiento = estado_juego["pos_agente"]

    muros = problema.get("muros", set())

    # Evaluación de las opciones inmediatas para MAX (Agente)
    for accion, pos_sucesor in movimientos_validos(estado_juego["pos_agente"], muros):
        nuevo_estado = {
            "pos_agente": pos_sucesor,
            "pos_jugador": estado_juego["pos_jugador"]
        }

        v = min_valor_ab(nuevo_estado, alfa, beta, profundidad_max - 1, problema)

        if v > mejor_valor:
            mejor_valor = v
            mejor_movimiento = pos_sucesor

        alfa = max(alfa, mejor_valor)

    return mejor_movimiento


# ------------------------------------------------------------------------------
# 4. FUNCIÓN PRINCIPAL DE INTERFAZ DEL NIVEL 2
# ------------------------------------------------------------------------------

# Función principal que interactúa con videojuego.py para obtener el siguiente paso del agente.
def obtener_movimiento_minimax(estado_juego, problema, profundidad_max=4):

    # Si el agente ya atrapó al jugador en esta casilla, permanece en su lugar
    if estado_juego["pos_agente"] == estado_juego["pos_jugador"]:
        return estado_juego["pos_agente"]

    # Invoca la función formal decision_alfa_beta_lim de la sección algorítmica
    return decision_alfa_beta_lim(estado_juego, problema, profundidad_max)
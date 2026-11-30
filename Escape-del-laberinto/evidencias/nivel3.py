# ==============================================================================
# Universidad Nacional Autónoma de México
# Facultad de Ingeniería - Ingeniería en Computación
# Inteligencia Artificial - Grupo 01
#
# Nombre: nivel3.py 
#
# Autores:
# - Carlos Roberto Vázquez Villegas
# - Leonardo González García
#
# Descripción:
# Implementa un Agente Basado en Conocimiento con Lógica Proposicional. El
# guardián sigue una ruta  de patrullaje cíclico en el laberinto. En cada 
# turno, escanea mediante sus sensores las casillas adyacentes, construye una 
# Base de Conocimiento (BC) e infiere por comprobación de modelos (Tablas de 
# Verdad - COMPROBAR-TV) si el jugador esta a su alcance para interrumpir la 
# patrulla y capturarlo.
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. MOTOR DE INFERENCIA LÓGICA
# ------------------------------------------------------------------------------

# Operación TELL: Incorpora un nuevo hecho a la Base de Conocimiento mediante conjunción (AND)
def decir(BC, sentencia):
    return lambda m: BC(m) and sentencia(m)

# Genera un modelo parcial extendido asignando un valor booleano a la proposición p
def extender(p, valor, modelo):
    nuevo_modelo = modelo.copy()
    nuevo_modelo[p] = valor
    return nuevo_modelo

# Algoritmo recursivo de comprobación de modelos mediante tablas de verdad
# Verifica si BC |= alfa (si alfa es consecuencia lógica de la Base de Conocimiento)
def comprobar_tv(BC, alfa, simbolos, modelo):
    # Caso base: cuando se ha asignado un valor de verdad a todos los símbolos proposicionales
    if len(simbolos) == 0:
        if BC(modelo):
            return alfa(modelo)
        else:
            return True  # Si la BC es falsa en el modelo, no invalida la implicación

    # Caso recursivo: ramificación de valores de verdad (True y False) para la variable actual
    p = simbolos[0]
    resto = simbolos[1:]

    return (
        comprobar_tv(BC, alfa, resto, extender(p, True, modelo))
        and
        comprobar_tv(BC, alfa, resto, extender(p, False, modelo))
    )

# ------------------------------------------------------------------------------
# 2. DEFINICIÓN DEL ENTORNO Y CASILLAS ADYACENTES
# ------------------------------------------------------------------------------

# Ruta fija de patrullaje cíclico para el guardián en la esquina del laberinto
RUTA_PATRULLA = [(8, 9), (9, 9), (9, 8), (8, 8), (8, 9)]

# Calcula las casillas vecinas transitables dentro del tablero de 10x10 evitando muros
def casillas_adyacentes(pos, ancho=10, alto=10, muros=None):
    if muros is None:
        muros = set()
    x, y = pos
    candidatos = [(x-1, y), (x+1, y), (x, y-1), (x, y+1)]

    return [
        (cx, cy)
        for cx, cy in candidatos
        if 1 <= cx <= ancho
        and 1 <= cy <= alto
        and (cx, cy) not in muros
    ]

# ------------------------------------------------------------------------------
# 3. INFERENCIA LÓGICA DE CAPTURA
# -----------------------------------------------------------------------------

# Deduce mediante inferencia lógica si el jugador se encuentra en una casilla adyacente
def inferir_movimiento_captura(pos_agente, sensores, muros):
    adyacentes = casillas_adyacentes(pos_agente, muros=muros)
    detectadas = [c for c in adyacentes if c in sensores]

    # Si no hay celdas cubiertas por los sensores del agente, no hay inferencia posible
    if not detectadas:
        return None

    # Inicialización de la Base de Conocimiento
    BC = lambda m: True

    # 1. TELL: Construcción de la BC agregando los hechos captados por los sensores
    for celda in detectadas:
        BC = decir(
            BC,
            lambda m, c=celda, val=sensores[celda]: m[f"J_{c[0]}_{c[1]}"] == val
        )

    # Definción formal de los símbolos preposicionales (ej. "J_8_9")
    simbolos = [f"J_{c[0]}_{c[1]}" for c in detectadas]

    # 2. ASK: Verificación de hipótesis mediante comprobación de tablas de verdad
    for celda in detectadas:
        alfa = lambda m, c=celda: m[f"J_{c[0]}_{c[1]}"] == True

        # Si BC |= alfa (BC implica lógicamente que el jugador está en la celda), se confirma la captura
        if comprobar_tv(BC, alfa, simbolos, {}):
            return celda

    return None

# ------------------------------------------------------------------------------
# 4. FUNCIÓN PRINCIPAL Y RUTINA DE PATRULLAJE DEL NIVEL 3
# ------------------------------------------------------------------------------

# Determina el siguiente movimiento del agente lógico combinando inferencia y patrullaje.
def turno_agente_nivel3(pos_agente, idx_patrulla, pos_jugador, muros):
    
    # Genera la percepción sensorial únicamente para las casillas adyacentes al agente
    adyacentes = casillas_adyacentes(pos_agente, muros=muros)
    sensores = {c: (c == pos_jugador) for c in adyacentes}

    # Proceso de inferencia lógica basada en conocimiento
    movimiento_captura = inferir_movimiento_captura(
        pos_agente, sensores, muros
    )

    # Si la inferencia lógica demuestra la ubicación del jugador, interrumpe la patrulla y avanza a capturarlo
    if movimiento_captura is not None:
        return movimiento_captura, idx_patrulla

    # Si la BC no detecta al jugador, continúa con el ciclo de la ruta de patrullaje
    siguiente_idx = (idx_patrulla + 1) % len(RUTA_PATRULLA)
    siguiente_pos = RUTA_PATRULLA[siguiente_idx]

    return siguiente_pos, siguiente_idx
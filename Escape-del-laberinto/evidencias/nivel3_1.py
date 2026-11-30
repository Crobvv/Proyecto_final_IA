from collections import deque

# ==============================================================================
# 1. MOTOR DE INFERENCIA LÓGICA
# ==============================================================================

def decir(BC, sentencia):
    """Incorpora un hecho a la BC mediante conjunción (AND)."""
    return lambda m: BC(m) and sentencia(m)

def extender(p, valor, modelo):
    """Genera un modelo parcial extendido asignando valor a la proposición p."""
    nuevo_modelo = modelo.copy()
    nuevo_modelo[p] = valor
    return nuevo_modelo

def comprobar_tv(BC, alfa, simbolos, modelo):
    """
    Verifica si BC |= alfa (alfa es consecuencia lógica de BC)
    mediante comprobación exhaustiva de modelos (tablas de verdad).
    """
    if len(simbolos) == 0:
        if BC(modelo):
            return alfa(modelo)
        return True  # BC falsa → implicación vaciamente verdadera

    p = simbolos[0]
    resto = simbolos[1:]
    return (
        comprobar_tv(BC, alfa, resto, extender(p, True, modelo))
        and
        comprobar_tv(BC, alfa, resto, extender(p, False, modelo))
    )

# ==============================================================================
# 2. ENTORNO Y MOVIMIENTO
# ==============================================================================

RUTA_PATRULLA = [(8, 9), (9, 9), (9, 8), (8, 8)]
RADIO_PERSECUCION = 3   # Inicia persecución a esta distancia (Manhattan)
DISTANCIA_ABANDONO = 5  # Abandona persecución al superar esta distancia

def casillas_adyacentes(pos, ancho=10, alto=10, muros=None):
    """Casillas vecinas transitables dentro del tablero (1-based)."""
    if muros is None:
        muros = set()
    x, y = pos
    candidatos = [(x-1, y), (x+1, y), (x, y-1), (x, y+1)]
    return [
        (cx, cy) for cx, cy in candidatos
        if 1 <= cx <= ancho and 1 <= cy <= alto
        and (cx, cy) not in muros
    ]

def distancia_manhattan(a, b):
    """Distancia Manhattan entre dos posiciones."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def bfs_siguiente_paso(origen, destino, muros, ancho=10, alto=10):
    """
    Devuelve la siguiente casilla en la ruta más corta de origen a destino
    usando BFS. Devuelve None si no hay ruta alcanzable.
    """
    if origen == destino:
        return destino
    visitados = {origen}
    cola = deque([origen])
    padre = {origen: None}

    while cola:
        pos = cola.popleft()
        for vec in casillas_adyacentes(pos, ancho, alto, muros):
            if vec not in visitados:
                visitados.add(vec)
                padre[vec] = pos
                if vec == destino:
                    # Reconstruir hacia atrás hasta el primer paso desde origen
                    while padre[vec] != origen:
                        vec = padre[vec]
                    return vec
                cola.append(vec)
    return None

# ==============================================================================
# 3. INFERENCIA LÓGICA DE CAPTURA
# ==============================================================================

def inferir_posicion_jugador(pos_agente, sensores, muros):
    """
    Deduce la posición exacta del jugador usando la BC proposicional.
    sensores: dict {celda: bool} — detección en casillas adyacentes al agente.
    Devuelve la celda confirmada o None.
    """
    adyacentes = casillas_adyacentes(pos_agente, muros=muros)
    detectadas = [c for c in adyacentes if sensores.get(c, False)]

    if not detectadas:
        return None

    # TELL: Construir la BC con hechos positivos y negativos
    BC = lambda m: True

    # Hechos positivos: el jugador SÍ está en las celdas detectadas
    for celda in detectadas:
        BC = decir(BC, lambda m, c=celda: m[f"J_{c[0]}_{c[1]}"])

    # Hechos negativos: el jugador NO está en las celdas no detectadas
    no_detectadas = [c for c in adyacentes if c not in detectadas]
    for celda in no_detectadas:
        BC = decir(BC, lambda m, c=celda: not m[f"J_{c[0]}_{c[1]}"])

    simbolos = [f"J_{c[0]}_{c[1]}" for c in adyacentes]

    # ASK: Verificar si BC |= J_celda para cada celda detectada
    for celda in detectadas:
        alfa = lambda m, c=celda: m[f"J_{c[0]}_{c[1]}"]
        if comprobar_tv(BC, alfa, simbolos, {}):
            return celda

    return None

# ==============================================================================
# 4. RUTINA DE TURNO DEL AGENTE (NIVEL 3) CON HISTÉRESIS
# ==============================================================================

def _mover_patrulla(idx_patrulla, muros):
    """
    Avanza un paso en la ruta de patrulla, validando que no sea un muro.
    Devuelve: (nueva_pos, nuevo_idx)
    """
    siguiente_idx = (idx_patrulla + 1) % len(RUTA_PATRULLA)
    siguiente_pos = RUTA_PATRULLA[siguiente_idx]

    # Si la casilla es muro, saltar al siguiente paso de la ruta
    if siguiente_pos in muros:
        siguiente_idx = (siguiente_idx + 1) % len(RUTA_PATRULLA)
        siguiente_pos = RUTA_PATRULLA[siguiente_idx]

    return siguiente_pos, siguiente_idx


def turno_agente_nivel3(pos_agente, idx_patrulla, pos_jugador, muros,
                        estado="PATRULLA"):
    """
    Estrategia con estados y histéresis:

      PATRULLA    → inicia persecución si dist <= RADIO_PERSECUCION
      PERSECUCION → abandona si dist > DISTANCIA_ABANDONO

    Parámetros:
        pos_agente   : tuple (x, y) — posición actual del agente
        idx_patrulla : int — índice actual en RUTA_PATRULLA
        pos_jugador  : tuple (x, y) — posición actual del jugador
        muros        : set de tuples — casillas bloqueadas
        estado       : str — "PATRULLA" | "PERSECUCION"

    Devuelve:
        (movimiento, idx_patrulla, nuevo_estado)
    """
    adyacentes = casillas_adyacentes(pos_agente, muros=muros)
    dist = distancia_manhattan(pos_agente, pos_jugador)

    # --- Captura inmediata (siempre, sin importar estado) ---
    if pos_jugador in adyacentes:
        return pos_jugador, idx_patrulla, estado

    if estado == "PATRULLA":
        # Transición: jugador entra en radio de persecución
        if dist <= RADIO_PERSECUCION:
            siguiente = bfs_siguiente_paso(pos_agente, pos_jugador, muros)
            if siguiente is not None:
                return siguiente, idx_patrulla, "PERSECUCION"

        # Patrulla normal
        nueva_pos, nuevo_idx = _mover_patrulla(idx_patrulla, muros)
        return nueva_pos, nuevo_idx, "PATRULLA"

    elif estado == "PERSECUCION":
        # Abandono: jugador se alejó demasiado
        if dist > DISTANCIA_ABANDONO:
            nueva_pos, nuevo_idx = _mover_patrulla(idx_patrulla, muros)
            return nueva_pos, nuevo_idx, "PATRULLA"

        # Continúa persiguiendo
        siguiente = bfs_siguiente_paso(pos_agente, pos_jugador, muros)
        if siguiente is not None:
            return siguiente, idx_patrulla, "PERSECUCION"

        # Sin ruta (bloqueado) → regresa a patrulla
        nueva_pos, nuevo_idx = _mover_patrulla(idx_patrulla, muros)
        return nueva_pos, nuevo_idx, "PATRULLA"

    # Estado desconocido → patrulla por seguridad
    nueva_pos, nuevo_idx = _mover_patrulla(idx_patrulla, muros)
    return nueva_pos, nuevo_idx, "PATRULLA"


# ==============================================================================
# 5. EJEMPLO DE INTEGRACIÓN EN EL BUCLE DE JUEGO
# ==============================================================================

def main():
    muros = {(5, 5), (5, 6), (6, 5)}  # ejemplo de muros
    pos_agente = (8, 9)
    pos_jugador = (3, 3)
    idx_patrulla = 0
    estado_agente = "PATRULLA"

    print(f"Agente: {pos_agente} | Jugador: {pos_jugador} | Estado: {estado_agente}")
    print("-" * 60)

    for turno in range(20):
        # --- Turno del jugador (ejemplo simple: moverse aleatoriamente) ---
        import random
        ady_jugador = casillas_adyacentes(pos_jugador, muros=muros)
        if ady_jugador:
            pos_jugador = random.choice(ady_jugador)

        # --- Turno del agente ---
        pos_agente, idx_patrulla, estado_agente = turno_agente_nivel3(
            pos_agente, idx_patrulla, pos_jugador, muros, estado_agente
        )

        print(f"Turno {turno+1:2d} | Agente: {str(pos_agente):10s} | "
              f"Jugador: {str(pos_jugador):10s} | Estado: {estado_agente}")

        # --- Verificar captura ---
        if pos_agente == pos_jugador:
            print(f"\n¡Jugador capturado en el turno {turno+1}!")
            break
    else:
        print("\nJuego terminado sin captura.")


if __name__ == "__main__":
    main()   

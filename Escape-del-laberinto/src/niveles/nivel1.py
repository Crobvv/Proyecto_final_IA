# ==============================================================================
# Universidad Nacional Autónoma de México
# Facultad de Ingeniería - Ingeniería en Computación
# Inteligencia Artificial - Grupo 01
#
# Nombre: nivel1.py 
#
# Autores:
# - Carlos Roberto Vázquez Villegas
# - Leonardo González García
#
# Descripción:
# Implementa el algoritmo de búsqueda informada A* sobre un entorno de tipo 
# GridWorld de 10x10. El agente persigue dinámicamente al jugador recalculando 
# en cada turno la ruta más corta (distancia Manhattan) y devolviendo únicamente
# las coordenadas (x, y) del primer paso que debe realizar.
# ==============================================================================

import heapq

# ------------------------------------------------------------------------------
# 1.- DEFINICIÓN DEL ENTORNO Y ACCIONES (GRIDWORLD)
# ------------------------------------------------------------------------------

# Movimientos posibles en el tablero con sus desplazamiento en (dx, dy)
acciones = {
    "izquierda": (-1, 0),
    "abajo": (0, -1),
    "arriba": (0, 1),
    "derecha": (1, 0)
}

# Verifica que la posición (x, y) no exceda los limites del tablero y no sea un muro
def es_valido(x, y, muros=set(), ancho=10, alto=10):
    return 1 <= x <= ancho and 1 <= y <= alto and (x, y) not in muros

# Genera las acciones válidas y las posiciones resultantes desde el estado actual
def sucesor_fn(estado, muros=set()):
    x, y = estado
    sucesores = []

    for accion, (dx, dy) in acciones.items():
        nuevo_x, nuevo_y = x + dx, y + dy

        if es_valido(nuevo_x, nuevo_y, muros):
            sucesores.append((accion, (nuevo_x, nuevo_y)))

    return sucesores

# Retorna el costo de relizar una acción entre dos estados
def costo_accion(estado, accion, estado_sucesor):
    return 1

# ------------------------------------------------------------------------------
# 2.- ESTRUCTURA DE NODOS Y EXPANSIÓN
# ------------------------------------------------------------------------------

# Crea y retorna la estructura de diccionario de un nodo para el árbol de búsqueda
def hacer_nodo(estado, padre, accion, costo_camino, profundidad):
    return {
        "estado": estado,
        "padre": padre,
        "accion": accion,
        "costo_camino": costo_camino,
        "profundidad": profundidad
    }

# Genera la lista de nodos hijos alcanzables a partir de un nodo padre
def expandir(nodo, problema):
    sucesores = []

    for accion, estado in problema["funcion_sucesora"](nodo["estado"]):
        nuevo_nodo = hacer_nodo(
            estado,
            nodo,
            accion,
            nodo["costo_camino"] + problema["costo_accion"](
                nodo["estado"], accion, estado
            ),
            nodo["profundidad"] + 1
        )
        sucesores.append(nuevo_nodo)

    return sucesores


# ------------------------------------------------------------------------------
# 3.- HEURÍSTICA Y FRONTERA DE PRIORIDAD (A*)
# ------------------------------------------------------------------------------

# Calcula la distancia Manhattan entre la posición evaluada y la posición actual del jugador
def heuristica_manhattan(estado_actual, pos_jugador):
    x, y = estado_actual
    xi, yi = pos_jugador
    return abs(x - xi) + abs(y - yi)

# Evalúa la función de costo total A*: f(n) = g(n) + h(n)
def f_aestrella(nodo, pos_jugador):
    g = nodo["costo_camino"]
    h = heuristica_manhattan(nodo["estado"], pos_jugador)
    return g + h

# Clase para la cola de prioridad A* usando heapq y un contador de desempate FIFO
class FronteraPrioridad:
    def __init__(self, f):
        self.heap = []
        self.f = f
        self.contador = 0

    # Indica si quedan nodos pendientes por explorar en la frontera
    def pendientes(self):
        return len(self.heap) > 0

    # Extrae el nodo con el menor costo f(n) almacenado en el heap
    def get(self):
        _, _, nodo = heapq.heappop(self.heap)
        return nodo

    # Inserta uno o varios nodos a la frontera calculando su prioridad f(n)
    def put(self, nodos):
        for nodo in nodos:
            prioridad = self.f(nodo)
            heapq.heappush(self.heap, (prioridad, self.contador, nodo))
            self.contador += 1

# ------------------------------------------------------------------------------
# 4.- BÚSQUEDA EN GRAFOS (A*)
# ------------------------------------------------------------------------------

# Algoritmo general de búsqueda en grafos con conjunto cerrado para evitar ciclos
def busqueda_grafo(problema, frontera):
    cerrado = set()
    nodo_inicial = hacer_nodo(problema["estado_inicial"], None, None, 0, 0)

    frontera.put([nodo_inicial])

    while frontera.pendientes():
        nodo = frontera.get()

        if problema["test_objetivo"](nodo["estado"]):
            return nodo

        if nodo["estado"] not in cerrado:
            cerrado.add(nodo["estado"])
            sucesores = expandir(nodo, problema)
            frontera.put(sucesores)

    return None

# ------------------------------------------------------------------------------
# 5.- FUNCIÓN PRINCIPAL DE INTERFAZ DEL NIVEL 1 
# ------------------------------------------------------------------------------

# Ejecuta A* dinámicamente según la posición del jugador y retorna la coordenada del primer de movimiento
def obtener_siguiente_paso_a_estrella(problema, pos_agente, pos_jugador):
    """
    Ejecuta A* con la posición del jugador como meta y retorna la coordenada (x, y) del primer movimiento del agente.
    """
    if pos_agente == pos_jugador:
        return pos_agente

    # Definimos la función de evaluación
    def f_eval(nodo):
        return f_aestrella(nodo, pos_jugador)

    # Definimos la función test_objetivo
    def test_objetivo(estado):
        return estado == pos_jugador

    # Actualizamos estado inicial y objetivo dinámicamente
    problema_actual = problema.copy()
    problema_actual["estado_inicial"] = pos_agente
    problema_actual["test_objetivo"] = test_objetivo

    # Pasamos f_eval a la frontera
    frontera = FronteraPrioridad(f_eval)

    nodo_meta = busqueda_grafo(problema_actual, frontera)

    if nodo_meta is not None:
        # Reconstruimos el camino de coordenadas (x, y) desde la meta hasta el inicio
        camino_coordenadas = []
        while nodo_meta is not None:
            camino_coordenadas.append(nodo_meta["estado"])
            nodo_meta = nodo_meta["padre"]

        camino_coordenadas.reverse()

        # Retornamos la primera acción del camino de coordenadas (x, y)
        if len(camino_coordenadas) > 1:
            return camino_coordenadas[1]

    # Si no hay camino, se queda en su lugar
    return pos_agente
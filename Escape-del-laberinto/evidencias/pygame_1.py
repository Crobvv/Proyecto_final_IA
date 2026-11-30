"""
ESCAPE DEL LABERINTO — Proyecto Final IA
Interfaz: Pygame (corregido)
"""

import sys
import pygame

try:
    from nivel1 import obtener_siguiente_paso_a_estrella, sucesor_fn
    from nivel2 import obtener_movimiento_minimax
    from nivel3 import turno_agente_nivel3
except ImportError as e:
    print(f"Error al importar módulos IA: {e}")
    sys.exit(1)

# ============================================================
# CONFIGURACIÓN
# ============================================================
ANCHO, ALTO = 10, 10
CELDA = 45
MARGEN = 5
PADDING = 40
W = PADDING + ANCHO * (CELDA + MARGEN) + MARGEN
H = PADDING + ALTO * (CELDA + MARGEN) + MARGEN + 50

META = (10, 10)
INICIO = (1, 1)

COLORES = {
    "fondo":   (26, 26, 26),
    "libre":   (45, 45, 45),
    "muro":    (80, 80, 80),
    "meta":    (0, 204, 102),
    "jugador": (0, 170, 255),
    "agente":  (255, 68, 68),
    "captura": (255, 0, 255),
    "texto":   (255, 255, 255),
    "borde":   (60, 60, 60),
}

escenarios = {
    1: {"pos_agente": (8, 10),
        "muros": {(5,10),(6,9),(3,8),(7,7),(4,6),(6,5),(7,5),
                  (3,4),(4,4),(7,3),(4,2),(7,2),(4,1)}},
    2: {"pos_agente": (7, 10),
        "muros": {(2,9),(3,9),(7,9),(4,8),(7,8),(2,7),(4,7),
                  (2,6),(6,6),(7,6),(4,5),(1,4),(2,4),(4,4),
                  (6,4),(7,4),(8,4),(4,3),(2,2),(3,2),(6,2),
                  (9,2),(6,1)}},
    3: {"pos_agente": (8, 9),
        "muros": {(7,10),(7,9),(5,8),(7,7),(4,6),(6,5),
                  (2,4),(3,4),(6,4),(6,3),(3,2),(4,2)}}
}

MOVIMIENTOS = {
    pygame.K_w: (0, 1), pygame.K_UP: (0, 1),
    pygame.K_s: (0, -1), pygame.K_DOWN: (0, -1),
    pygame.K_a: (-1, 0), pygame.K_LEFT: (-1, 0),
    pygame.K_d: (1, 0), pygame.K_RIGHT: (1, 0),
}


# ============================================================
# CLASE JUEGO
# ============================================================
class Laberinto:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Escape del Laberinto")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 22)
        self.font_small = pygame.font.SysFont("Consolas", 16)

        self.nivel = 1
        self.jugando = True
        self.idx_patrulla = 0
        self.iniciar_nivel()

    def iniciar_nivel(self):
        cfg = escenarios[self.nivel]
        self.pos_jugador = INICIO
        self.pos_agente = cfg["pos_agente"]
        self.muros = cfg["muros"]
        self.idx_patrulla = 0
        self.turno = 1

    def _px(self, x, y):
        px = PADDING + (x - 1) * (CELDA + MARGEN)
        py = PADDING + (ALTO - y) * (CELDA + MARGEN)
        return px, py

    def dibujar(self):
        self.screen.fill(COLORES["fondo"])

        for y in range(1, ALTO + 1):
            for x in range(1, ANCHO + 1):
                px, py = self._px(x, y)
                pos = (x, y)

                if pos == self.pos_jugador and pos == self.pos_agente:
                    color = COLORES["captura"]
                elif pos == self.pos_jugador:
                    color = COLORES["jugador"]
                elif pos == self.pos_agente:
                    color = COLORES["agente"]
                elif pos == META:
                    color = COLORES["meta"]
                elif pos in self.muros:
                    color = COLORES["muro"]
                else:
                    color = COLORES["libre"]

                pygame.draw.rect(
                    self.screen, color,
                    (px, py, CELDA, CELDA),
                    border_radius=4
                )
                pygame.draw.rect(
                    self.screen, COLORES["borde"],
                    (px, py, CELDA, CELDA), 1, border_radius=4
                )

        for pos, letra in [(self.pos_jugador, "P"),
                           (self.pos_agente, "G"),
                           (META, "E")]:
            if pos in self.muros:
                continue
            px, py = self._px(*pos)
            surf = self.font_small.render(letra, True, COLORES["texto"])
            self.screen.blit(surf, (
                px + CELDA // 2 - surf.get_width() // 2,
                py + CELDA // 2 - surf.get_height() // 2
            ))

        info = f"Nivel {self.nivel}/3  |  Turno {self.turno}  |  WASD / Flechas  |  ESC=Salir"
        surf = self.font.render(info, True, COLORES["texto"])
        self.screen.blit(surf, (PADDING, H - 40))

        pygame.display.flip()

    def mover_jugador(self, dx, dy):
        nx, ny = self.pos_jugador[0] + dx, self.pos_jugador[1] + dy
        if not (1 <= nx <= ANCHO and 1 <= ny <= ALTO):
            return
        if (nx, ny) in self.muros:
            return

        self.pos_jugador = (nx, ny)

        if self.pos_jugador == META:
            self.dibujar()
            self.jugando = False
            if self.nivel < 3:
                self._mostrar_fin(f"¡Nivel {self.nivel} superado!", 1500)
                self.nivel += 1
                self.iniciar_nivel()
                self.jugando = True
            else:
                self._mostrar_fin("¡VICTORIA TOTAL!", 3000)
            return

        if self.pos_jugador == self.pos_agente:
            self._fin_nivel()
            return

        self._mover_agente()

        if self.pos_agente == self.pos_jugador:
            self._fin_nivel()
            return

        self.turno += 1
        self.dibujar()

    def _mover_agente(self):
        problema = {
            "ancho": ANCHO, "alto": ALTO, "muros": self.muros,
            "funcion_sucesora": lambda e: sucesor_fn(e, self.muros),
            "costo_accion": lambda e, a, es: 1
        }
        if self.nivel == 1:
            self.pos_agente = obtener_siguiente_paso_a_estrella(
                problema, self.pos_agente, self.pos_jugador)
        elif self.nivel == 2:
            estado = {"pos_agente": self.pos_agente,
                      "pos_jugador": self.pos_jugador}
            self.pos_agente = obtener_movimiento_minimax(
                estado, problema, profundidad_max=4)
        elif self.nivel == 3:
            self.pos_agente, self.idx_patrulla = turno_agente_nivel3(
                self.pos_agente, self.idx_patrulla,
                self.pos_jugador, self.muros)

    def _fin_nivel(self):
        self.dibujar()
        self.jugando = False
        self._mostrar_fin(f"CAPTURADO en el nivel {self.nivel}", 2500)

    def _mostrar_fin(self, msg, duracion_ms):
        self.screen.fill(COLORES["fondo"])
        surf = self.font.render(msg, True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2))
        pygame.display.flip()
        pygame.time.wait(duracion_ms)

    def run(self):
        self.dibujar()  # ← FIX: primer frame visible de inmediato

        while self.jugando:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.jugando = False
                    break
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.jugando = False
                        break
                    if event.key in MOVIMIENTOS:
                        self.mover_jugador(*MOVIMIENTOS[event.key])

            if not self.jugando:
                break

            self.dibujar()  # ← FIX: redibujar cada frame
            self.clock.tick(30)


if __name__ == "__main__":
    Laberinto().run()   

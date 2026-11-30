"""
ESCAPE DEL LABERINTO — Proyecto Final IA
Interfaz: Pygame con pantalla de inicio y reinicio tras captura
"""

import sys
import pygame

try:
    from nivel1 import obtener_siguiente_paso_a_estrella, sucesor_fn
    from nivel2 import obtener_movimiento_minimax
    from nivel3_1 import turno_agente_nivel3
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
    "titulo":  (0, 170, 255),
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
        self.font_title = pygame.font.SysFont("Consolas", 36, bold=True)
        self.font = pygame.font.SysFont("Consolas", 22)
        self.font_small = pygame.font.SysFont("Consolas", 16)
        self.font_hint = pygame.font.SysFont("Consolas", 14)

        self.nivel = 1
        self.jugando = False
        self.idx_patrulla = 0

    # --------------------------------------------------------
    # PANTALLA DE INICIO
    # --------------------------------------------------------
    def pantalla_inicio(self):
        """Muestra la pantalla de presentación. Devuelve True para iniciar."""
        self.screen.fill(COLORES["fondo"])

        # Título
        titulo = "ESCAPE DEL LABERINTO"
        surf = self.font_title.render(titulo, True, COLORES["titulo"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 60))

        # Subtítulo
        sub = "Proyecto Final IA — A* | Minimax | Lógico"
        surf = self.font_small.render(sub, True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 110))

        # Reglas
        reglas = [
            "Llega a la meta (E) esquivando al agente (G)",
            "3 niveles con IAs diferentes",
            "Si te capturan, reinicias desde el Nivel 1",
        ]
        y = 180
        for regla in reglas:
            surf = self.font_hint.render(regla, True, COLORES["texto"])
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y))
            y += 28

        # Controles
        y += 20
        controles = "W/A/S/D o Flechas para mover  |  ESC = Salir"
        surf = self.font_hint.render(controles, True, (150, 150, 150))
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y))

        # "Presiona ENTER para comenzar"
        y += 60
        surf = self.font.render("Presiona ENTER para comenzar", True, COLORES["meta"])
        # Animación de parpadeo
        if pygame.time.get_ticks() // 600 % 2 == 0:
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y))

        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return True
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            self.clock.tick(30)

    # --------------------------------------------------------
    # PANTALLA DE CAPTURA (no cierra, permite reiniciar)
    # --------------------------------------------------------
    def pantalla_captura(self):
        """Muestra mensaje de captura. ENTER=reiniciar, ESC=salir."""
        self.screen.fill(COLORES["fondo"])

        msg1 = "✗ CAPTURADO"
        surf = self.font_title.render(msg1, True, COLORES["agente"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 - 60))

        msg2 = f"Perdiste en el Nivel {self.nivel}"
        surf = self.font.render(msg2, True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2))

        msg3 = "ENTER = Reiniciar desde Nivel 1  |  ESC = Salir"
        surf = self.font_small.render(msg3, True, (150, 150, 150))
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 + 50))

        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return "reiniciar"
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            self.clock.tick(30)

    # --------------------------------------------------------
    # PANTALLA DE VICTORIA
    # --------------------------------------------------------
    def pantalla_victoria(self):
        self.screen.fill(COLORES["fondo"])

        msg1 = "★ ¡VICTORIA TOTAL!"
        surf = self.font_title.render(msg1, True, COLORES["meta"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 - 40))

        msg2 = "3/3 niveles completados"
        surf = self.font.render(msg2, True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 + 10))

        msg3 = "ENTER = Jugar de nuevo  |  ESC = Salir"
        surf = self.font_small.render(msg3, True, (150, 150, 150))
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 + 55))

        pygame.display.flip()

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        return "reiniciar"
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
            self.clock.tick(30)

    # --------------------------------------------------------
    # NIVEL
    # --------------------------------------------------------
    def iniciar_nivel(self):
        cfg = escenarios[self.nivel]
        self.pos_jugador = INICIO
        self.pos_agente = cfg["pos_agente"]
        self.muros = cfg["muros"]
        self.idx_patrulla = 0
        self.turno = 1
        self.jugando = True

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

                pygame.draw.rect(self.screen, color,
                                 (px, py, CELDA, CELDA), border_radius=4)
                pygame.draw.rect(self.screen, COLORES["borde"],
                                 (px, py, CELDA, CELDA), 1, border_radius=4)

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

        info = f"Nivel {self.nivel}/3  |  Turno {self.turno}  |  WASD/Flechas  |  ESC=Salir"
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

        # Victoria
        if self.pos_jugador == META:
            self.dibujar()
            self.jugando = False
            if self.nivel < 3:
                self._mostrar_nivel_superado()
                self.nivel += 1
                self.iniciar_nivel()
            else:
                self._pantalla_victoria_loop()
            return

        # Chocó con agente
        if self.pos_jugador == self.pos_agente:
            self._capturado()
            return

        # Turno agente
        self._mover_agente()

        if self.pos_agente == self.pos_jugador:
            self._capturado()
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
            estado3 = "PATRULLA"
            self.pos_agente, self.idx_patrulla, estado3 = turno_agente_nivel3(
                self.pos_agente, self.idx_patrulla,
                self.pos_jugador, self.muros, "PATRULLA")

    def _capturado(self):
        """No cierra: muestra pantalla y permite reiniciar."""
        self.dibujar()
        self.jugando = False
        resultado = self.pantalla_captura()
        if resultado == "reiniciar":
            self.nivel = 1
            self.iniciar_nivel()

    def _mostrar_nivel_superado(self):
        self.screen.fill(COLORES["fondo"])
        surf = self.font_title.render(
            f"✓ ¡Nivel {self.nivel} superado!", True, COLORES["meta"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2))
        pygame.display.flip()
        pygame.time.wait(1500)

    def _pantalla_victoria_loop(self):
        """Bucle: victoria → reiniciar o salir."""
        while True:
            resultado = self.pantalla_victoria()
            if resultado == "reiniciar":
                self.nivel = 1
                self.iniciar_nivel()
                return

    # --------------------------------------------------------
    # BUCLE PRINCIPAL
    # --------------------------------------------------------
    def run(self):
        # Pantalla de inicio
        self.pantalla_inicio()
        self.iniciar_nivel()

        while True:
            self.dibujar()

            while self.jugando:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                        if event.key in MOVIMIENTOS:
                            self.mover_jugador(*MOVIMIENTOS[event.key])

                if not self.jugando:
                    break

                self.dibujar()
                self.clock.tick(30)

            # Si se salió con ESC, run() ya terminó.
            # Si se reinició (captura/victoria), el bucle while True continúa.
            # Si el juego terminó definitivamente (QUIT), ya salió.


if __name__ == "__main__":
    Laberinto().run()   

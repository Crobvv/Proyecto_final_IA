# ==============================================================================
# Universidad Nacional Autónoma de México
# Facultad de Ingeniería - Ingeniería en Computación
# Inteligencia Artificial - Grupo 01
#
# Nombre: escape_laberinto.py 
#
# Autores:
# - Carlos Roberto Vázquez Villegas
# - Leonardo González García
#
# Descripción:
# Interfaz gráfica interactiva desarrollado con Pygame para el videojuego 
# "Escape del Laberinto".
# ==============================================================================

import sys
import os
import time
import pygame

# Importación de módulos de IA
try:
    from niveles.nivel1 import obtener_siguiente_paso_a_estrella, sucesor_fn
    from niveles.nivel2 import obtener_movimiento_minimax
    from niveles.nivel3 import turno_agente_nivel3
except ImportError as e:
    print(f"Error al importar módulos IA: {e}")
    sys.exit(1)


# Configuración de tablero y ventana
ANCHO, ALTO = 10, 10
CELDA = 45
MARGEN = 5
PADDING = 40

W = PADDING + ANCHO * (CELDA + MARGEN) + MARGEN
H = PADDING + ALTO * (CELDA + MARGEN) + MARGEN + 50

META = (10, 10)
INICIO = (1, 1)

COLORES = {
    "fondo": (26, 26, 26),
    "libre": (45, 45, 45),
    "muro": (80, 80, 80),
    "meta": (0, 204, 102),
    "jugador": (0, 170, 255),
    "agente": (255, 68, 68),
    "captura": (255, 0, 255),
    "texto": (255, 255, 255),
    "borde": (60, 60, 60),
    "titulo": (0, 170, 255),
    "overlay": (15, 15, 15),
    "seleccion": (0, 120, 215)
}

NOMBRES_IA = {
    1: "Agente Búsqueda Informada A*",
    2: "Agente Minimax (Poda Alfa-Beta)",
    3: "Agente Lógico (Base de Conocimiento)"
}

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

MOVIMIENTOS = {
    pygame.K_w: (0, 1),
    pygame.K_UP: (0, 1),
    pygame.K_s: (0, -1),
    pygame.K_DOWN: (0, -1),
    pygame.K_a: (-1, 0),
    pygame.K_LEFT: (-1, 0),
    pygame.K_d: (1, 0),
    pygame.K_RIGHT: (1, 0),
}


class Laberinto:

    # Inicializa Pygame, ventana, fuentes y variables del juego
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Escape del Laberinto")
        self.clock = pygame.time.Clock()

        self.font_title = pygame.font.SysFont("Consolas", 32, bold=True)
        self.font = pygame.font.SysFont("Consolas", 18)
        self.font_small = pygame.font.SysFont("Consolas", 14)

        self.nivel = 1
        self.jugando = False
        self.idx_patrulla = 0
        self.movimientos = 0
        self.tiempo_inicio = 0
        self.tiempo_pausa = 0

    # Carga el mejor tiempo desde archivo txt
    def cargar_record(self):
        if os.path.exists("record.txt"):
            try:
                with open("record.txt", "r") as f:
                    return float(f.read().strip())
            except Exception:
                pass
        return None

    # Guarda el mejor tiempo en archivo txt
    def guardar_record(self, t):
        rec = self.cargar_record()
        if rec is None or t < rec:
            with open("record.txt", "w") as f:
                f.write(f"{t:.2f}")

    # Formatea segundos a cadena MM:SS
    def fmt_tiempo(self, seg):
        return f"{int(seg)//60:02d}:{int(seg)%60:02d}"

    # Muestra la pantalla de inicio del juego
    def pantalla_inicio(self):
        rec = self.cargar_record()
        rec_txt = f"Record: {self.fmt_tiempo(rec)}" if rec else "Record: N/A"

        while True:
            self.screen.fill(COLORES["fondo"])

            surf = self.font_title.render("ESCAPE DEL LABERINTO", True, COLORES["titulo"])
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 50))

            surf = self.font_small.render("Proyecto Final IA — A* | Minimax | Lógico",True, COLORES["texto"])
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 95))

            surf = self.font.render(rec_txt, True, COLORES["meta"])
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, 130))

            reglas = [
                "Llega a la meta (E) esquivando al agente (G)",
                "3 niveles con IAs diferentes",
                "Si te capturan, reinicias desde el Nivel 1"
            ]

            y = 175
            for r in reglas:
                surf = self.font_small.render(r, True, COLORES["texto"])
                self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y))
                y += 24

            surf = self.font_small.render(
                "WASD/Flechas = Mover | ESC = Salir",
                True, (150, 150, 150)
            )
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y + 15))

            if (pygame.time.get_ticks() // 500) % 2 == 0:
                surf = self.font.render(
                    "Presiona ENTER para comenzar",
                    True, COLORES["meta"]
                )
                self.screen.blit(surf, (W // 2 - surf.get_width() // 2, y + 55))

            pygame.display.flip()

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

    # Despliega el menú de pausa transparente en pantalla
    def menu_pausa(self):
        t_ini_p = time.time()
        opts = [
            "Continuar",
            "Reiniciar",
            "Menu Principal",
            "Salir"
        ]

        sel = 0
        overlay = pygame.Surface((W, H))
        overlay.set_alpha(200)
        overlay.fill(COLORES["overlay"])
        self.screen.blit(overlay, (0, 0))

        while True:
            rect_m = pygame.Rect(W // 2 - 160, H // 2 - 120, 320, 240)
            pygame.draw.rect(self.screen, COLORES["libre"], rect_m, border_radius=8)
            pygame.draw.rect(self.screen, COLORES["titulo"], rect_m, 2, border_radius=8)

            surf = self.font_title.render("PAUSA", True, COLORES["titulo"])
            self.screen.blit(surf, (W // 2 - surf.get_width() // 2, rect_m.top + 15))

            for i, opt in enumerate(opts):
                y_opt = rect_m.top + 65 + i * 32
                col = COLORES["seleccion"] if i == sel else COLORES["libre"]

                pygame.draw.rect(
                    self.screen, col,
                    (rect_m.left + 15, y_opt, 290, 26),
                    border_radius=4
                )

                surf_o = self.font.render(opt, True, COLORES["texto"])
                self.screen.blit(surf_o, (W // 2 - surf_o.get_width() // 2, y_opt + 2))

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_w, pygame.K_UP):
                        sel = (sel - 1) % len(opts)
                    elif event.key in (pygame.K_s, pygame.K_DOWN):
                        sel = (sel + 1) % len(opts)
                    elif event.key == pygame.K_ESCAPE:
                        self.tiempo_pausa += time.time() - t_ini_p
                        return "continuar"
                    elif event.key == pygame.K_RETURN:
                        self.tiempo_pausa += time.time() - t_ini_p

                        if sel == 0:
                            return "continuar"
                        if sel == 1:
                            return "reiniciar_juego"
                        if sel == 2:
                            return "menu"
                        if sel == 3:
                            pygame.quit()
                            sys.exit()

            self.clock.tick(30)

    # Muestra el mensaje al ser capturado por el agente
    def pantalla_captura(self):
        self.screen.fill(COLORES["fondo"])

        surf = self.font_title.render("[X] CAPTURADO", True, COLORES["agente"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 - 50))

        surf = self.font.render(f"Perdiste en el Nivel {self.nivel}", True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2))

        surf = self.font_small.render("ENTER = Reiniciar | ESC = Salir", True, (150, 150, 150))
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
                        return "menu"

            self.clock.tick(30)

    # Muestra el mensaje al completar los 3 niveles
    def pantalla_victoria(self):
        t_total = time.time() - self.tiempo_inicio - self.tiempo_pausa
        self.guardar_record(t_total)

        self.screen.fill(COLORES["fondo"])

        surf = self.font_title.render("[VICTORIA TOTAL]", True, COLORES["meta"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 - 60))

        surf = self.font.render("3/3 niveles completados", True, COLORES["texto"])
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 - 15))

        surf = self.font.render(
            f"Movimientos: {self.movimientos} | Tiempo: {self.fmt_tiempo(t_total)}",
            True, COLORES["meta"]
        )
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 + 20))

        surf = self.font_small.render(
            "ENTER = Jugar de nuevo | ESC = Menu Principal",
            True, (150, 150, 150)
        )
        self.screen.blit(surf, (W // 2 - surf.get_width() // 2, H // 2 + 65))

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
                        return "menu"

            self.clock.tick(30)

    # Prepara las variables al iniciar un nivel
    def iniciar_nivel(self):
        cfg = escenarios[self.nivel]
        self.pos_jugador = INICIO
        self.pos_agente = cfg["pos_agente"]
        self.muros = cfg["muros"]
        self.idx_patrulla = 0
        self.jugando = True

    # Convierte coordenadas del mapa a pixeles
    def _px(self, x, y):
        return (
            PADDING + (x - 1) * (CELDA + MARGEN),
            PADDING + (ALTO - y) * (CELDA + MARGEN)
        )

    # Dibuja la cuadrícula, los personajes y el panel HUD
    def dibujar(self):
        self.screen.fill(COLORES["fondo"])

        for y in range(1, ALTO + 1):
            for x in range(1, ANCHO + 1):
                px, py = self._px(x, y)
                pos = (x, y)

                if pos == self.pos_jugador and pos == self.pos_agente:
                    col = COLORES["captura"]
                elif pos == self.pos_jugador:
                    col = COLORES["jugador"]
                elif pos == self.pos_agente:
                    col = COLORES["agente"]
                elif pos == META:
                    col = COLORES["meta"]
                elif pos in self.muros:
                    col = COLORES["muro"]
                else:
                    col = COLORES["libre"]

                pygame.draw.rect(
                    self.screen, col, (px, py, CELDA, CELDA),
                    border_radius=4
                )
                pygame.draw.rect(
                    self.screen, COLORES["borde"],
                    (px, py, CELDA, CELDA), 1, border_radius=4
                )

        for pos, letra in [
            (self.pos_jugador, "P"),
            (self.pos_agente, "G"),
            (META, "E")
        ]:
            if pos in self.muros:
                continue

            px, py = self._px(*pos)
            surf = self.font_small.render(letra, True, COLORES["texto"])
            self.screen.blit(
                surf,
                (
                    px + CELDA // 2 - surf.get_width() // 2,
                    py + CELDA // 2 - surf.get_height() // 2
                )
            )

        t_trans = (
            time.time() - self.tiempo_inicio - self.tiempo_pausa
            if self.tiempo_inicio else 0
        )

        info = (
            f"Nivel {self.nivel}/3 | Movs: {self.movimientos} | "
            f"Tiempo: {self.fmt_tiempo(t_trans)} | ESC=Pausa"
        )

        surf = self.font_small.render(info, True, COLORES["texto"])
        self.screen.blit(surf, (PADDING, H - 40))
        pygame.display.flip()

    # Actualiza la posicion del jugador y procesa el turno
    def mover_jugador(self, dx, dy):
        nx = self.pos_jugador[0] + dx
        ny = self.pos_jugador[1] + dy

        if not (1 <= nx <= ANCHO and 1 <= ny <= ALTO) or (nx, ny) in self.muros:
            return

        self.pos_jugador = (nx, ny)
        self.movimientos += 1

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

        if self.pos_jugador == self.pos_agente:
            self._capturado()
            return

        self._mover_agente()

        if self.pos_agente == self.pos_jugador:
            self._capturado()
            return

        self.dibujar()

    # Ejecuta el movimiento de la IA correspondiente al nivel
    def _mover_agente(self):
        problema = {
            "ancho": ANCHO,
            "alto": ALTO,
            "muros": self.muros,
            "funcion_sucesora": lambda e: sucesor_fn(e, self.muros),
            "costo_accion": lambda e, a, es: 1
        }

        if self.nivel == 1:
            self.pos_agente = obtener_siguiente_paso_a_estrella(
                problema, self.pos_agente, self.pos_jugador
            )
        elif self.nivel == 2:
            estado = {
                "pos_agente": self.pos_agente,
                "pos_jugador": self.pos_jugador
            }
            self.pos_agente = obtener_movimiento_minimax(
                estado, problema, profundidad_max=4
            )
        elif self.nivel == 3:
            self.pos_agente, self.idx_patrulla = turno_agente_nivel3(
                self.pos_agente,
                self.idx_patrulla,
                self.pos_jugador,
                self.muros
            )

    # Maneja el evento de captura con retardo visual de 400ms
    def _capturado(self):
        self.dibujar()
        pygame.time.wait(400)
        self.jugando = False

        res = self.pantalla_captura()

        if res == "reiniciar":
            self.nivel = 1
            self.movimientos = 0
            self.tiempo_inicio = time.time()
            self.tiempo_pausa = 0
            self.iniciar_nivel()

        elif res == "menu":
            self.nivel = 1
            self.movimientos = 0
            self.tiempo_inicio = 0
            self.tiempo_pausa = 0

            self.pantalla_inicio()

            self.tiempo_inicio = time.time()
            self.iniciar_nivel()

    # Muestra la notificacion de nivel superado indicando la IA vencida
    def _mostrar_nivel_superado(self):
        self.screen.fill(COLORES["fondo"])
        nombre_ia = NOMBRES_IA[self.nivel]

        surf = self.font.render(
            f"[OK] ¡Nivel {self.nivel} Superado!",
            True, COLORES["meta"]
        )
        self.screen.blit(
            surf, (W // 2 - surf.get_width() // 2, H // 2 - 25)
        )

        surf = self.font_small.render(
            f"Superado: {nombre_ia}", True, COLORES["texto"]
        )
        self.screen.blit(
            surf, (W // 2 - surf.get_width() // 2, H // 2 + 15)
        )

        pygame.display.flip()
        pygame.time.wait(1800)

    # Maneja el bucle de la pantalla de victoria final
    def _pantalla_victoria_loop(self):
        res = self.pantalla_victoria()

        if res == "reiniciar":
            self.nivel = 1
            self.movimientos = 0
            self.tiempo_inicio = time.time()
            self.tiempo_pausa = 0
            self.iniciar_nivel()

        elif res == "menu":
            self.nivel = 1
            self.movimientos = 0
            self.tiempo_inicio = 0
            self.tiempo_pausa = 0
            self.pantalla_inicio()

            self.tiempo_inicio = time.time()
            self.iniciar_nivel()

    # Bucle principal que ejecuta el juego y administra las pantallas
    def run(self):
        self.pantalla_inicio()
        self.tiempo_inicio = time.time()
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
                            act = self.menu_pausa()

                            if act == "reiniciar_juego":
                                self.nivel = 1
                                self.movimientos = 0
                                self.tiempo_inicio = time.time()
                                self.tiempo_pausa = 0
                                self.iniciar_nivel()
                            elif act == "menu":
                                self.jugando = False
                                self.pantalla_inicio()
                                self.nivel = 1
                                self.movimientos = 0
                                self.tiempo_inicio = time.time()
                                self.tiempo_pausa = 0
                                self.iniciar_nivel()

                        elif event.key in MOVIMIENTOS:
                            self.mover_jugador(*MOVIMIENTOS[event.key])

                if not self.jugando:
                    break

                self.dibujar()
                self.clock.tick(30)

if __name__ == "__main__":
    Laberinto().run()
"""Projekt klocki - gra "przesuwanie bloków" (15-puzzle) w pygame.

Okno ma dokładnie 404x404 px, a plansza to siatka 4x4.
Każde pole ma 404 / 4 = 101 px, więc wszystko układa się bez zaokrągleń.

Sterowanie:
    - kliknięcie klocka sąsiadującego z pustym polem - przesunięcie,
    - strzałki            - przesunięcie klocka w wybranym kierunku,
    - R                   - nowa gra,
    - Esc                 - wyjście.
"""

import random
import sys
import pygame

# --- konfiguracja ---------------------------------------------------------
SIZE = 404                     # szerokość i wysokość okna
GRID = 4                       # plansza 4x4
TILE = SIZE // GRID            # 101 px na pole
FPS = 60

BG_COLOR = (22, 24, 30)
BLANK_COLOR = (40, 44, 54)
SHADOW_COLOR = (10, 11, 14)
TEXT_COLOR = (250, 250, 252)
HOVER_BORDER = (255, 255, 255)
MARGIN = 4                     # odstęp klocka od krawędzi jego komórki

ARROWS = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
}


def tile_color(value):
    """Kolor klocka zależny od wartości: od niebieskiego (1) do różu (15)."""
    t = (value - 1) / (GRID * GRID - 2)
    color = pygame.Color(0, 0, 0)
    color.hsva = (210 + 135 * t, 62, 94, 100)
    return color


# --- logika gry -----------------------------------------------------------
class Puzzle:
    """Plansza 4x4 zapisana jako lista 16 liczb (0 = puste pole)."""

    def __init__(self):
        self.board = []
        self.moves = 0
        self.reset()

    def reset(self):
        """Tworzy nową, zawsze rozwiązywalną planszę.

        Zamiast losować układ (który mógłby być nie do rozwiązania),
        wykonujemy losowe, poprawne ruchy od stanu ułożonego.
        """
        while True:
            self.board = list(range(1, GRID * GRID)) + [0]
            blank = self.blank_index()
            previous = None
            for _ in range(400):
                options = [i for i in self.neighbor_indices(blank) if i != previous]
                previous, blank = blank, random.choice(options)
                self._swap(previous, blank)
            if not self.is_solved():
                break
        self.moves = 0

    @staticmethod
    def neighbor_indices(index):
        """Indeksy pól sąsiadujących z podanym polem (góra/dół/lewo/prawo)."""
        x, y = index % GRID, index // GRID
        if x > 0:
            yield index - 1
        if x < GRID - 1:
            yield index + 1
        if y > 0:
            yield index - GRID
        if y < GRID - 1:
            yield index + GRID

    def blank_index(self):
        return self.board.index(0)

    def is_solved(self):
        return self.board == list(range(1, GRID * GRID)) + [0]

    def move(self, index):
        """Przesuwa klocek o podanym indeksie, jeśli sąsiaduje z pustym polem."""
        if not 0 <= index < GRID * GRID:
            return False
        blank = self.blank_index()
        if index not in self.neighbor_indices(blank):
            return False
        self._swap(index, blank)
        self.moves += 1
        return True

    def move_tile(self, dx, dy):
        """Przesuwa klocek sąsiadujący z pustym polem w kierunku (dx, dy)."""
        bx = self.blank_index() % GRID
        by = self.blank_index() // GRID
        tx, ty = bx - dx, by - dy
        if 0 <= tx < GRID and 0 <= ty < GRID:
            return self.move(ty * GRID + tx)
        return False

    def _swap(self, a, b):
        self.board[a], self.board[b] = self.board[b], self.board[a]


# --- rysowanie ------------------------------------------------------------
def draw_board(screen, puzzle, fonts, hovered, won):
    """Rysuje całą planszę na ekranie."""
    screen.fill(BG_COLOR)

    blank = puzzle.blank_index()
    movable = set(puzzle.neighbor_indices(blank))

    for index, value in enumerate(puzzle.board):
        cell = pygame.Rect(
            (index % GRID) * TILE,
            (index // GRID) * TILE,
            TILE,
            TILE,
        )
        tile = cell.inflate(-2 * MARGIN, -2 * MARGIN)

        if value == 0:
            # puste pole - lekko wgłębione
            pygame.draw.rect(screen, BLANK_COLOR, tile, border_radius=14)
            continue

        # delikatny cień pod klockiem
        pygame.draw.rect(screen, SHADOW_COLOR, tile.move(0, 3), border_radius=14)

        color = tile_color(value)
        pygame.draw.rect(screen, color, tile, border_radius=14)

        # podświetlenie klocków, którymi można się ruszyć
        if index in movable:
            border = HOVER_BORDER if index == hovered else color.lerp(
                pygame.Color("white"), 0.45
            )
            pygame.draw.rect(screen, border, tile, width=3, border_radius=14)

        number = fonts["tile"].render(str(value), True, TEXT_COLOR)
        screen.blit(number, number.get_rect(center=tile.center))

    if won:
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((12, 14, 20, 205))
        screen.blit(overlay, (0, 0))

        title = fonts["big"].render("Ułożone!", True, (255, 255, 255))
        screen.blit(title, title.get_rect(center=(SIZE // 2, SIZE // 2 - 26)))

        hint = fonts["small"].render(
            "Naciśnij R, aby zagrać ponownie", True, (215, 220, 235)
        )
        screen.blit(hint, hint.get_rect(center=(SIZE // 2, SIZE // 2 + 28)))


# --- główna pętla ---------------------------------------------------------
def main():
    pygame.init()
    screen = pygame.display.set_mode((SIZE, SIZE))
    pygame.display.set_caption("15 Puzzle - 404x404")
    clock = pygame.time.Clock()

    fonts = {
        "tile": pygame.font.SysFont("Segoe UI", 44, bold=True),
        "big": pygame.font.SysFont("Segoe UI", 46, bold=True),
        "small": pygame.font.SysFont("Segoe UI", 20),
    }

    puzzle = Puzzle()
    won = False
    running = True
    cursor = pygame.SYSTEM_CURSOR_ARROW

    while running:
        # pole pod myszką (tylko jeśli da się je przesunąć)
        mx, my = pygame.mouse.get_pos()
        cx, cy = mx // TILE, my // TILE
        hovered = None
        if not won and 0 <= cx < GRID and 0 <= cy < GRID:
            index = cy * GRID + cx
            if index in puzzle.neighbor_indices(puzzle.blank_index()):
                hovered = index

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    puzzle.reset()
                    won = False
                elif not won and event.key in ARROWS:
                    dx, dy = ARROWS[event.key]
                    if puzzle.move_tile(dx, dy):
                        won = puzzle.is_solved()

            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not won
            ):
                px, py = event.pos
                index = (py // TILE) * GRID + (px // TILE)
                if puzzle.move(index):
                    won = puzzle.is_solved()

        # kursor "łapka" nad klockiem, którym można się ruszyć
        wanted_cursor = (
            pygame.SYSTEM_CURSOR_HAND
            if hovered is not None
            else pygame.SYSTEM_CURSOR_ARROW
        )
        if wanted_cursor != cursor:
            try:
                pygame.mouse.set_cursor(wanted_cursor)
            except pygame.error:
                # np. sterownik fikcyjny (testy bez okna) nie tworzy kursorów
                pass
            cursor = wanted_cursor

        if won:
            pygame.display.set_caption(
                f"15 Puzzle - ułożone w {puzzle.moves} ruchach!"
            )
        else:
            pygame.display.set_caption(f"15 Puzzle - ruchy: {puzzle.moves}")

        draw_board(screen, puzzle, fonts, hovered, won)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()

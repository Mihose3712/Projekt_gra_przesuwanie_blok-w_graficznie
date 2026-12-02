#Projekt klocki
import pygame as py
import random

py.init()
py.font.init()

TILE = 100
GAP = 1
SIZE = 4
WIDTH = HEIGHT = SIZE * (TILE + GAP)   # 404
RED = (255, 0, 0)
BG = (30, 30, 30)
WHITE = (255, 255, 255)

screen = py.display.set_mode((WIDTH, HEIGHT))
py.display.set_caption("Klocki")
font = py.font.SysFont(None, 56)
big_font = py.font.SysFont(None, 72)


class Block:  # klocki na planszy
    def __init__(self, val, pos_x, pos_y, color):
        self.val = val
        self.pos_x = pos_x   # kolumna
        self.pos_y = pos_y   # rząd
        self.color = color


def find_block(blocks, x, y):
    for block in blocks:
        if block.pos_x == x and block.pos_y == y:
            return block
    return None


def change_pos(blocks, x1, y1, x2, y2):
    a = find_block(blocks, x1, y1)
    b = find_block(blocks, x2, y2)

    if a is None or b is None:
        return -1
    if a is b:
        return -1
    if abs(x1 - x2) + abs(y1 - y2) != 1:
        return -1
    if a.val != 0 and b.val != 0:
        return -1

    a.pos_x, b.pos_x = b.pos_x, a.pos_x
    a.pos_y, b.pos_y = b.pos_y, a.pos_y
    return 1


def draw_blocks(blocks, solved=False):
    screen.fill(BG)
    for block in blocks:
        if block.val == 0:
            continue  # puste pole nie jest rysowane
        rect = py.Rect(block.pos_x * (TILE + GAP),
                       block.pos_y * (TILE + GAP), TILE, TILE)
        py.draw.rect(screen, block.color, rect, border_radius=8)
        text = font.render(str(block.val), True, WHITE)
        screen.blit(text, text.get_rect(center=rect.center))
    if solved:
        msg = big_font.render("Wygrana!", True, WHITE)
        screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    py.display.flip()


def is_sorted(blocks):
    # cel: 1..15 po kolei, rząd po rzędzie, puste pole w prawym dolnym rogu
    for b in blocks:
        if b.val == 0:
            if (b.pos_x, b.pos_y) != (SIZE - 1, SIZE - 1):
                return False
        elif b.val != b.pos_y * SIZE + b.pos_x + 1:
            return False
    return True


def make_board():
    # zaczynamy od ułożonej planszy i mieszamy losowymi ruchami,
    # dzięki temu układ zawsze da się rozwiązać
    blocks = []
    for y in range(SIZE):
        for x in range(SIZE):
            val = y * SIZE + x + 1
            blocks.append(Block(0 if val == 16 else val, x, y, RED))
    for _ in range(300):
        empty = next(b for b in blocks if b.val == 0)
        dx, dy = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        change_pos(blocks, empty.pos_x, empty.pos_y,
                   empty.pos_x + dx, empty.pos_y + dy)
    return blocks


blocks = make_board()
running = True
while running:
    solved = is_sorted(blocks)
    for event in py.event.get():
        if event.type == py.QUIT:
            running = False
        elif event.type == py.MOUSEBUTTONDOWN and not solved:
            x = event.pos[0] // (TILE + GAP)
            y = event.pos[1] // (TILE + GAP)
            empty = next(b for b in blocks if b.val == 0)
            change_pos(blocks, x, y, empty.pos_x, empty.pos_y)
    draw_blocks(blocks, is_sorted(blocks))

py.quit()
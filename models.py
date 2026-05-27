import random
import os


class Block:
    def __init__(self, block_type):
        self.type = block_type
        if block_type == "normal":
            self.color = (0, 140, 255)
        elif block_type == "bomb":
            self.color = (255, 60, 90)
        elif block_type == "ice":
            self.color = (0, 210, 190)
            self.durability = 2


class Shape:
    def __init__(self, template):
        self.cells = template
        self.blocks = []
        for i in range(len(self.cells)):
            chance = random.randint(1, 10)
            if chance == 1:
                self.blocks.append(Block("bomb"))
            elif chance == 2:
                self.blocks.append(Block("ice"))
            else:
                self.blocks.append(Block("normal"))
        self.x = 0
        self.y = 0
        self.is_dragging = False


class GameModel:
    def __init__(self):
        self.highscore = 0
        if os.path.exists("highscore.txt"):
            f = open("highscore.txt", "r")
            self.highscore = int(f.read() or 0)
            f.close()

        self.templates = [
            [(0, 0)],
            [(0, 0), (1, 0)],
            [(0, 0), (0, 1)],
            [(0, 0), (1, 0), (2, 0)],
            [(0, 0), (0, 1), (0, 2)],
            [(0, 0), (1, 0), (2, 0), (3, 0)],
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
            [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
            [(0, 0), (1, 0), (0, 1), (1, 1)],
            [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)],
            [(0, 0), (1, 0), (0, 1)],
            [(0, 0), (1, 0), (2, 0), (0, 1)],
            [(0, 0), (1, 0), (2, 0), (2, 1)],
            [(0, 0), (0, 1), (0, 2), (1, 2)],
            [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],
            [(0, 0), (1, 0), (2, 0), (1, 1)],
            [(1, 0), (0, 1), (1, 1), (2, 1)],
            [(0, 0), (1, 0), (1, 1), (2, 1)],
            [(1, 0), (2, 0), (0, 1), (1, 1)]
        ]
        self.restart()

    def restart(self):
        self.grid = [[None for _ in range(8)] for _ in range(8)]
        self.score = 0
        self.last_score = 0
        self.game_over = False
        self.slots = [None, None, None]
        self.spawn_shapes()

    def spawn_shapes(self):
        for i in range(3):
            if self.slots[i] is None:
                self.slots[i] = Shape(random.choice(self.templates))
        self.reset_positions()
        self.check_game_over()

    def reset_positions(self):
        for i in range(3):
            if self.slots[i] and not self.slots[i].is_dragging:
                self.slots[i].x = i * 165 + 45
                self.slots[i].y = 560

    def check_place(self, shape, start_x, start_y):
        for dx, dy in shape.cells:
            gx, gy = start_x + dx, start_y + dy
            if gx < 0 or gx >= 8 or gy < 0 or gy >= 8 or self.grid[gy][gx] is not None:
                return False
        return True

    def place_shape(self, shape, start_x, start_y):
        for i in range(len(shape.cells)):
            dx, dy = shape.cells[i]
            self.grid[start_y + dy][start_x + dx] = shape.blocks[i]

        full_rows = [y for y in range(8) if all(self.grid[y][x] is not None for x in range(8))]
        full_cols = [x for x in range(8) if all(self.grid[y][x] is not None for y in range(8))]

        to_destroy = list(
            set([(x, y) for y in full_rows for x in range(8)] + [(x, y) for x in full_cols for y in range(8)]))
        bombs = []

        for x, y in to_destroy:
            block = self.grid[y][x]
            if block:
                if block.type == "ice":
                    block.durability -= 1
                    if block.durability == 1:
                        block.color = (130, 240, 220)
                        continue
                if block.type == "bomb":
                    bombs.append((x, y))
                self.grid[y][x] = None

        for bx, by in bombs:
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    if 0 <= bx + dx < 8 and 0 <= by + dy < 8:
                        self.grid[by + dy][bx + dx] = None

        lines = len(full_rows) + len(full_cols)
        if lines > 0:
            self.score += lines * 150
            if self.score > self.highscore:
                self.highscore = self.score
                f = open("highscore.txt", "w")
                f.write(str(self.highscore))
                f.close()
        self.check_game_over()

    def check_game_over(self):
        active = [s for s in self.slots if s is not None]
        if not active:
            self.game_over = False
            return
        for shape in active:
            for y in range(8):
                for x in range(8):
                    if self.check_place(shape, x, y):
                        self.game_over = False
                        return
        self.game_over = True
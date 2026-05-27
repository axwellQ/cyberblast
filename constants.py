import pygame

WIDTH = 540
HEIGHT = 720
GRID_SIZE = 8
CELL_SIZE = 50

GRID_OFFSET_X = (WIDTH - (GRID_SIZE * CELL_SIZE)) // 2
GRID_OFFSET_Y = 120

COLOR_BG = (10, 12, 22)
COLOR_GRID = (25, 30, 48)
COLOR_TEXT = (240, 248, 255)
COLOR_TEXT_AMBER = (255, 180, 0)
COLOR_CYAN = (0, 255, 220)

SHAPE_TEMPLATES = [
    [(0, 0)],
    [(0, 0), (1, 0)],
    [(0, 0), (0, 1)],
    [(0, 0), (1, 0), (2, 0)],
    [(0, 0), (0, 1), (0, 2)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (2, 0), (0, 1)]
]
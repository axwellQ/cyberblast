import pygame

# Константные параметры пространственного разрешения окна приложения
WIDTH = 540
HEIGHT = 720

GRID_SIZE = 8
CELL_SIZE = 50

# Статический расчет смещения координатной сетки для центрирования матрицы на экране
GRID_OFFSET_X = (WIDTH - (GRID_SIZE * CELL_SIZE)) // 2
GRID_OFFSET_Y = 120

# Глобальная RGB-палитра цветового оформления интерфейса
COLOR_BG = (10, 12, 22)
COLOR_GRID = (25, 30, 48)
COLOR_TEXT = (240, 248, 255)
COLOR_TEXT_AMBER = (255, 180, 0)
COLOR_CYAN = (0, 255, 220)
COLOR_RED = (255, 60, 90)
COLOR_LIGHT_ICE = (130, 240, 220)
COLOR_DARK_ICE = (0, 210, 190)
COLOR_NORMAL_BLUE = (0, 140, 255)
COLOR_GLOW_TEXT = (0, 255, 200)
COLOR_HINT = (90, 100, 120)
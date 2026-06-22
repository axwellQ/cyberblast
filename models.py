import random
import os
from constants import COLOR_NORMAL_BLUE, COLOR_RED, COLOR_DARK_ICE, COLOR_LIGHT_ICE


class Block:
    """Класс отдельного кубика, из которых состоят фигуры и игровое поле."""

    def __init__(self, block_type): #ООП абстракция
        self.type = block_type  # Тип блока: "normal", "bomb", "ice"

        # Назначение цвета и уникальных свойств в зависимости от типа
        if block_type == "normal":
            self.color = COLOR_NORMAL_BLUE
        elif block_type == "bomb":
            self.color = COLOR_RED
        elif block_type == "ice":
            self.color = COLOR_DARK_ICE
            self.durability = 2  # Прочность ледяного блока (нужно уничтожить 2 раза)


class Shape:
    """Класс фигуры (тетрамино/пентамино), которую игрок берет из слота."""

    def __init__(self, template):
        self.cells = template  # Список относительных координат, например [(0,0), (1,0)]
        self.blocks = []  # Список объектов Block для каждой ячейки фигуры

        # Генерация типов блоков внутри фигуры со случайным шансом
        for _ in range(len(self.cells)):
            chance = random.randint(1, 10)
            if chance == 1:
                self.blocks.append(Block("bomb"))
            elif chance == 2:
                self.blocks.append(Block("ice"))
            else:
                self.blocks.append(Block("normal"))

        if len(self.cells) > 1:
            chance = random.randint(1, 10)
            if chance == 1:
                self.blocks.append(Block("bomb"))
            elif chance == 2:
                self.blocks.append(Block("ice"))
            else:
                self.blocks.append(Block("normal"))

        self.x = 0  # Текущая экранная координата X фигуры
        self.y = 0  # Текущая экранная координата Y фигуры
        self.is_dragging = False  # Флаг: перетаскивает ли игрок фигуру мышью


class GameModel:
    """Главный класс Модели. Хранит состояние игры и правила (бизнес-логику)."""

    def __init__(self): # ООП Инкапсуляции
        self.highscore = 0  #
        self.load_highscore()  # Загрузка лучшего счета из файла

        # Шаблоны фигур (заданы матрицей относительных координат)
        self.templates = [
            [(0, 0)],  # Точка
            [(0, 0), (1, 0)],  # 1х2 горизонтальная
            [(0, 0), (0, 1)],  # 1х2 вертикальная
            [(0, 0), (1, 0), (2, 0)],  # 1х3
            [(0, 0), (0, 1), (0, 2)],
            [(0, 0), (1, 0), (2, 0), (3, 0)],  # 1х4
            [(0, 0), (0, 1), (0, 2), (0, 3)],
            [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],  # 1х5
            [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)],
            [(0, 0), (1, 0), (0, 1), (1, 1)],  # Квадрат 2х2
            # Большой квадрат 3х3:
            [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)],
            [(0, 0), (1, 0), (0, 1)],  # Уголок 2х2
            [(0, 0), (1, 0), (2, 0), (0, 1)],  # L-образные и другие вариации
            [(0, 0), (1, 0), (2, 0), (2, 1)],
            [(0, 0), (0, 1), (0, 2), (1, 2)],
            [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2)],
            [(0, 0), (1, 0), (2, 0), (1, 1)],  # Т-образная
            [(1, 0), (0, 1), (1, 1), (2, 1)],
            [(0, 0), (1, 0), (1, 1), (2, 1)],  # Z-образная
            [(1, 0), (2, 0), (0, 1), (1, 1)]
        ]
        self.restart()

    def load_highscore(self):
        """Безопасное чтение рекорда из файла."""
        if os.path.exists("highscore.txt"):
            try:
                with open("highscore.txt", "r") as f:
                    self.highscore = int(f.read().strip() or 0)
            except ValueError:
                self.highscore = 0

    def restart(self):
        """Сброс состояния для новой игры."""
        # Игровое поле 8х8, заполненное None (пусто)
        self.grid = [[None for _ in range(8)] for _ in range(8)]  #
        self.score = 0  #
        self.last_score = 0  # Используется во View для анимации увеличения счета
        self.game_over = False  #
        self.slots = [None, None, None]  # 3 нижних слота для доступных фигур
        self.spawn_shapes()

    def spawn_shapes(self):
        """Заполнение пустых слотов новыми случайными фигурами."""
        for i in range(3):
            if self.slots[i] is None:
                self.slots[i] = Shape(random.choice(self.templates))

        self.reset_positions()
        # Проверка на Game Over сразу после спавна: есть ли куда поставить новые фигуры?
        self.check_game_over()

    def reset_positions(self):
        """Возвращает неперетаскиваемые фигуры в их фиксированные позиции снизу."""
        for i in range(3):
            if self.slots[i] and not self.slots[i].is_dragging:
                self.slots[i].x = i * 165 + 45  # Расчет X координат для красивого распределения
                self.slots[i].y = 560

    def check_place(self, shape, start_x, start_y):  #АЛГОРИТМ РЕАЛИЗОВАННЫЙ В КОДЕ
        """Проверка: можно ли установить фигуру на сетку в ячейку (start_x, start_y)."""
        for dx, dy in shape.cells:
            gx, gy = start_x + dx, start_y + dy
            # Если блок выходит за границы сетки ИЛИ ячейка уже занята — ставить нельзя
            if gx < 0 or gx >= 8 or gy < 0 or gy >= 8 or self.grid[gy][gx] is not None:
                return False
        return True

    def place_shape(self, shape, start_x, start_y):
        """Размещение фигуры на сетке, обработка матча линий, льда и бомб."""
        # 1. Переносим блоки из фигуры на игровое поле
        for i in range(len(shape.cells)):
            dx, dy = shape.cells[i]
            self.grid[start_y + dy][start_x + dx] = shape.blocks[i]

        # 2. Поиск полностью заполненных строк и столбцов
        full_rows = [y for y in range(8) if all(self.grid[y][x] is not None for x in range(8))]
        full_cols = [x for x in range(8) if all(self.grid[y][x] is not None for y in range(8))]

        # Объединяем координаты уничтожаемых ячеек (используем set, чтобы избежать дубликатов на пересечениях)
        to_destroy = list(set(
            [(x, y) for y in full_rows for x in range(8)] +
            [(x, y) for x in full_cols for y in range(8)]
        ))
        bombs = []  # Список координат сработавших бомб

        for x, y in to_destroy: #ООП Полиморфизма
            block = self.grid[y][x]
            if block:
                # Если блок ледяной — уменьшаем прочность, меняем цвет во View, но не уничтожаем
                if block.type == "ice":
                    block.durability -= 1
                    if block.durability == 1:
                        block.color = COLOR_LIGHT_ICE
                        continue  # Пропускаем очистку ячейки

                # Если блок-бомба — запоминаем координаты для последующего взрыва
                if block.type == "bomb":
                    bombs.append((x, y))

                self.grid[y][x] = None  # Очищаем ячейку

        for bx, by in bombs: #БОМБА РЕАЛИЗАЦИЯ
            for dy in range(-1, 2):
                for dx in range(-1, 2):
                    if 0 <= bx + dx < 8 and 0 <= by + dy < 8:
                        self.grid[by + dy][bx + dx] = None

        # 5. Подсчет очков за собранные линии
        lines = len(full_rows) + len(full_cols)
        if lines > 0:
            self.score += lines * 150
            if self.score > self.highscore:
                self.highscore = self.score
                with open("highscore.txt", "w") as f:
                    f.write(str(self.highscore))

        # После изменения поля проверяем, не наступил ли тупик
        self.check_game_over()

    def check_game_over(self): #Алгоритм на проверку конца игры
        active_shapes = [s for s in self.slots if s is not None]

        if not active_shapes:
            self.game_over = False
            return

        # Перебираем каждую оставшуюся фигуру и каждую ячейку поля 8х8
        for shape in active_shapes:
            for y in range(8):
                for x in range(8):
                    # Если нашлось ХОТЯ БЫ ОДНО валидное место для ХОТЯ БЫ ОДНОЙ фигуры — игра продолжается
                    if self.check_place(shape, x, y):
                        self.game_over = False
                        return

        # Если циклы завершились и свободных мест для фигур нет — это Game Over
        self.game_over = True
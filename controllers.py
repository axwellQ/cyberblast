import pygame
import sys
from constants import GRID_OFFSET_X, GRID_OFFSET_Y, CELL_SIZE


class GameController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.active_shape = None
        # Смещение мыши относительно левого верхнего угла активной фигуры
        self.ox = 0
        self.oy = 0
        # Относительные координаты блока внутри фигуры, за который мы её схватили
        self.drag_block_dx = 0
        self.drag_block_dy = 0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.model.restart()

            if self.model.game_over:
                continue

            # 1. НАЖАТИЕ МЫШИ (ЗАХВАТ ФИГУРЫ)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for shape in self.model.slots:
                    if shape:
                        # В слотах фигуры отображаются в уменьшенном масштабе (0.5)
                        size = int(CELL_SIZE * 0.5)
                        for dx, dy in shape.cells:
                            rect = pygame.Rect(shape.x + dx * size, shape.y + dy * size, size, size)
                            if rect.collidepoint(mx, my):
                                self.active_shape = shape
                                shape.is_dragging = True
                                # Запоминаем, за какой именно кубик внутри фигуры мы ухватились
                                self.drag_block_dx = dx
                                self.drag_block_dy = dy
                                # Рассчитываем смещение курсора от начала координат всей фигуры
                                self.ox = mx - shape.x
                                self.oy = my - shape.y
                                break
                        if self.active_shape:
                            break

            # 2. ПЕРЕМЕЩЕНИЕ МЫШИ
            elif event.type == pygame.MOUSEMOTION and self.active_shape:
                mx, my = event.pos
                self.active_shape.x = mx - self.ox
                self.active_shape.y = my - self.oy

            # 3. ОТПУСКАНИЕ МЫШИ (УСТАНОВКА НА СЕТКУ)
            # ИСПРАВЛЕНО: добавлено self. перед active_shape
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.active_shape:
                # В момент таскания фигура увеличивается до масштаба 1.0 (CELL_SIZE)
                # Вычисляем экранные координаты центра того блока, за который держим фигуру
                block_center_x = self.active_shape.x + self.drag_block_dx * CELL_SIZE + (CELL_SIZE // 2)
                block_center_y = self.active_shape.y + self.drag_block_dy * CELL_SIZE + (CELL_SIZE // 2)

                # Находим, над какой ячейкой сетки находится этот конкретный блок
                grid_block_x = int((block_center_x - GRID_OFFSET_X) // CELL_SIZE)
                grid_block_y = int((block_center_y - GRID_OFFSET_Y) // CELL_SIZE)

                # Вычисляем, где при этом должен находиться самый левый верхний угол всей фигуры (0, 0)
                gx = grid_block_x - self.drag_block_dx
                gy = grid_block_y - self.drag_block_dy

                # Проверяем и ставим
                if self.model.check_place(self.active_shape, gx, gy):
                    self.model.place_shape(self.active_shape, gx, gy)
                    self.model.slots[self.model.slots.index(self.active_shape)] = None

                # Сбрасываем флаги перетаскивания
                self.active_shape.is_dragging = False
                self.active_shape = None
                self.model.reset_positions()

                # Если все 3 слота пусты, спавним новые
                if all(s is None for s in self.model.slots):
                    self.model.spawn_shapes()
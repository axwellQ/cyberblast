import pygame
import sys
from constants import GRID_OFFSET_X, GRID_OFFSET_Y, CELL_SIZE


class GameController:
    """Класс Контроллера. Обрабатывает пользовательский ввод и координирует действия."""

    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.active_shape = None  # Ссылка на фигуру, которую сейчас тащит игрок

        # Математические переменные для точного Drag-and-Drop:
        self.ox = 0  # Смещение курсора мыши относительно левого верхнего угла всей фигуры (0,0)
        self.oy = 0
        self.drag_block_dx = 0  # Координаты конкретного кубика внутри фигуры, за который схватился игрок
        self.drag_block_dy = 0

    def handle_events(self):
        """Метод разбора очереди событий pygame.event."""
        for event in pygame.event.get():
            # Закрытие окна игры
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Клавиша R — быстрая перезагрузка (работает в любой момент)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                self.model.restart()

            # Если игра завершена, управление мышью блокируется
            if self.model.game_over:
                continue

            # 1. НАЖАТИЕ ЛЕВОЙ КНОПКИ МЫШИ (Захват / Drag)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for shape in self.model.slots:
                    if shape:
                        # Внимание: в слотах фигура уменьшена вдвое, поэтому расчет коллизии по (CELL_SIZE * 0.5)
                        size = int(CELL_SIZE * 0.5)
                        for dx, dy in shape.cells:
                            rect = pygame.Rect(shape.x + dx * size, shape.y + dy * size, size, size)
                            # Проверяем, кликнул ли пользователь по какому-либо кубику фигуры
                            if rect.collidepoint(mx, my):
                                self.active_shape = shape
                                shape.is_dragging = True

                                # Запоминаем смещение, чтобы фигура не "прыгала" углом к курсору при захвате
                                self.drag_block_dx = dx
                                self.drag_block_dy = dy
                                self.ox = mx - shape.x
                                self.oy = my - shape.y
                                break
                        if self.active_shape:
                            break

            # 2. ПЕРЕМЕЩЕНИЕ МЫШИ (Перетаскивание / Move)
            elif event.type == pygame.MOUSEMOTION and self.active_shape:
                mx, my = event.pos
                # Обновляем экранные координаты фигуры вслед за мышью с учетом смещения
                self.active_shape.x = mx - self.ox
                self.active_shape.y = my - self.oy

            # 3. ОТПУСКАНИЕ КНОПКИ МЫШИ (Попытка установки фигуры / Drop)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.active_shape:
                # Фигура увеличилась до масштаба 1.0. Находим центр удерживаемого блока на экране:
                block_center_x = self.active_shape.x + self.drag_block_dx * CELL_SIZE + (CELL_SIZE // 2)
                block_center_y = self.active_shape.y + self.drag_block_dy * CELL_SIZE + (CELL_SIZE // 2)

                # Вычисляем индекс строки и столбца сетки, НАД которым находится удерживаемый блок
                grid_block_x = int((block_center_x - GRID_OFFSET_X) // CELL_SIZE)
                grid_block_y = int((block_center_y - GRID_OFFSET_Y) // CELL_SIZE)

                # Зная ячейку удерживаемого блока, вычисляем, где должен быть логический верхний левый угол фигуры (0,0)
                gx = grid_block_x - self.drag_block_dx
                gy = grid_block_y - self.drag_block_dy

                # Обращаемся к Модели для проверки и установки
                if self.model.check_place(self.active_shape, gx, gy):
                    self.model.place_shape(self.active_shape, gx, gy)
                    # Очищаем слот, откуда была взята фигура
                    self.model.slots[self.model.slots.index(self.active_shape)] = None

                # Сбрасываем флаги перетаскивания и возвращаем оставшиеся фигуры на места
                self.active_shape.is_dragging = False
                self.active_shape = None
                self.model.reset_positions()

                # Если все три слота опустели, Модель сгенерирует новую тройку фигур
                if all(s is None for s in self.model.slots):
                    self.model.spawn_shapes()
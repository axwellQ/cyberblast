import pygame
import os
from constants import (
    COLOR_BG, COLOR_CYAN, COLOR_TEXT_AMBER, COLOR_HINT, COLOR_GRID,
    COLOR_RED, COLOR_GLOW_TEXT, GRID_OFFSET_X, GRID_OFFSET_Y, CELL_SIZE
)


class GameView:

    def __init__(self, screen):
        self.screen = screen

        # Инициализация шрифтовой подсистемы графического движка Pygame
        self.font_logo = pygame.font.SysFont("Impact", 36)
        self.font_score = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_hint = pygame.font.SysFont("Arial", 12)
        self.font_gameover = pygame.font.SysFont("Impact", 46)
        self.font_restart = pygame.font.SysFont("Arial", 16, bold=True)

        self.score_scale = 1.0

        # текстурки
        self.textures = {}
        if os.path.exists("model"):
            for k, f in [("bomb", "bomb.png"), ("ice_2", "ice_2.png"), ("ice_1", "ice_1.png"),
                         ("normal", "normal.png")]:
                p = os.path.join("model", f)
                # Подгрузка растровых ресурсов с аппаратным преобразованием формата пикселей (convert_alpha)
                self.textures[k] = pygame.image.load(p).convert_alpha() if os.path.exists(p) else None

    def draw(self, model):
        self.screen.fill(COLOR_BG)  # Очистка экрана фоновым цветом

        # Динамическая интерполяция масштаба текста для реализации сочного игрового сока (Juice) при счете
        if model.score > model.last_score:
            self.score_scale = 1.4
            model.last_score = model.score
        if self.score_scale > 1.0:
            self.score_scale -= 0.05

        # Рендеринг статического интерфейса (HUD)
        logo = self.font_logo.render("CYBER BLAST", True, COLOR_CYAN)
        self.screen.blit(logo, ((540 - logo.get_width()) // 2, 20))

        score_surf = self.font_score.render(f"СЧЕТ: {model.score}", True, COLOR_TEXT_AMBER)
        if self.score_scale > 1.0:
            w, h = score_surf.get_size()
            score_surf = pygame.transform.smoothscale(score_surf,
                                                      (int(w * self.score_scale), int(h * self.score_scale)))
        self.screen.blit(score_surf, ((540 - score_surf.get_width()) // 2, 75))

        # Отрисовка рамки неон
        # Эффект неонового свечения (Glow Effect) путем послойного наложения полупрозрачных прямоугольников с разным альфа-каналом
        for i in range(3):
            glow = pygame.Surface((400 + i * 4, 400 + i * 4), pygame.SRCALPHA)
            pygame.draw.rect(glow, (0, 255, 220, 35 - i * 10), glow.get_rect(), border_radius=12, width=2)
            self.screen.blit(glow, (GRID_OFFSET_X - i * 2, GRID_OFFSET_Y - i * 2))

        hint = self.font_hint.render("Нажмите [R] для перезапуска", True, COLOR_HINT)
        self.screen.blit(hint, (540 - hint.get_width() - 15, 695))

        # Отрисовка пустой сетки игрового поля
        for y in range(8):
            for x in range(8):
                rect = pygame.Rect(GRID_OFFSET_X + x * CELL_SIZE, GRID_OFFSET_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, COLOR_GRID, rect.inflate(-4, -4), border_radius=6)

        # Отрисовка занятых ячеек поля на основе данных из Model
        for y in range(8):
            for x in range(8):
                if model.grid[y][x]:
                    rect = pygame.Rect(GRID_OFFSET_X + x * CELL_SIZE, GRID_OFFSET_Y + y * CELL_SIZE, CELL_SIZE,
                                       CELL_SIZE)
                    self.draw_block(rect.inflate(-4, -4), model.grid[y][x], True)

        # Отрисовка нижних слотов с фигурами
        for shape in model.slots:
            if shape:
                #маштаб на месте и на перетаскивании меняется
                # Визуальное уменьшение в 2 раза неактивных фигур на панели выбора
                size = int(CELL_SIZE * (1.0 if shape.is_dragging else 0.5))
                draw_decor = shape.is_dragging
                for i in range(len(shape.cells)):
                    dx, dy = shape.cells[i]
                    rect = pygame.Rect(shape.x + dx * size, shape.y + dy * size, size, size)
                    self.draw_block(rect.inflate(-3, -3), shape.blocks[i], draw_decor)

        # Модальный экран окончания игры (Game Over Overlay Screen)
        if model.game_over:
            overlay = pygame.Surface((540, 720), pygame.SRCALPHA)
            overlay.fill((5, 5, 15, 220))  # Полупрозрачное затемнение заднего плана
            self.screen.blit(overlay, (0, 0))

            go_text = self.font_gameover.render("ИГРА ОКОНЧЕНА", True, COLOR_RED)
            self.screen.blit(go_text, go_text.get_rect(center=(270, 300)))

            hs_text = self.font_restart.render(f"ЛУЧШИЙ РЕЗУЛЬТАТ: {model.highscore}", True, COLOR_GLOW_TEXT)
            self.screen.blit(hs_text, hs_text.get_rect(center=(270, 360)))

            rest_text = self.font_restart.render("Нажмите кнопку [R], чтобы начать заново", True, (255, 255, 255))
            self.screen.blit(rest_text, rest_text.get_rect(center=(270, 410)))

    def draw_block(self, rect, block, draw_decor):
        # Базовая заливка цветом блока
        pygame.draw.rect(self.screen, block.color, rect, border_radius=8)

        # Если включен декор (для перетаскиваемых или установленных блоков) — рисуем глянцевый блик сверху
        if draw_decor:
            highlight = pygame.Surface((rect.width - 4, rect.height // 2 - 2), pygame.SRCALPHA)
            highlight.fill((255, 255, 255, 50))
            self.screen.blit(highlight, (rect.left + 2, rect.top + 2))
            pygame.draw.rect(self.screen, (255, 255, 255), rect, width=2, border_radius=8)

        # Наложение PNG текстурки
        # Динамический выбор ключа спрайта на основании состояния durability у ледяных блоков
        tex_key = f"ice_{block.durability}" if block.type == "ice" else block.type
        img = self.textures.get(tex_key)
        if img:
            t_size = int(rect.width * (0.95 if block.type == "bomb" else 0.8))
            scale = min(t_size / img.get_width(), t_size / img.get_height())
            # Билинейное сглаживание текстуры (smoothscale) для исключения пикселизации спрайтов
            scaled = pygame.transform.smoothscale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
            self.screen.blit(scaled, scaled.get_rect(center=rect.center).topleft)
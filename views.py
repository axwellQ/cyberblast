import pygame
import os
from constants import WIDTH, HEIGHT, GRID_SIZE, CELL_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y, COLOR_BG, COLOR_GRID, COLOR_TEXT_AMBER, COLOR_CYAN

class GameView:
    def __init__(self, screen):
        self.screen = screen
        self.font_logo = pygame.font.SysFont("Impact", 36)
        self.font_score = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_hint = pygame.font.SysFont("Arial", 12)
        self.font_gameover = pygame.font.SysFont("Impact", 46)
        self.font_restart = pygame.font.SysFont("Arial", 16, bold=True)
        self.score_scale = 1.0
        self.textures = {}
        base_path = "model"
        files = {
            "bomb": "bomb.png",
            "ice_2": "ice_2.png",
            "ice_1": "ice_1.png",
            "normal": "normal.png"
        }
        for key, filename in files.items():
            full_path = os.path.join(base_path, filename)
            if os.path.exists(full_path):
                self.textures[key] = pygame.image.load(full_path).convert_alpha()
            else:
                self.textures[key] = None

    def draw(self, model):
        self.screen.fill(COLOR_BG)
        if model.score > model.last_score:
            self.score_scale = 1.4
            model.last_score = model.score
        if self.score_scale > 1.0:
            self.score_scale -= 0.05
            if self.score_scale < 1.0: self.score_scale = 1.0
        logo = self.font_logo.render("CYBER BLAST", True, COLOR_CYAN)
        logo_x = (WIDTH - logo.get_width()) // 2
        self.screen.blit(logo, (logo_x, 20))
        score_surf = self.font_score.render(f"СЧЕТ: {model.score}", True, COLOR_TEXT_AMBER)
        if self.score_scale > 1.0:
            w, h = score_surf.get_size()
            score_surf = pygame.transform.smoothscale(score_surf, (int(w * self.score_scale), int(h * self.score_scale)))
        score_x = (WIDTH - score_surf.get_width()) // 2
        self.screen.blit(score_surf, (score_x, 75))
        grid_width = GRID_SIZE * CELL_SIZE
        for i in range(3):
            glow = pygame.Surface((grid_width + i*4, grid_width + i*4), pygame.SRCALPHA)
            pygame.draw.rect(glow, (0, 255, 220, 35 - i*10), glow.get_rect(), border_radius=12, width=2)
            self.screen.blit(glow, (GRID_OFFSET_X - i*2, GRID_OFFSET_Y - i*2))
        hint_text = self.font_hint.render("Нажмите [R] для перезапуска", True, (90, 100, 120))
        self.screen.blit(hint_text, (WIDTH - hint_text.get_width() - 15, HEIGHT - 25))
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                rx = GRID_OFFSET_X + x * CELL_SIZE
                ry = GRID_OFFSET_Y + y * CELL_SIZE
                rect = pygame.Rect(rx, ry, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(self.screen, COLOR_GRID, rect.inflate(-4, -4), border_radius=6)
        for y in range(GRID_SIZE):
            for x in range(GRID_SIZE):
                block = model.grid[y][x]
                if block:
                    rx = GRID_OFFSET_X + x * CELL_SIZE
                    ry = GRID_OFFSET_Y + y * CELL_SIZE
                    rect = pygame.Rect(rx, ry, CELL_SIZE, CELL_SIZE)
                    self.draw_block(rect.inflate(-4, -4), block)
        for shape in model.slots:
            if shape and not shape.is_dragging:
                self.draw_shape(shape, shape.x, shape.y, 0.7)
        for shape in model.slots:
            if shape and shape.is_dragging:
                self.draw_shape(shape, shape.x, shape.y, 1.0)
        if model.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 5, 15, 220))
            self.screen.blit(overlay, (0, 0))
            go_text = self.font_gameover.render("ИГРА ОКОНЧЕНА", True, (255, 60, 90))
            go_rect = go_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60))
            self.screen.blit(go_text, go_rect)
            hs_text = self.font_restart.render(f"ЛУЧШИЙ РЕЗУЛЬТАТ: {model.highscore}", True, (0, 255, 200))
            hs_rect = hs_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            self.screen.blit(hs_text, hs_rect)
            rest_text = self.font_restart.render("Нажмите кнопку [R], чтобы начать заново", True, (255, 255, 255))
            rest_rect = rest_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
            self.screen.blit(rest_text, rest_rect)

    def draw_shape(self, shape, start_x, start_y, scale):
        size = int(CELL_SIZE * scale)
        for i in range(len(shape.cells)):
            dx, dy = shape.cells[i]
            block = shape.blocks[i]
            rx = start_x + dx * size
            ry = start_y + dy * size
            rect = pygame.Rect(rx, ry, size, size)
            self.draw_block(rect.inflate(-3, -3), block)

    def draw_block(self, rect, block):
        pygame.draw.rect(self.screen, block.color, rect, border_radius=8)
        highlight = pygame.Surface((rect.width, rect.height // 2), pygame.SRCALPHA)
        highlight.fill((255, 255, 255, 50))
        self.screen.blit(highlight, rect.topleft)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, width=2, border_radius=8)
        tex_key = block.type
        if block.type == "ice":
            tex_key = f"ice_{block.durability}"
        img = self.textures.get(tex_key)
        if img:
            if block.type == "bomb":
                target_size = int(rect.width * 0.95)
            else:
                target_size = int(rect.width * 0.8)
            orig_w, orig_h = img.get_size()
            scale = min(target_size / orig_w, target_size / orig_h)
            new_w = int(orig_w * scale)
            new_h = int(orig_h * scale)
            scaled_img = pygame.transform.smoothscale(img, (new_w, new_h))
            img_rect = scaled_img.get_rect(center=rect.center)
            self.screen.blit(scaled_img, img_rect.topleft)
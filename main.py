import pygame
import sys
from constants import WIDTH, HEIGHT, CELL_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y
from models import GameModel
from views import GameView

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cyber Blast")
    clock = pygame.time.Clock()
    model = GameModel()
    view = GameView(screen)
    active_shape = None
    offset_x = 0
    offset_y = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    model.restart()
            if model.game_over:
                continue
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mx, my = event.pos
                    for shape in model.slots:
                        if shape:
                            for dx, dy in shape.cells:
                                size = int(CELL_SIZE * 0.7)
                                bx = shape.x + dx * size
                                by = shape.y + dy * size
                                b_rect = pygame.Rect(bx, by, size, size)
                                if b_rect.collidepoint(mx, my):
                                    active_shape = shape
                                    shape.is_dragging = True
                                    offset_x = mx - shape.x
                                    offset_y = my - shape.y
                                    break
                            if active_shape:
                                break
            elif event.type == pygame.MOUSEMOTION:
                if active_shape:
                    mx, my = event.pos
                    active_shape.x = mx - offset_x
                    active_shape.y = my - offset_y
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1 and active_shape:
                    cx = active_shape.x + CELL_SIZE // 2
                    cy = active_shape.y + CELL_SIZE // 2
                    gx = int((cx - GRID_OFFSET_X) // CELL_SIZE)
                    gy = int((cy - GRID_OFFSET_Y) // CELL_SIZE)
                    if model.check_place(active_shape, gx, gy):
                        model.place_shape(active_shape, gx, gy)
                        idx = model.slots.index(active_shape)
                        model.slots[idx] = None
                    active_shape.is_dragging = False
                    active_shape = None
                    model.reset_positions()
                    all_empty = True
                    for s in model.slots:
                        if s is not None:
                            all_empty = False
                    if all_empty:
                        model.spawn_shapes()
        view.draw(model)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
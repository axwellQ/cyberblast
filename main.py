import pygame
import sys
from models import GameModel
from views import GameView


def main():
    pygame.init()
    screen = pygame.display.set_mode((540, 720))
    pygame.display.set_caption("Block Blast Neon EVO")
    clock = pygame.time.Clock()

    model = GameModel()
    view = GameView(screen)
    active_shape = None
    ox, oy = 0, 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                model.restart()

            if model.game_over: continue

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                for shape in model.slots:
                    if shape:
                        for dx, dy in shape.cells:
                            size = int(50 * 0.5)
                            if pygame.Rect(shape.x + dx * size, shape.y + dy * size, size, size).collidepoint(mx, my):
                                active_shape = shape
                                shape.is_dragging = True
                                ox, oy = mx - shape.x, my - shape.y
                                break
                        if active_shape: break

            elif event.type == pygame.MOUSEMOTION and active_shape:
                mx, my = event.pos
                active_shape.x, active_shape.y = mx - ox, my - oy

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and active_shape:
                gx = int((active_shape.x + 15 - 70) // 50)
                gy = int((active_shape.y + 15 - 120) // 50)

                if model.check_place(active_shape, gx, gy):
                    model.place_shape(active_shape, gx, gy)
                    model.slots[model.slots.index(active_shape)] = None

                active_shape.is_dragging = False
                active_shape = None
                model.reset_positions()

                if all(s is None for s in model.slots):
                    model.spawn_shapes()

        view.draw(model)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
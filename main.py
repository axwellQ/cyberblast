import pygame
from models import GameModel
from views import GameView
from controllers import GameController
from constants import WIDTH, HEIGHT


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cyber Blast ")
    clock = pygame.time.Clock()

    # Инициализация триады MVC
    model = GameModel()
    view = GameView(screen)
    controller = GameController(model, view)

    while True:
        # Паттерн MVC: контроллер обрабатывает ввод, модель меняет состояние
        controller.handle_events()

        # Представление визуализирует текущее состояние модели
        view.draw(model)

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
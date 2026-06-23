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

    # Инициализация слоев паттерна MVC (Model-View-Controller)
    model = GameModel()       # Создание независимого слоя бизнес-логики и данных
    view = GameView(screen)   # Создание слоя отображения интерфейса и графики
    controller = GameController(model, view)  # Создание связующего звена (контроллера)

    while True:
        # Паттерн «Игровой цикл» (Game Loop): опрос ввода, обновление экрана, фреймрейт
        controller.handle_events()  # Передача сигналов ввода от пользователя к контроллеру

        view.draw(model)            # Рендеринг текущего состояния модели на экран

        pygame.display.flip()
        clock.tick(60)              # Обеспечение стабильной частоты обновления кадров (60 FPS)


if __name__ == "__main__":
    main()
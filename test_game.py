import unittest
import os

from models import GameModel, Block, Shape


class TestBlockBlastModel(unittest.TestCase):

    def setUp(self):
        """Вызывается перед каждым тестом. Создает чистую модель игры."""
        # Паттерн «Фикстуры» (Fixtures) для изоляции среды выполнения каждого тест-кейса
        self.model = GameModel()
        self.test_score_file = "highscore_test.txt"

    def tearDown(self):
        """Вызывается после каждого теста. Удаляет тестовый файл рекордов."""
        # Гарантированное восстановление состояния ФС после прогона тестов
        if os.path.exists("highscore_test.txt"):
            try:
                os.remove("highscore_test.txt")
            except OSError:
                pass

    def test_initial_state(self):
        """Тест 1: Проверка начального состояния игры при старте."""
        # Валидация инвариантов стартового состояния игрового движка
        self.assertEqual(self.model.score, 0)
        self.assertFalse(self.model.game_over)
        # Проверяем размеры сетки игрового поля
        self.assertEqual(len(self.model.grid), 8)
        self.assertEqual(len(self.model.grid[0]), 8)
        self.assertIsNone(self.model.grid[0][0])

    def test_check_place_valid_and_invalid(self):
        """Тест 2: Проверка алгоритма коллизий (check_place)."""
        shape = Shape([(0, 0), (1, 0), (0, 1)])

        # Проверка позитивного тест-кейса (размещение на пустом поле разрешено)
        self.assertTrue(self.model.check_place(shape, 0, 0))
        self.assertTrue(self.model.check_place(shape, 5, 5))

        # Проверка негативных тест-кейсов (выход за пределы правых и нижних границ матричной сетки)
        self.assertFalse(self.model.check_place(shape, 7, 0))
        self.assertFalse(self.model.check_place(shape, 0, 7))

        # Искусственное изменение состояния ячейки для провокации коллизии наложения блоков
        self.model.grid[0][0] = Block("normal")
        self.assertFalse(self.model.check_place(shape, 0, 0))

    def test_line_clearing_and_scoring(self):
        """Тест 3: Проверка алгоритма поиска и очистки заполненных линий."""
        # Имитация заполнения 7 из 8 блоков горизонтального ряда
        for x in range(7):
            self.model.grid[0][x] = Block("normal")

        single_shape = Shape([(0, 0)])

        # Вызов триггера схлопывания заполненного ряда путем установки финального блока
        self.model.place_shape(single_shape, 7, 0)

        # Проверка утверждения (Assertion), что все ячейки обнулились (стали None)
        for x in range(8):
            self.assertIsNone(self.model.grid[0][x])

        # Проверка корректности начисления очков за уничтожение одной линии
        self.assertEqual(self.model.score, 150)

    def test_bomb_explosion(self):
        """Тест 4: Проверка алгоритма матрицы свертки 3х3 (взрыв бомбы)."""
        # Установка целевых блоков-мишеней в зоне поражения радиуса 1
        self.model.grid[1][1] = Block("normal")
        self.model.grid[1][2] = Block("normal")
        self.model.grid[3][3] = Block("normal")

        bomb_shape = Shape([(0, 0)])
        bomb_shape.blocks[0] = Block("bomb")

        for x in range(8):
            self.model.grid[2][x] = Block("normal")

        self.model.grid[2][2] = bomb_shape.blocks[0]

        # Инициация детонации бомбы через метод обработки хода модели
        self.model.place_shape(bomb_shape, 2, 2)

        # Проверка радиального зануления ячеек матрицы вокруг эпицентра взрыва
        self.assertIsNone(self.model.grid[1][1])
        self.assertIsNone(self.model.grid[1][2])
        self.assertIsNone(self.model.grid[2][2])
        self.assertIsNone(self.model.grid[3][3])

    def test_ice_block_durability(self):
        """Тест 5: Проверка полиморфизма ледяного блока (уменьшение прочности)."""
        ice_block = Block("ice")
        self.assertEqual(ice_block.durability, 2)

        self.model.grid[0][0] = ice_block

        for x in range(1, 8):
            self.model.grid[0][x] = Block("normal")

        dummy_shape = Shape([(0, 0)])
        self.model.place_shape(dummy_shape, 7, 0)

        # Проверка полиморфного поведения: лед устоял, прочность декрементировалась до 1
        self.assertIsNotNone(self.model.grid[0][0])
        self.assertEqual(self.model.grid[0][0].durability, 1)


if __name__ == "__main__":
    unittest.main()
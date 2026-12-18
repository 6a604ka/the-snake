"""Игра «Змейка» («Изгиб Питона»), реализованная на принципах ООП."""

from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Цвет головы змейки — чуть темнее тела, чтобы голова читалась
HEAD_COLOR = (0, 170, 0)

# Цвета глаз головы
EYE_COLOR = (255, 255, 255)
PUPIL_COLOR = (0, 0, 0)

# Смещения глаз от центра головы для каждого направления:
# два глаза — по обе стороны от оси движения.
EYE_OFFSETS = {
    UP: ((-4, -2), (4, -2)),
    DOWN: ((-4, 2), (4, 2)),
    LEFT: ((-2, -4), (-2, 4)),
    RIGHT: ((2, -4), (2, 4)),
}

# Радиусы глаз и зрачков:
EYE_RADIUS = 3
PUPIL_RADIUS = 2

# Скорость движения змейки (кадров в секунду):
SPEED = 8

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый игровой объект: позиция и цвет."""

    def __init__(self, position=None, body_color=None):
        """Задаёт позицию и цвет объекта."""
        if position is None:
            position = (
                (GRID_WIDTH // 2) * GRID_SIZE,
                (GRID_HEIGHT // 2) * GRID_SIZE,
            )
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Рисует объект; реализуется в наследниках."""
        raise NotImplementedError('Метод draw() определяет наследник.')


class Apple(GameObject):
    """Яблоко — цель змейки."""

    def __init__(self):
        """Создаёт яблоко в случайной ячейке поля."""
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position()

    def randomize_position(self, occupied=None):
        """Переносит яблоко в случайную свободную ячейку поля.

        occupied — клетки, занятые змейкой: яблоко не должно
        появляться внутри неё.
        """
        occupied = occupied or ()
        free_cells = []
        for column in range(GRID_WIDTH):
            for row in range(GRID_HEIGHT):
                cell = (column * GRID_SIZE, row * GRID_SIZE)
                if cell not in occupied:
                    free_cells.append(cell)
        if free_cells:
            self.position = choice(free_cells)

    def draw(self):
        """Рисует яблоко."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка: цепочка сегментов и направление движения."""

    def __init__(self):
        """Создаёт змейку из одного сегмента в центре поля."""
        super().__init__(body_color=SNAKE_COLOR)
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.length = 1
        self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применяет направление, отложенное обработчиком клавиш."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Сдвигает змейку на ячейку, телепортируя её через стены."""
        head_x, head_y = self.get_head_position()
        step_x, step_y = self.direction
        new_head = (
            (head_x + step_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + step_y * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.position = new_head
        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def draw(self):
        """Рисует тело, голову с глазами и затирает покинутые клетки."""
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        head_position = self.get_head_position()
        for position in self.positions[1:]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect, border_radius=6)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1, border_radius=6)

        head_rect = pygame.Rect(head_position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, HEAD_COLOR, head_rect, border_radius=7)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1, border_radius=7)
        self._draw_eyes(head_rect)

    def _draw_eyes(self, head_rect):
        """Рисует два глаза со зрачками по ходу движения."""
        center_x, center_y = head_rect.center
        step_x, step_y = self.direction
        for dx, dy in EYE_OFFSETS[self.direction]:
            eye_x = center_x + dx
            eye_y = center_y + dy
            pygame.draw.circle(screen, EYE_COLOR, (eye_x, eye_y), EYE_RADIUS)
            pupil = (
                eye_x + step_x * PUPIL_RADIUS,
                eye_y + step_y * PUPIL_RADIUS,
            )
            pygame.draw.circle(screen, PUPIL_COLOR, pupil, PUPIL_RADIUS)

    def reset(self):
        """Возвращает змейку в исходное состояние в центре поля."""
        self.position = (
            (GRID_WIDTH // 2) * GRID_SIZE,
            (GRID_HEIGHT // 2) * GRID_SIZE,
        )
        self.positions = [self.position]
        self.direction = choice((UP, DOWN, LEFT, RIGHT))
        self.next_direction = None
        self.length = 1
        self.last = None
        screen.fill(BOARD_BACKGROUND_COLOR)


def handle_keys(game_object):
    """Передаёт змейке направление, выбранное игроком."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Запускает игровой цикл «Змейки»."""
    pygame.init()
    snake = Snake()
    apple = Apple()
    apple.randomize_position(snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()

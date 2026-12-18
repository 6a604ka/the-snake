# the_snake — «Изгиб Питона»

Финальный проект спринта «ООП и другие полезные вещи»: игра «Змейка» на pygame.

## Запуск

```powershell
python -m pip install -r requirements.txt
python the_snake.py
```

Управление — стрелки. Стены проходимы (телепорт на противоположный край),
разворот на 180° запрещён, столкновение с собой — рестарт.
Скорость — `SPEED = 8` кадров в секунду (константа в начале файла).

## Проверки

```powershell
python -m flake8 the_snake.py
python -m pytest
```

flake8 — без замечаний; pytest — 37 passed.

## Устройство `the_snake.py`

- Константы поля и цветов: `SCREEN_WIDTH`, `SCREEN_HEIGHT`, `GRID_SIZE`, ...
- `GameObject` — базовый класс: `position`, `body_color`, `draw()`
  (наследник обязан переопределить).
- `Apple(GameObject)` — яблоко; `randomize_position(occupied)` выбирает
  случайную свободную клетку (не внутри змейки).
- `Snake(GameObject)` — змейка: список `positions` (голова — `[0]`),
  `direction`, `next_direction`, `length`, `last`; методы
  `get_head_position`, `update_direction`, `move`, `draw`, `_draw_eyes`,
  `reset`.
- `handle_keys(game_object)` — читает события pygame и запоминает
  направление в `next_direction` (без разворота на 180°).
- `main()` — игровой цикл: `clock.tick(SPEED)` → клавиши → движение →
  яблоко/столкновение → отрисовка.

## Тесты

`tests/` — контракт автотестов Практикума: структура модуля (имена классов,
методов, констант) и запуск `main()` с подменённым `clock`, который
останавливает бесконечный цикл после первого тика.

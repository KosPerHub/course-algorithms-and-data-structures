# -*- coding: utf-8 -*-
"""Лабиринты: генерация алгоритмом Прима, решение поиском в ширину (BFS, алгоритм Ли)."""

import random
from collections import deque
from typing import Optional

WALL = "1"
PASSAGE = "0"
MAX_SIZE = 500  # предел клеток по стороне, чтобы не съесть всю память
DIRECTIONS = ((-2, 0), (0, 2), (2, 0), (0, -2))  # соседи клетки через стену
STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))  # шаги решателя по сетке


def validate_grid(labyrinth: list) -> None:
    """Проверяет, что лабиринт — прямоугольная сетка из строк '0' и '1'."""
    if not isinstance(labyrinth, list) or not labyrinth:
        raise ValueError("Лабиринт пуст.")
    cols = None
    for row in labyrinth:
        if not isinstance(row, list) or not row:
            raise ValueError("Строки лабиринта должны быть непустыми списками.")
        if cols is None:
            cols = len(row)
        elif len(row) != cols:
            raise ValueError("Лабиринт должен быть прямоугольным: строки разной длины.")
        for cell in row:
            if cell not in (WALL, PASSAGE):
                raise ValueError("Клетки должны быть строками '0' (проход) или '1' (стена).")


def check_point(labyrinth: list, point, name: str) -> tuple:
    """Проверяет точку (строка, столбец): формат, границы, что это проход; возвращает кортеж."""
    if not isinstance(point, (tuple, list)) or len(point) != 2:
        raise ValueError(f"{name}: точка должна быть парой (строка, столбец).")
    row, col = point
    for value in (row, col):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name}: координаты должны быть целыми числами.")
    if not (0 <= row < len(labyrinth) and 0 <= col < len(labyrinth[0])):
        raise ValueError(f"{name}: точка ({row}, {col}) вне лабиринта.")
    if labyrinth[row][col] != PASSAGE:
        raise ValueError(f"{name}: точка ({row}, {col}) — стена, нужен проход.")
    return row, col


def find_border_passages(labyrinth: list) -> list:
    """Проходы на внешней границе — кандидаты во вход и выход, в порядке обхода по строкам."""
    if not labyrinth or not labyrinth[0]:
        return []
    rows, cols = len(labyrinth), len(labyrinth[0])
    points = []
    for row in range(rows):
        for col in range(cols):
            if row in (0, rows - 1) or col in (0, cols - 1):
                if labyrinth[row][col] == PASSAGE:
                    points.append((row, col))
    return points


def resolve_endpoints(labyrinth: list, start: Optional[tuple] = None,
                      end: Optional[tuple] = None) -> Optional[tuple]:
    """Подбирает вход и выход: явные точки либо первый/последний проход на границе.

    Возвращает None, если проходов на границе меньше двух — входа и выхода нет.
    """
    if start is not None and end is not None:
        return start, end
    border = find_border_passages(labyrinth)
    if len(border) < 2:
        return None
    return (border[0] if start is None else start,
            border[-1] if end is None else end)


def solve_maze(labyrinth: list, start: Optional[tuple] = None,
               end: Optional[tuple] = None) -> list:
    """Ищет кратчайший путь BFS (алгоритм Ли), возвращает список точек [строка, столбец].

    Без явных точек вход/выход — проходы на внешней границе; если их меньше двух
    или пути нет — возвращается пустой список.
    """
    validate_grid(labyrinth)
    rows, cols = len(labyrinth), len(labyrinth[0])
    points = resolve_endpoints(labyrinth, start, end)
    if points is None:
        return []  # у лабиринта нет входа и выхода
    start, end = points
    start = check_point(labyrinth, start, "Начальная точка")
    end = check_point(labyrinth, end, "Конечная точка")
    if start == end:
        return [list(start)]

    # волна: parent хранит, откуда пришли в каждую ячейку
    parent = [[None] * cols for _ in range(rows)]
    parent[start[0]][start[1]] = start
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        if (row, col) == end:
            break
        for dr, dc in STEPS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if labyrinth[nr][nc] == PASSAGE and parent[nr][nc] is None:
                    parent[nr][nc] = (row, col)
                    queue.append((nr, nc))
    if parent[end[0]][end[1]] is None:
        return []  # волна не дошла до финиша

    # восстанавливаем путь от финиша к старту
    way = []
    point = end
    while point != start:
        way.append(list(point))
        point = parent[point[0]][point[1]]
    way.append(list(start))
    way.reverse()
    return way


class Maze:
    """Лабиринт с толстыми стенами: сетка (2*height+1) x (2*width+1) из '0'/'1'.

    Клетки — в нечётных координатах. list_maze — сетка, list_way — найденный путь.
    Генерация — случайный Прим: остовное дерево на графе клеток (идеальный лабиринт).
    """

    def __init__(self, height: int, width: int, seed: Optional[int] = None) -> None:
        """Создаёт лабиринт заданного размера в клетках (без генерации)."""
        for name, value in (("Высота", height), ("Ширина", width)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"{name} должна быть целым числом от 1 до {MAX_SIZE}.")
            if not 1 <= value <= MAX_SIZE:
                raise ValueError(f"{name} должна быть целым числом от 1 до {MAX_SIZE}.")
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
            raise ValueError("Seed должен быть целым числом.")
        self.height = height
        self.width = width
        self.list_maze: list = []
        self.list_way: list = []
        self._rng = random.Random(seed)

    def init_base_data(self) -> list:
        """Базовая сетка: все стены, открыты стартовая клетка, вход и выход на границах."""
        rows, cols = 2 * self.height + 1, 2 * self.width + 1
        grid = [[WALL] * cols for _ in range(rows)]
        grid[1][1] = PASSAGE  # стартовая клетка, с неё растёт дерево Прима
        grid[0][1] = PASSAGE  # вход на верхней границе
        grid[rows - 1][cols - 2] = PASSAGE  # выход на нижней границе
        return grid

    def collect_walls(self, cell: tuple) -> list:
        """Стены-кандидаты вокруг клетки: пары (стена, клетка за ней), если та ещё закрыта."""
        walls = []
        row, col = cell
        for dr, dc in DIRECTIONS:
            nr, nc = row + dr, col + dc
            if 1 <= nr <= 2 * self.height - 1 and 1 <= nc <= 2 * self.width - 1:
                if self.list_maze[nr][nc] == WALL:
                    walls.append(((row + dr // 2, col + dc // 2), (nr, nc)))
        return walls

    def choose_wall(self, walls: list) -> int:
        """Индекс случайной стены-кандидата (отдельный метод — подменяется в тестах)."""
        return self._rng.randrange(len(walls))

    def carve_wall(self, wall: tuple) -> list:
        """Ломает стену и клетку за ней, возвращает обновлённую сетку."""
        (wall_row, wall_col), (cell_row, cell_col) = wall
        self.list_maze[wall_row][wall_col] = PASSAGE
        self.list_maze[cell_row][cell_col] = PASSAGE
        return self.list_maze

    def generate(self) -> list:
        """Генерирует идеальный лабиринт алгоритмом Прима и возвращает сетку."""
        self.list_maze = self.init_base_data()
        self.list_way = []
        walls = self.collect_walls((1, 1))
        while walls:
            index = self.choose_wall(walls)
            wall = walls[index]
            walls[index] = walls[-1]  # O(1)-удаление: меняем с последней и снимаем хвост
            walls.pop()
            cell = wall[1]
            if self.list_maze[cell[0]][cell[1]] == PASSAGE:
                continue  # стену уже сломали с другой стороны — пропускаем дубликат
            self.list_maze = self.carve_wall(wall)
            walls.extend(self.collect_walls(cell))
        return self.list_maze

    def solve_maze(self, start: Optional[tuple] = None, end: Optional[tuple] = None) -> list:
        """Решает лабиринт BFS (вход/выход — проходы на границе), сохраняет путь в list_way."""
        if not self.list_maze:
            raise ValueError("Лабиринт ещё не сгенерирован — сначала вызовите generate().")
        self.list_way = solve_maze(self.list_maze, start, end)
        return self.list_way


def generate_maze(height: int, width: int, seed: Optional[int] = None) -> list:
    """Генерирует лабиринт Прима размера height x width клеток, возвращает сетку '0'/'1'.

    Сетка (2*height+1) x (2*width+1): '1' — стена, '0' — проход.
    Вход — прорезь (0, 1), выход — (2*height, 2*width-1). seed фиксирует случайность.
    """
    labyrinth = Maze(height, width, seed)
    return labyrinth.generate()

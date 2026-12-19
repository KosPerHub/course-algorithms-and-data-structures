# -*- coding: utf-8 -*-
"""Тесты генерации (Прим) и решения (BFS) лабиринта — по шаблону преподавателя."""
# pylint: disable=redefined-outer-name
# pytest передаёт фикстуры mocker/tmp_path как аргументы — это нормально

import pytest
from pytest_mock import MockerFixture
from PIL import Image

import maze
import maze_io
from maze import Maze


def _rows(*lines: str) -> list:
    """Превращает строки '101' в списки символов — так удобнее писать фикстуры."""
    return [list(line) for line in lines]


@pytest.mark.parametrize(
    argnames=["height", "width", "expected", "way"],
    argvalues=[
        (
            1, 1,
            _rows("101", "101", "101"),
            [[0, 1], [1, 1], [2, 1]],
        ),
        (
            2, 2,
            _rows("10111", "10101", "10101", "10001", "11101"),
            [[0, 1], [1, 1], [2, 1], [3, 1], [3, 2], [3, 3], [4, 3]],
        ),
    ],
)
def test_maze(mocker: MockerFixture, height: int, width: int, expected: list, way: list) -> None:
    """Генерация и решение: случайный выбор стены подменён детерминированным правилом."""
    # аналог шаблона преподавателя: mocker.patch подменяет шаг алгоритма;
    # у Прима шаг один — choose_wall; берём последнюю стену, результат становится точным
    mocker.patch(
        "maze.Maze.choose_wall",
        autospec=True,
        side_effect=lambda _self, walls: len(walls) - 1,
    )
    labyrinth = Maze(height=height, width=width)
    labyrinth.generate()
    labyrinth.solve_maze()
    assert labyrinth.list_maze == expected
    assert labyrinth.list_way == way


def _flood(labyrinth: list, start: tuple) -> set:
    """Обход по проходам ('0') — множество достижимых ячеек (для проверки связности)."""
    seen = {start}
    queue = [start]
    while queue:
        row, col = queue.pop()
        for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
            nr, nc = row + dr, col + dc
            if 0 <= nr < len(labyrinth) and 0 <= nc < len(labyrinth[0]):
                if labyrinth[nr][nc] == "0" and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    queue.append((nr, nc))
    return seen


@pytest.mark.parametrize("height, width, seed", [(1, 1, 1), (3, 3, 2), (5, 7, 42), (10, 12, 7)])
def test_perfect_maze(height: int, width: int, seed: int) -> None:
    """Идеальный лабиринт: все клетки открыты, проходов ровно 2*h*w+1, всё связно."""
    labyrinth = maze.generate_maze(height, width, seed)
    rows, cols = 2 * height + 1, 2 * width + 1
    assert len(labyrinth) == rows
    assert all(len(row) == cols for row in labyrinth)
    for row in range(1, rows, 2):
        for col in range(1, cols, 2):
            assert labyrinth[row][col] == "0"
    passages = sum(row.count("0") for row in labyrinth)
    assert passages == 2 * height * width + 1  # дерево: клетки + рёбра + вход/выход
    assert len(_flood(labyrinth, (1, 1))) == passages


def test_seed_reproducible() -> None:
    """Один seed — один и тот же лабиринт, разные seed — разные."""
    assert maze.generate_maze(6, 8, seed=123) == maze.generate_maze(6, 8, seed=123)
    assert maze.generate_maze(6, 8, seed=123) != maze.generate_maze(6, 8, seed=124)


@pytest.mark.parametrize("height, width",
                         [(0, 5), (-1, 3), (3, 0), (501, 5), (2.5, 3), (True, 3), ("3", 3)])
def test_bad_sizes(height, width) -> None:
    """Некорректные размеры отсекаются с ValueError."""
    with pytest.raises(ValueError):
        Maze(height, width)


SIMPLE = _rows("10111", "10001", "11101", "10001", "10111")


def test_solve_shortest() -> None:
    """BFS находит кратчайший путь в известном лабиринте."""
    assert maze.solve_maze(SIMPLE, (1, 1), (3, 3)) == [[1, 1], [1, 2], [1, 3], [2, 3], [3, 3]]


def test_solve_no_path() -> None:
    """Финиш отрезан стеной — путь пустой список."""
    blocked = _rows("10111", "10001", "11111", "10001", "10111")
    assert not maze.solve_maze(blocked, (1, 1), (3, 3))


def test_solve_start_equals_end() -> None:
    """Старт совпадает с финишем — путь из одной точки."""
    assert maze.solve_maze(SIMPLE, (1, 1), (1, 1)) == [[1, 1]]


@pytest.mark.parametrize("grid", [
    _rows("111", "101", "101"),  # случай преподавателя: на границе только один проход
    _rows("111", "101", "111"),  # граница глухая полностью
])
def test_maze_without_entrance_and_exit(grid: list) -> None:
    """Меньше двух проходов на границе — входа и выхода нет, решения нет."""
    assert not maze.solve_maze(grid)


def test_default_endpoints_are_border_openings() -> None:
    """Без явных точек путь идёт от входа на границе до выхода на границе."""
    labyrinth = maze.generate_maze(1, 1, seed=1)
    assert maze.solve_maze(labyrinth) == [[0, 1], [1, 1], [2, 1]]


def test_explicit_points_inside_closed_maze() -> None:
    """Явные точки — это запрос пути между клетками, он работает и без входа/выхода."""
    grid = _rows("111", "101", "101")
    assert maze.solve_maze(grid, (1, 1), (2, 1)) == [[1, 1], [2, 1]]


@pytest.mark.parametrize("start", [(1, 0), (9, 9), (0, 0), ("1", 1), (1,), (True, 1)])
def test_solve_bad_start(start) -> None:
    """Старт на стене, вне сетки или неверного формата — ValueError."""
    with pytest.raises(ValueError):
        maze.solve_maze(SIMPLE, start, (3, 3))


@pytest.mark.parametrize("grid", [[], [[]], [["0"], ["0", "0"]], [["0", "2"]], [[0, 1]], "101"])
def test_bad_grids(grid) -> None:
    """Пустые, рваные и не-0/1 сетки отсекаются."""
    with pytest.raises(ValueError):
        maze.solve_maze(grid)


def test_text_roundtrip(tmp_path) -> None:
    """Сохранение и загрузка текста возвращают тот же лабиринт."""
    labyrinth = maze.generate_maze(3, 4, seed=9)
    file_path = str(tmp_path / "maze.txt")
    maze_io.save_text(labyrinth, file_path)
    assert maze_io.load_text(file_path) == labyrinth


@pytest.mark.parametrize("content", [
    "",
    "   \n\n",
    "abc",
    "3 3",
    "3 3\n101\n101\n10\n",
    "3 3\n101\n10x\n101\n",
    "3 4\n101\n101\n101\n",
    "0 3\n101\n",
    "3 3\n101\n101\n101\n101\n",
])
def test_load_bad_files(tmp_path, content: str) -> None:
    """Пустые и битые файлы дают понятную ValueError, а не падение."""
    file_path = tmp_path / "bad.txt"
    file_path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        maze_io.load_text(str(file_path))


def test_load_spaces_and_bom(tmp_path) -> None:
    """Пробелы между цифрами и BOM не мешают загрузке."""
    file_path = tmp_path / "maze.txt"
    file_path.write_text("3 3\n1 0 1\n1 0 1\n1 0 1\n", encoding="utf-8-sig")
    assert maze_io.load_text(str(file_path)) == _rows("101", "101", "101")


def test_load_missing_file(tmp_path) -> None:
    """Несуществующий файл — понятная ошибка."""
    with pytest.raises(ValueError):
        maze_io.load_text(str(tmp_path / "nope.txt"))


@pytest.mark.parametrize("name", ["maze.png", "maze.jpg", "maze.JPEG"])
def test_save_image(tmp_path, name: str) -> None:
    """Картинка сохраняется в нужном формате и нужного размера."""
    labyrinth = maze.generate_maze(2, 3, seed=5)
    file_path = str(tmp_path / name)
    maze_io.save_image(labyrinth, file_path, scale=7)
    with Image.open(file_path) as image:
        assert image.size == (7 * 7, 5 * 7)  # сетка 5x7, масштаб 7


def test_save_image_with_path(tmp_path) -> None:
    """Картинка с путём и метками входа/выхода сохраняется без ошибок."""
    labyrinth = maze.generate_maze(3, 3, seed=11)
    way = maze.solve_maze(labyrinth)
    file_path = str(tmp_path / "solved.png")
    maze_io.save_image(labyrinth, file_path, scale=5, way=way, endpoints=((0, 1), (6, 5)))
    with Image.open(file_path) as image:
        assert image.size == (35, 35)


@pytest.mark.parametrize("scale", [0, -3, 2.5, True, 100000])
def test_bad_scale(scale) -> None:
    """Плохой масштаб отсекается до создания файла."""
    with pytest.raises(ValueError):
        maze_io.save_image(_rows("101", "101", "101"), "x.png", scale=scale)


def test_bad_extension() -> None:
    """Неизвестное расширение картинки — ValueError."""
    with pytest.raises(ValueError):
        maze_io.save_image(_rows("101", "101", "101"), "maze.bmp")


def test_corner_passage_not_inverted() -> None:
    """Проход в углу (0,0) не инвертирует трактовку стен и проходов."""
    grid = _rows("010", "000", "010")
    assert maze.solve_maze(grid, (1, 1), (1, 1)) == [[1, 1]]


def test_save_creates_folders(tmp_path) -> None:
    """Сохранение текста само создаёт недостающие папки."""
    labyrinth = maze.generate_maze(2, 2, seed=3)
    file_path = str(tmp_path / "deep" / "nested" / "maze.txt")
    maze_io.save_text(labyrinth, file_path)
    assert maze_io.load_text(file_path) == labyrinth


def test_save_image_creates_folders(tmp_path) -> None:
    """Картинка сохраняется в автоматически созданную папку."""
    labyrinth = maze.generate_maze(2, 2, seed=4)
    file_path = str(tmp_path / "pics" / "maze.png")
    maze_io.save_image(labyrinth, file_path, scale=3)
    with Image.open(file_path) as image:
        assert image.size == (15, 15)

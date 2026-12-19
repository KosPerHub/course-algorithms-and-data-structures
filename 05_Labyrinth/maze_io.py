# -*- coding: utf-8 -*-
"""Чтение и запись лабиринтов: текстовый формат и картинки PNG/JPG."""

import os
from typing import Any, Optional

from maze import PASSAGE, WALL, check_point, validate_grid

COLOR_WALL = (0, 0, 0)
COLOR_PASSAGE = (255, 255, 255)
COLOR_PATH = (220, 40, 40)
COLOR_START = (40, 180, 60)
COLOR_END = (40, 80, 220)
MAX_IMAGE_SIDE = 10000  # px, чтобы случайный --scale 999999 не съел память


def _ensure_parent_dir(file_path: str) -> None:
    """Создаёт папку для файла, если её ещё нет."""
    parent = os.path.dirname(os.path.abspath(file_path))
    if parent:
        os.makedirs(parent, exist_ok=True)


def _check_file_path(file_path: str) -> None:
    """Проверяет, что путь к файлу — непустая строка."""
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("Путь к файлу не может быть пустой строкой.")


def save_text(labyrinth: list, file_path: str) -> None:
    """Сохраняет лабиринт в текст: первая строка 'строки столбцы', дальше строки из 0/1."""
    validate_grid(labyrinth)
    _check_file_path(file_path)
    rows, cols = len(labyrinth), len(labyrinth[0])
    body = "\n".join("".join(row) for row in labyrinth)
    try:
        _ensure_parent_dir(file_path)
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(f"{rows} {cols}\n{body}\n")
    except OSError as err:
        raise ValueError(f"Не удалось записать файл '{file_path}': {err}.") from err


def _parse_header(line: str) -> tuple:
    """Разбирает заголовок 'строки столбцы'."""
    parts = line.split()
    if len(parts) != 2:
        raise ValueError(
            "Заголовок должен содержать два числа: строки и столбцы, например '21 31'.")
    try:
        rows, cols = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError("Заголовок должен содержать два целых числа (строки столбцы).") from None
    if rows < 1 or cols < 1:
        raise ValueError("Размеры в заголовке должны быть не меньше 1.")
    return rows, cols


def _parse_rows(body: list, cols: int) -> list:
    """Проверяет строки лабиринта и превращает их в списки символов."""
    labyrinth = []
    for number, line in enumerate(body, start=1):
        line = line.replace(" ", "")  # допускаем и '1 0 1', и '101'
        if len(line) != cols:
            raise ValueError(f"Строка {number}: длина {len(line)}, ожидалось {cols}.")
        for symbol in line:
            if symbol not in (WALL, PASSAGE):
                raise ValueError(f"Строка {number}: символ '{symbol}' недопустим (нужны 0 и 1).")
        labyrinth.append(list(line))
    return labyrinth


def load_text(file_path: str) -> list:
    """Загружает лабиринт из текста: заголовок с размерами + строки из 0/1.

    Пустые строки игнорируются, пробелы между цифрами и BOM допускаются.
    """
    _check_file_path(file_path)
    try:
        with open(file_path, "r", encoding="utf-8-sig") as file:
            raw_lines = file.read().splitlines()
    except FileNotFoundError:
        raise ValueError(f"Файл '{file_path}' не найден.") from None
    except UnicodeDecodeError:
        raise ValueError(
            f"Не удалось прочитать '{file_path}': файл не в кодировке UTF-8.") from None
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл '{file_path}': {err}.") from err

    lines = [line.strip() for line in raw_lines]
    lines = [line for line in lines if line]
    if not lines:
        raise ValueError(f"Файл '{file_path}' пуст: нет ни заголовка, ни строк лабиринта.")
    rows, cols = _parse_header(lines[0])
    body = lines[1:]
    if not body:
        raise ValueError("В файле есть только заголовок — нет строк лабиринта.")
    if len(body) != rows:
        raise ValueError(f"В заголовке строк: {rows}, а в файле: {len(body)}.")
    return _parse_rows(body, cols)


def _draw_cell(draw: Any, row: int, col: int, scale: int, color: tuple) -> None:
    """Закрашивает одну ячейку сетки квадратом scale x scale."""
    draw.rectangle([col * scale, row * scale,
                    (col + 1) * scale - 1, (row + 1) * scale - 1], fill=color)


def _render(labyrinth: list, scale: int, way: Optional[list], endpoints: Optional[tuple]) -> Any:
    """Рисует сетку на холсте: стены, путь, метки входа и выхода."""
    # Pillow нужен только для картинок — текстовые команды работают и без него
    from PIL import Image, ImageDraw  # pylint: disable=import-outside-toplevel

    rows, cols = len(labyrinth), len(labyrinth[0])
    image = Image.new("RGB", (cols * scale, rows * scale), COLOR_PASSAGE)
    draw = ImageDraw.Draw(image)
    for row in range(rows):
        for col in range(cols):
            if labyrinth[row][col] == WALL:
                _draw_cell(draw, row, col, scale, COLOR_WALL)
    if way:
        for row, col in way:
            _draw_cell(draw, row, col, scale, COLOR_PATH)
    if endpoints:
        for point, color in zip(endpoints, (COLOR_START, COLOR_END)):
            _draw_cell(draw, point[0], point[1], scale, color)
    return image


def save_image(labyrinth: list, file_path: str, scale: int = 20,
               way: Optional[list] = None, endpoints: Optional[tuple] = None) -> None:
    """Сохраняет лабиринт в PNG/JPG: стены чёрные, проходы белые.

    Путь — красный, вход — зелёный, выход — синий.
    """
    validate_grid(labyrinth)
    _check_file_path(file_path)
    if not isinstance(scale, int) or isinstance(scale, bool) or not 1 <= scale <= 1000:
        raise ValueError("Масштаб (--scale) должен быть целым числом от 1 до 1000.")
    rows, cols = len(labyrinth), len(labyrinth[0])
    if max(rows, cols) * scale > MAX_IMAGE_SIDE:
        raise ValueError(f"Картинка больше {MAX_IMAGE_SIDE} px по стороне — уменьшите --scale.")
    extension = os.path.splitext(file_path)[1].lower()
    if extension not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Изображение можно сохранить только в .png, .jpg или .jpeg.")
    if way:
        way = [check_point(labyrinth, point, "Точка пути") for point in way]
    if endpoints is not None:
        if len(endpoints) != 2:
            raise ValueError("endpoints — это пара точек: (вход, выход).")
        endpoints = tuple(check_point(labyrinth, point, name)
                          for point, name in zip(endpoints, ("Вход", "Выход")))
    image = _render(labyrinth, scale, way, endpoints)
    try:
        _ensure_parent_dir(file_path)
        image.save(file_path)
    except (OSError, ValueError) as err:
        raise ValueError(f"Не удалось сохранить изображение '{file_path}': {err}.") from err

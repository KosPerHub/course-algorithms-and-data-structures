# -*- coding: utf-8 -*-
"""Консольная утилита лабиринтов: генерация (Прим) и решение (BFS/Ли)."""

import argparse
import os
import random

import maze
import maze_io


def parse_point(text: str) -> tuple:
    """Разбирает точку вида 'строка,столбец', например '1,1'."""
    parts = text.split(",")
    if len(parts) != 2:
        raise ValueError("Точка должна быть в формате 'строка,столбец', например '1,1'.")
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError(f"Точка '{text}' должна содержать два целых числа.") from None


def _check_path(path: str, option: str) -> None:
    """Проверяет, что путь к файлу не пустая строка."""
    if not path or not path.strip():
        raise ValueError(f"Путь к файлу ({option}) не может быть пустой строкой.")


def _resolve_output_path(file_path: str, out_dir: str) -> str:
    """Если в пути нет папки — кладём файл в out_dir."""
    if not out_dir or not out_dir.strip():
        raise ValueError("Папка вывода (--out-dir) не может быть пустой строкой.")
    if os.path.dirname(file_path):
        return file_path  # пользователь явно указал папку
    return os.path.join(out_dir, file_path)


def run_generate(args: argparse.Namespace) -> None:
    """Генерирует лабиринт и сохраняет его в указанные файлы."""
    if not args.image and not args.text:
        print("Ошибка: укажите хотя бы один файл вывода: --image или --text.")
        return
    seed = args.seed if args.seed is not None else random.randrange(2 ** 31)
    labyrinth = maze.generate_maze(args.height, args.width, seed)
    rows, cols = len(labyrinth), len(labyrinth[0])
    start, end = (1, 1), (rows - 2, cols - 2)

    print("Сгенерирован лабиринт алгоритмом Прима (случайное остовное дерево).")
    print(f"Размер: {args.height}x{args.width} клеток (высота x ширина), сетка {rows}x{cols}.")
    print(f"Представление: толстые стены, '1' — стена, '0' — проход; вход {start}, выход {end}.")
    print(f"Seed: {seed} — повторите с --seed {seed}, чтобы получить тот же лабиринт.")

    if args.image:
        _check_path(args.image, "--image")
        image_path = _resolve_output_path(args.image, args.out_dir)
        maze_io.save_image(labyrinth, image_path, scale=args.scale, endpoints=(start, end))
        print(f"Изображение сохранено: {image_path} ({cols * args.scale}x{rows * args.scale} px, "
              f"масштаб {args.scale} px на ячейку сетки; стены чёрные, проходы белые, "
              "вход зелёный, выход синий).")
    if args.text:
        _check_path(args.text, "--text")
        text_path = _resolve_output_path(args.text, args.out_dir)
        maze_io.save_text(labyrinth, text_path)
        print(f"Текст сохранён: {text_path} (первая строка '{rows} {cols}' — размеры сетки, "
              f"далее {rows} строк по {cols} символов 0/1).")


def run_solve(args: argparse.Namespace) -> None:
    """Загружает лабиринт из текста, решает его и печатает путь."""
    _check_path(args.input, "--input")
    labyrinth = maze_io.load_text(args.input)
    rows, cols = len(labyrinth), len(labyrinth[0])
    start = parse_point(args.start) if args.start is not None else (1, 1)
    end = parse_point(args.end) if args.end is not None else (rows - 2, cols - 2)

    print(f"Загружен лабиринт: {args.input} (сетка {rows}x{cols}, '1' — стена, '0' — проход).")
    print("Алгоритм решения: BFS (волновой алгоритм Ли), кратчайший путь.")
    way = maze.solve_maze(labyrinth, start, end)
    if not way:
        print(f"Путь из {start} в {end} не найден.")
        if args.image:
            _check_path(args.image, "--image")
            image_path = _resolve_output_path(args.image, args.out_dir)
            maze_io.save_image(labyrinth, image_path, scale=args.scale, endpoints=(start, end))
            print(f"Изображение сохранено без пути: {image_path}.")
        return
    print(f"Начальная точка: {start}, конечная точка: {end}.")
    print(f"Длина пути: {len(way)} ячеек сетки ({(len(way) + 1) // 2} клеток лабиринта).")
    print("Путь (строка, столбец):")
    print(way)
    if args.image:
        _check_path(args.image, "--image")
        image_path = _resolve_output_path(args.image, args.out_dir)
        maze_io.save_image(labyrinth, image_path, scale=args.scale,
                           way=way, endpoints=(start, end))
        print(f"Изображение сохранено: {image_path} ({cols * args.scale}x{rows * args.scale} px, "
              "путь красный, вход зелёный, выход синий).")


def main() -> None:
    """Настраивает аргументы и запускает нужную команду."""
    parser = argparse.ArgumentParser(description="Утилита генерации и решения лабиринтов")
    commands = parser.add_subparsers(dest="command", required=True)

    gen = commands.add_parser("generate", help="сгенерировать лабиринт и сохранить в файлы")
    gen.add_argument("-H", "--height", type=int, required=True, help="высота в клетках (1..500)")
    gen.add_argument("-W", "--width", type=int, required=True, help="ширина в клетках (1..500)")
    gen.add_argument("--seed", type=int, default=None, help="seed для повторяемой генерации")
    gen.add_argument("--image", type=str, default=None, help="имя/путь картинки (.png/.jpg)")
    gen.add_argument("--text", type=str, default=None, help="имя/путь текстового файла")
    gen.add_argument("--scale", type=int, default=20, help="пикселей на ячейку сетки (1..1000)")
    gen.add_argument("--out-dir", type=str, default="output",
                     help="папка для результатов, если в имени файла нет папки (по умолчанию output)")

    solve = commands.add_parser("solve", help="решить лабиринт из текстового файла")
    solve.add_argument("-i", "--input", type=str, required=True, help="текстовый файл лабиринта")
    solve.add_argument("-o", "--image", type=str, default=None, help="имя/путь картинки с путём")
    solve.add_argument("--start", type=str, default=None,
                       help="старт 'строка,столбец' (умолч. 1,1)")
    solve.add_argument("--end", type=str, default=None,
                       help="финиш 'строка,столбец' (умолч. rows-2,cols-2)")
    solve.add_argument("--scale", type=int, default=20, help="пикселей на ячейку сетки (1..1000)")
    solve.add_argument("--out-dir", type=str, default="output",
                       help="папка для картинки, если в имени файла нет папки (по умолчанию output)")

    args = parser.parse_args()
    try:
        if args.command == "generate":
            run_generate(args)
        else:
            run_solve(args)
    except ImportError:
        print("Ошибка: для работы с изображениями установите Pillow: pip install Pillow.")
    except ValueError as err:
        print(f"Ошибка: {err}")
    except OSError as err:
        print(f"Ошибка: не удалось выполнить файловую операцию: {err}.")


if __name__ == "__main__":
    main()
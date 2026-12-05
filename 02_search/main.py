# -*- coding: utf-8 -*-
"""Консольная утилита для поиска подстрок."""

import argparse
import time
from typing import Callable, Any

import search


def timer_decorator(func: Callable) -> Callable:
    """Декоратор для замера времени выполнения функции."""
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        print(f"[Время выполнения: {end_time - start_time:.6f} сек.]")
        return result
    return wrapper


@timer_decorator
def run_search(args: argparse.Namespace) -> None:
    """Запускает поиск и выводит результат на экран."""
    # Получаем текст: либо из файла, либо из аргумента
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"Ошибка: Файл '{args.file}' не найден.")
            return
    else:
        text = args.string

    if not text:
        print("Ошибка: Не передана строка или файл для поиска.")
        return

    # Преобразуем строку подстрок в список
    sub_strings = [s.strip() for s in args.patterns.split(',')]
    
    # Если подстрока одна, передадим её как строку
    if len(sub_strings) == 1:
        sub_input = sub_strings[0]
    else:
        sub_input = sub_strings

    # Вызываем функцию поиска
    result = search.search(
        string=text,
        sub_string=sub_input,
        case_sensitivity=args.case,
        method=args.method,
        count=args.count
    )

    # Красиво выводим результат
    print("\n--- Результаты поиска ---")
    if isinstance(result, dict):
        for sub, indices in result.items():
            if indices:
                print(f"Подстрока '{sub}': найдена по индексам {indices}")
            else:
                print(f"Подстрока '{sub}': не найдена")
    else:
        if result:
            print(f"Подстрока '{sub_strings[0]}': найдена по индексам {result}")
        else:
            print(f"Подстрока '{sub_strings[0]}': не найдена")


def main() -> None:
    """Настройка аргументов командной строки и запуск."""
    parser = argparse.ArgumentParser(description="Утилита поиска подстрок")
    
    parser.add_argument('-s', '--string', type=str, help="Строка для поиска", default="")
    parser.add_argument('-f', '--file', type=str, help="Путь к файлу для поиска")
    parser.add_argument('-p', '--patterns', type=str, required=True, help="Подстрока или подстроки через запятую")
    parser.add_argument('-c', '--case', action='store_true', help="Учитывать регистр (по умолчанию False)")
    parser.add_argument('-m', '--method', type=str, choices=['first', 'last'], default='first', help="Направление поиска")
    parser.add_argument('-n', '--count', type=int, default=None, help="Количество вхождений для поиска")
    
    args = parser.parse_args()
    run_search(args)


if __name__ == "__main__":
    main()
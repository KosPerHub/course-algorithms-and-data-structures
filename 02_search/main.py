# -*- coding: utf-8 -*-

import argparse
import time
from typing import Callable, Any

import search


def timer_decorator(func: Callable) -> Callable:
    """Декоратор, который печатает время работы функции."""
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        print(f"[Время выполнения: {end_time - start_time:.6f} сек.]")
        return result
    return wrapper


@timer_decorator
def run_search(args: argparse.Namespace) -> None:
    """Основная функция: готовит данные, ищет и выводит результат."""
    # берём текст из файла или из строки
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                text = f.read()
        except FileNotFoundError:
            print(f"Ошибка: Файл '{args.file}' не найден.")
            return
    else:
        text = args.string

    # важно: None значит "не передали", а "" — это нормальная пустая строка
    if text is None:
        print("Ошибка: Не передан текст для поиска (используйте -s или -f).")
        return

    # подстроки разделяем по запятой
    sub_strings = [s.strip() for s in args.patterns.split(',')]

    # если подстрока одна — передаём строку, если несколько — список
    if len(sub_strings) == 1:
        sub_input = sub_strings[0]
    else:
        sub_input = sub_strings

    # запускаем поиск
    result = search.search(
        string=text,
        sub_string=sub_input,
        case_sensitivity=args.case,
        method=args.method,
        count=args.count
    )

    # печатаем то, что нашли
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
    """Настраиваем консольные аргументы и запускаем."""
    parser = argparse.ArgumentParser(description="Утилита поиска подстрок")

    # default=None, чтобы отличать пустую строку от отсутствия аргумента
    parser.add_argument('-s', '--string', type=str, help="Строка для поиска", default=None)
    parser.add_argument('-f', '--file', type=str, help="Путь к файлу для поиска")
    parser.add_argument('-p', '--patterns', type=str, required=True, help="Подстрока или подстроки через запятую")
    parser.add_argument('-c', '--case', action='store_true', help="Учитывать регистр (по умолчанию False)")
    parser.add_argument('-m', '--method', type=str, choices=['first', 'last'], default='first', help="Направление поиска")
    parser.add_argument('-n', '--count', type=int, default=None, help="Количество вхождений для поиска")

    args = parser.parse_args()
    run_search(args)


if __name__ == "__main__":
    main()

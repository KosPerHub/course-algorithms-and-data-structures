# -*- coding: utf-8 -*-
"""Консольная утилита интроспективной сортировки."""

import argparse
import random

import my_sort


def parse_data(raw_text: str, data_type: str) -> list:
    """Превращает строку в список чисел или строк."""
    # пустая строка — это нормально, возвращаем пустой список
    if not raw_text or not raw_text.strip():
        return []

    items = raw_text.split()

    if data_type == 'int':
        try:
            return [int(x) for x in items]
        except ValueError:
            raise ValueError("Некоторые данные не являются целыми числами.")
    return items


def main() -> None:
    """Настраиваем аргументы и запускаем сортировку."""
    parser = argparse.ArgumentParser(description="Утилита интроспективной сортировки")

    parser.add_argument('-s', '--string', type=str, default=None, help="Данные через пробел")
    parser.add_argument('-f', '--file', type=str, help="Путь к файлу с данными")
    parser.add_argument('-t', '--type', type=str, choices=['int', 'str'], default='int', help="Тип данных: int или str")
    parser.add_argument('-r', '--reverse', action='store_true', help="Сортировка по убыванию")
    parser.add_argument('-o', '--output', type=str, help="Файл для сохранения результата")
    parser.add_argument('--vis', action='store_true', help="Показать визуализацию сортировки")
    parser.add_argument('--size', type=int, default=20, help="Размер случайного списка для визуализации")

    args = parser.parse_args()

    # если попросили визуализацию
    if args.vis:
        if args.size < 1:
            print("Ошибка: Размер списка должен быть больше 0.")
            return

        import visualizer  # pylint: disable=import-outside-toplevel
        random_arr = [random.randint(1, 100) for _ in range(args.size)]
        print("Случайный список:", random_arr)
        sorted_arr = visualizer.visualize_sort(random_arr)
        print("Отсортировано:", sorted_arr)
        return

    # читаем данные из файла или из строки
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                raw_text = f.read()
        except FileNotFoundError:
            print(f"Ошибка: Файл '{args.file}' не найден.")
            return
        except OSError:
            print(f"Ошибка: Не удалось прочитать файл '{args.file}'.")
            return
    elif args.string is not None:
        raw_text = args.string
    else:
        print("Ошибка: Укажите файл (-f) или строку (-s).")
        return

    # превращаем текст в список
    try:
        data = parse_data(raw_text, args.type)
    except ValueError as e:
        print(f"Ошибка: {e}")
        return

    # сортируем
    sorted_data = my_sort.my_sort(data, reverse=args.reverse)

    # выводим результат
    result_str = " ".join(str(x) for x in sorted_data)
    print("\nОтсортированные данные:")
    print(result_str)

    # если указан выходной файл, записываем
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(result_str + "\n")
            print(f"\nРезультат сохранён в файл: {args.output}")
        except OSError:
            print(f"Ошибка: Не удалось записать файл '{args.output}'.")


if __name__ == "__main__":
    main()
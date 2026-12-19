# -*- coding: utf-8 -*-
"""Консольная утилита поиска ближайшего объекта на карте."""

import argparse
import os
from typing import List, Optional, Tuple

from map_objects import MapObject, generate_objects, load_objects_from_file
from tree import KDTree


def build_tree(objects: List[MapObject]) -> KDTree:
    """Строит k-d дерево из списка объектов."""
    tree = KDTree()
    for obj in objects:
        tree.insert((obj.x, obj.y), obj)
    return tree


def find_objects_of_type(objects: List[MapObject], obj_type: str) -> List[MapObject]:
    """Фильтрует объекты по типу."""
    if obj_type is None or obj_type == "":
        return []
    return [obj for obj in objects if obj.obj_type == obj_type]


def find_nearest_in_list(
    objects: List[MapObject], query: Tuple[float, float]
) -> Optional[Tuple[Tuple[float, float], MapObject, float]]:
    """Ищет ближайший объект среди переданного списка."""
    if not objects:
        return None
    tree = build_tree(objects)
    res = tree.nearest_neighbor(query)
    if res is None:
        return None
    point, data, dist = res
    if isinstance(data, MapObject):
        return point, data, dist
    # на случай, если data нет — ищем по координатам
    for obj in objects:
        if obj.x == point[0] and obj.y == point[1]:
            return point, obj, dist
    return None


def load_objects(args: argparse.Namespace) -> List[MapObject]:
    """Загружает объекты из файла, либо из файла по умолчанию, либо генерирует."""
    if args.file:
        return load_objects_from_file(args.file)
    if args.random > 0:
        return generate_objects(args.random, seed=42)

    default_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "objects.txt")
    if os.path.exists(default_file):
        return load_objects_from_file(default_file)
    return generate_objects(20, seed=42)


def main() -> None:
    """Точка входа в программу."""
    parser = argparse.ArgumentParser(description="Поиск ближайшего объекта на карте (k-d дерево)")
    parser.add_argument('-t', '--type', type=str, default=None, help="Тип объекта (магазин, кафе и т.д.)")
    parser.add_argument('-x', type=float, required=True, help="Координата X точки поиска")
    parser.add_argument('-y', type=float, required=True, help="Координата Y точки поиска")
    parser.add_argument('-r', '--radius', type=float, default=None, help="Радиус района поиска")
    parser.add_argument('-f', '--file', type=str, default=None, help="Файл с объектами (x y тип адрес)")
    parser.add_argument('--random', type=int, default=0, help="Сгенерировать N случайных объектов (seed=42)")
    parser.add_argument('--vis', action='store_true', help="Показать карту и результаты")
    parser.add_argument('--list', action='store_true', help="Вывести список всех объектов")

    args = parser.parse_args()

    try:
        objects = load_objects(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"Ошибка: {e}")
        return

    if not objects:
        print("Ошибка: Список объектов пуст.")
        return

    if args.list:
        print("Доступные объекты на карте:")
        for obj in objects:
            print(f"  {obj}")
        if not args.type and args.radius is None:
            return

    query = (args.x, args.y)
    tree = build_tree(objects)

    # Режим 1: поиск объектов в радиусе (район)
    if args.radius is not None:
        if args.radius < 0:
            print("Ошибка: Радиус не может быть отрицательным.")
            return

        found = tree.range_search_radius(query, args.radius)
        if args.type:
            found = [item for item in found if item[1] and item[1].obj_type == args.type]

        print(f"\nОбъекты в радиусе {args.radius} от точки ({args.x}, {args.y}):")
        if not found:
            print("  В заданном районе объектов не найдено.")
        else:
            found.sort(key=lambda item: item[2])
            for point, data, dist in found:
                obj = data if isinstance(data, MapObject) else None
                if obj:
                    print(f"  {obj.obj_type}: {obj.address} | координаты ({obj.x:.2f}, {obj.y:.2f}) | расстояние {dist:.2f}")
                else:
                    print(f"  Точка {point}, расстояние {dist:.2f}")

        if args.vis:
            import visualizer  # pylint: disable=import-outside-toplevel
            visualizer.visualize_map(objects, query=query, radius=args.radius)
        return

    # Режим 2: ближайший объект заданного типа
    if not args.type:
        print("Ошибка: Укажите тип объекта (-t) или радиус (-r).")
        return

    filtered = find_objects_of_type(objects, args.type)
    if not filtered:
        # подскажем, какие типы есть
        types = sorted({obj.obj_type for obj in objects})
        print(f"Ошибка: Объекты типа '{args.type}' не найдены. Доступные типы: {', '.join(types)}")
        return

    nearest = find_nearest_in_list(filtered, query)
    if nearest is None:
        print("Ближайший объект не найден.")
        return

    point, obj, dist = nearest
    print(f"\nБлижайший объект типа '{args.type}':")
    print(f"  Адрес: {obj.address}")
    print(f"  Координаты: ({obj.x:.2f}, {obj.y:.2f})")
    print(f"  Расстояние: {dist:.2f}")

    if args.vis:
        import visualizer  # pylint: disable=import-outside-toplevel
        visualizer.visualize_map(objects, query=query, nearest=nearest)


if __name__ == "__main__":
    main()
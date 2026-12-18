# -*- coding: utf-8 -*-
"""Консольная утилита поиска ближайшего объекта на карте."""

import argparse
from typing import List, Tuple, Optional

from kd_tree import KDTree
from map_objects import MapObject, generate_objects


def load_objects_from_file(file_path: str) -> List[MapObject]:
    """Загружает объекты из файла (x y type address)."""
    objects = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 4:
                    continue
                x, y = float(parts[0]), float(parts[1])
                obj_type = parts[2]
                address = " ".join(parts[3:])
                objects.append(MapObject(x, y, obj_type, address))
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл '{file_path}' не найден.") from None
    except ValueError:
        raise ValueError("Некорректный формат данных в файле.") from None
    return objects


def build_tree(objects: List[MapObject]) -> KDTree:
    """Строит k-d дерево из списка объектов."""
    tree = KDTree()
    for obj in objects:
        tree.insert((obj.x, obj.y))
    return tree


def find_nearest(
    objects: List[MapObject],
    query: Tuple[float, float],
    obj_type: str
) -> Tuple[Optional[MapObject], Optional[float]]:
    """Находит ближайший объект заданного типа."""
    filtered = [obj for obj in objects if obj.obj_type == obj_type]
    if not filtered:
        raise ValueError(f"Объекты типа '{obj_type}' не найдены.")

    sub_tree = build_tree(filtered)
    nearest_point, distance = sub_tree.nearest_neighbor(query)
    if nearest_point is None:
        return None, None

    for obj in filtered:
        if obj.x == nearest_point[0] and obj.y == nearest_point[1]:
            return obj, distance
    return None, None


def main() -> None:
    """Точка входа."""
    parser = argparse.ArgumentParser(description="Поиск ближайшего объекта на карте")
    parser.add_argument('-t', '--type', type=str, help="Тип объекта (кафе, магазин и т.д.)")
    parser.add_argument('-x', type=float, required=True, help="Координата X точки поиска")
    parser.add_argument('-y', type=float, required=True, help="Координата Y точки поиска")
    parser.add_argument('-f', '--file', type=str, help="Файл с объектами (x y type address)")
    parser.add_argument('-r', '--radius', type=float, help="Радиус поиска (район)")

    args = parser.parse_args()

    try:
        if args.file:
            objects = load_objects_from_file(args.file)
        else:
            objects = generate_objects(50)
    except (FileNotFoundError, ValueError) as e:
        print(f"Ошибка: {e}")
        return

    if not objects:
        print("Ошибка: Список объектов пуст.")
        return

    query = (args.x, args.y)
    tree = build_tree(objects)

    if args.radius is not None:
        if args.radius < 0:
            print("Ошибка: Радиус не может быть отрицательным.")
            return
        rect = (args.x - args.radius, args.y - args.radius,
                args.x + args.radius, args.y + args.radius)
        points = tree.range_search(rect)
        print(f"Объекты в радиусе {args.radius} от точки ({args.x}, {args.y}):")
        for p in points:
            print(f"  {p}")
        return

    if not args.type:
        print("Ошибка: Укажите тип объекта (-t) или радиус (-r).")
        return

    try:
        nearest_obj, distance = find_nearest(objects, query, args.type)
    except ValueError as e:
        print(f"Ошибка: {e}")
        return

    if nearest_obj is None:
        print("Ближайший объект не найден.")
    else:
        print(f"Ближайший объект типа '{args.type}':")
        print(f"  Адрес: {nearest_obj.address}")
        print(f"  Координаты: ({nearest_obj.x}, {nearest_obj.y})")
        print(f"  Расстояние: {distance:.2f}")


if __name__ == "__main__":
    main()
# -*- coding: utf-8 -*-
"""Модуль с описанием объектов на карте и загрузкой данных."""

import random
from typing import List


class MapObject:
    """Объект на карте: координаты, тип и адрес."""

    def __init__(self, x: float, y: float, obj_type: str, address: str) -> None:
        """Создаёт объект на карте."""
        self.x = x
        self.y = y
        self.obj_type = obj_type
        self.address = address

    def __str__(self) -> str:
        """Строковое представление объекта."""
        return f"{self.obj_type}: {self.address} ({self.x:.2f}, {self.y:.2f})"

    def __repr__(self) -> str:
        """Представление для отладки."""
        return f"MapObject({self.x}, {self.y}, {self.obj_type!r}, {self.address!r})"


def load_objects_from_file(file_path: str) -> List[MapObject]:
    """Загружает объекты из файла формата: x y тип адрес."""
    objects: List[MapObject] = []
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                parts = line.split()
                if len(parts) < 4:
                    raise ValueError(f"Некорректная строка {line_num}: нужно минимум 4 поля.")
                try:
                    x = float(parts[0])
                    y = float(parts[1])
                except ValueError:
                    raise ValueError(f"Некорректные координаты в строке {line_num}.") from None
                obj_type = parts[2]
                address = " ".join(parts[3:])
                objects.append(MapObject(x, y, obj_type, address))
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл '{file_path}' не найден.") from None
    except UnicodeDecodeError:
        raise ValueError(f"Не удалось прочитать файл '{file_path}' (проблема с кодировкой).") from None
    return objects


def generate_objects(n: int = 30, seed: int = 42) -> List[MapObject]:
    """Генерирует воспроизводимый набор случайных объектов (seed фиксирован)."""
    if n < 0:
        n = 0
    rng = random.Random(seed)
    types = ["кафе", "магазин", "аптека", "банк", "ресторан"]
    objects: List[MapObject] = []
    for i in range(n):
        x = round(rng.uniform(0, 100), 2)
        y = round(rng.uniform(0, 100), 2)
        obj_type = types[i % len(types)]
        address = f"ул. Тестовая, д. {i + 1}"
        objects.append(MapObject(x, y, obj_type, address))
    return objects
# -*- coding: utf-8 -*-
"""Модуль с описанием объектов на карте."""

from typing import List, Tuple
import random


class MapObject:
    """Объект на карте (кафе, магазин и т.д.)."""

    def __init__(self, x: float, y: float, obj_type: str, address: str):
        self.x = x
        self.y = y
        self.obj_type = obj_type
        self.address = address

    def __str__(self) -> str:
        return f"{self.obj_type}: {self.address} ({self.x}, {self.y})"


def generate_objects(n: int = 50) -> List[MapObject]:
    """Генерирует случайные объекты на карте."""
    types = ["кафе", "магазин", "аптека", "банк", "ресторан"]
    objects = []
    for i in range(n):
        x = random.uniform(0, 100)
        y = random.uniform(0, 100)
        obj_type = random.choice(types)
        address = f"ул. Примерная, д. {i+1}"
        objects.append(MapObject(x, y, obj_type, address))
    return objects
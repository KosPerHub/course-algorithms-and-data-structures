# -*- coding: utf-8 -*-
"""Визуализация карты и результатов поиска через Tkinter."""

import tkinter as tk
from typing import List, Optional, Tuple

from map_objects import MapObject


def visualize_map(
    objects: List[MapObject],
    query: Optional[Tuple[float, float]] = None,
    radius: Optional[float] = None,
    nearest: Optional[Tuple[Tuple[float, float], MapObject, float]] = None,
    size: int = 700
) -> None:
    """Рисует карту с объектами, точкой поиска и ближайшим объектом."""
    try:
        root = tk.Tk()
    except tk.TclError:
        print("Ошибка: Не удалось открыть окно (нет графического окружения).")
        return

    root.title("Карта объектов")

    margin = 40
    canvas = tk.Canvas(root, width=size, height=size, bg="white")
    canvas.pack()

    # определяем границы мира
    if objects:
        min_x = min(obj.x for obj in objects)
        max_x = max(obj.x for obj in objects)
        min_y = min(obj.y for obj in objects)
        max_y = max(obj.y for obj in objects)
    else:
        min_x, max_x, min_y, max_y = 0.0, 100.0, 0.0, 100.0

    if query:
        min_x = min(min_x, query[0])
        max_x = max(max_x, query[0])
        min_y = min(min_y, query[1])
        max_y = max(max_y, query[1])

    span_x = max(max_x - min_x, 1.0)
    span_y = max(max_y - min_y, 1.0)
    scale = (size - 2 * margin) / max(span_x, span_y)

    def to_canvas(x: float, y: float) -> Tuple[float, float]:
        """Переводит мировые координаты в координаты холста."""
        cx = margin + (x - min_x) * scale
        cy = size - margin - (y - min_y) * scale
        return cx, cy

    # оси/сетка
    canvas.create_rectangle(margin, margin, size - margin, size - margin, outline="gray")
    canvas.create_text(margin, size - margin + 15, text=f"X от {min_x:.1f} до {max_x:.1f}", font=("Arial", 9))
    canvas.create_text(margin - 20, margin, text=f"Y до {max_y:.1f}", font=("Arial", 9), angle=90)

    colors = {
        "кафе": "orange",
        "магазин": "blue",
        "аптека": "green",
        "банк": "purple",
        "ресторан": "red"
    }

    # объекты
    for obj in objects:
        cx, cy = to_canvas(obj.x, obj.y)
        color = colors.get(obj.obj_type, "black")
        canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=color, outline="black")
        canvas.create_text(cx + 6, cy - 6, text=obj.obj_type, anchor="w", font=("Arial", 8))

    # область поиска
    if query and radius is not None and radius > 0:
        x1, y1 = to_canvas(query[0] - radius, query[1] + radius)
        x2, y2 = to_canvas(query[0] + radius, query[1] - radius)
        canvas.create_oval(x1, y1, x2, y2, outline="deepskyblue", dash=(4, 2))

    # точка запроса
    if query:
        qx, qy = to_canvas(query[0], query[1])
        canvas.create_polygon(qx, qy - 7, qx - 6, qy + 5, qx + 6, qy + 5, fill="red", outline="black")
        canvas.create_text(qx + 8, qy + 8, text=f"Точка ({query[0]}, {query[1]})", fill="red", anchor="w", font=("Arial", 9))

    # линия до ближайшего
    if query and nearest:
        n_point, n_obj, dist = nearest
        nx, ny = to_canvas(n_point[0], n_point[1])
        qx, qy = to_canvas(query[0], query[1])
        canvas.create_line(qx, qy, nx, ny, fill="red", width=2)
        canvas.create_oval(nx - 6, ny - 6, nx + 6, ny + 6, outline="red", width=2)
        canvas.create_text((qx + nx) / 2, (qy + ny) / 2 - 10,
                           text=f"{dist:.2f}", fill="red", font=("Arial", 9, "bold"))

    root.mainloop()
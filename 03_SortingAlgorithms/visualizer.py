# -*- coding: utf-8 -*-
"""Визуализация сортировки по шагам через Tkinter."""

import tkinter as tk

import my_sort


def visualize_sort(array: list, delay: int = 80) -> list:
    """Показывает сортировку столбиками и возвращает отсортированный список."""
    try:
        root = tk.Tk()
    except tk.TclError:
        print("Ошибка: Не удалось открыть окно (нет графического окружения).")
        return list(array)

    root.title("Визуализация интроспективной сортировки")

    canvas_w = 800
    canvas_h = 500
    margin = 20
    canvas = tk.Canvas(root, width=canvas_w, height=canvas_h, bg="white")
    canvas.pack()

    arr = list(array)
    n = len(arr)
    if n == 0:
        root.destroy()
        return []

    min_val = min(arr)
    max_val = max(arr)
    span = max_val - min_val
    if span == 0:
        span = 1

    sorted_arr, steps = my_sort.sort_with_steps(arr)

    def draw_bars(current_arr: list, highlight: int = -1) -> None:
        """Рисует столбики для текущего состояния."""
        canvas.delete("all")
        bar_w = (canvas_w - 2 * margin) / n
        max_h = canvas_h - 2 * margin - 20

        for i, val in enumerate(current_arr):
            x1 = margin + i * bar_w
            x2 = x1 + bar_w - 2
            h = int(((val - min_val + 1) / (span + 1)) * max_h)
            y1 = canvas_h - margin - h
            y2 = canvas_h - margin

            color = "red" if i == highlight else "lightgray"
            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")
            canvas.create_rectangle(x1, y1 - 8, x2, y1, fill="black")

    def show_frame(frame_index: int) -> None:
        """Показывает кадр по индексу и планирует следующий."""
        if frame_index >= len(steps):
            draw_bars(sorted_arr, -1)
            root.after(delay, root.destroy)
            return

        snapshot, highlight = steps[frame_index]
        draw_bars(snapshot, highlight)
        root.after(delay, lambda: show_frame(frame_index + 1))

    draw_bars(arr, -1)

    if not steps:
        root.after(delay, root.destroy)
    else:
        root.after(delay, lambda: show_frame(0))

    root.mainloop()
    return sorted_arr

# -*- coding: utf-8 -*-
"""Визуализация сортировки по шагам через Tkinter."""

import tkinter as tk

import my_sort


def visualize_sort(array: list, delay: int = 80) -> list:
    """Показывает сортировку столбиками и возвращает отсортированный список."""
    root = tk.Tk()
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

    max_val = max(arr)
    if max_val <= 0:
        max_val = 1

    frames = []

    def on_step(current_arr: list, idx1: int, idx2: int) -> None:
        # сохраняем снимок массива и индексы для подсветки
        frames.append((list(current_arr), idx1, idx2))

    sorted_arr = my_sort.sort_with_steps(arr, on_step=on_step)

    def draw_bars(current_arr: list, idx1: int, idx2: int) -> None:
        canvas.delete("all")
        bar_w = (canvas_w - 2 * margin) / n
        max_h = canvas_h - 2 * margin - 10

        for i, val in enumerate(current_arr):
            x1 = margin + i * bar_w
            x2 = x1 + bar_w - 2
            h = int((val / max_val) * max_h) if max_val > 0 else 0
            y1 = canvas_h - margin - h
            y2 = canvas_h - margin

            if i == idx1 or i == idx2:
                color = "red"
            else:
                color = "lightgray"

            canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="gray")
            canvas.create_rectangle(x1, y1 - 8, x2, y1, fill="black")

    def draw_frame(frame_index: int) -> None:
        if frame_index >= len(frames):
            draw_bars(sorted_arr, -1, -1)
            root.after(delay, root.destroy)
            return

        current_arr, idx1, idx2 = frames[frame_index]
        draw_bars(current_arr, idx1, idx2)
        root.after(delay, lambda: draw_frame(frame_index + 1))

    if not frames:
        draw_bars(sorted_arr, -1, -1)
        root.after(delay, root.destroy)
    else:
        draw_bars(arr, -1, -1)
        root.after(delay, lambda: draw_frame(0))

    root.mainloop()
    return sorted_arr
# -*- coding: utf-8 -*-
"""Модуль интроспективной сортировки (Quick + Heap + Insertion)."""

import math
from typing import Callable, Optional, Any


def _less(a: Any, b: Any, reverse: bool, key: Optional[Callable], cmp: Optional[Callable]) -> bool:
    """Проверяет, должен ли a идти раньше b."""
    if cmp is not None:
        res = cmp(a, b)
        return res > 0 if reverse else res < 0

    if key is not None:
        a = key(a)
        b = key(b)

    if reverse:
        return a > b
    return a < b


def _insertion_sort(arr: list, low: int, high: int, reverse: bool,
                    key: Optional[Callable], cmp: Optional[Callable],
                    steps: Optional[list]) -> None:
    """Сортировка вставками для куска [low..high]."""
    for i in range(low + 1, high + 1):
        x = arr[i]
        j = i - 1
        while j >= low and _less(x, arr[j], reverse, key, cmp):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = x
        if steps is not None:
            steps.append((list(arr), j + 1))


def _sift_down(arr: list, low: int, root: int, size: int, reverse: bool,
               key: Optional[Callable], cmp: Optional[Callable],
               steps: Optional[list]) -> None:
    """Просеивает элемент вниз в куче."""
    while True:
        left = 2 * root + 1
        right = 2 * root + 2
        largest = root

        if left < size and _less(arr[low + largest], arr[low + left], reverse, key, cmp):
            largest = left
        if right < size and _less(arr[low + largest], arr[low + right], reverse, key, cmp):
            largest = right

        if largest == root:
            break

        arr[low + root], arr[low + largest] = arr[low + largest], arr[low + root]
        if steps is not None:
            steps.append((list(arr), low + root))
        root = largest


def _heap_sort(arr: list, low: int, high: int, reverse: bool,
               key: Optional[Callable], cmp: Optional[Callable],
               steps: Optional[list]) -> None:
    """Сортировка кучей для куска [low..high]."""
    size = high - low + 1
    for i in range(size // 2 - 1, -1, -1):
        _sift_down(arr, low, i, size, reverse, key, cmp, steps)
    for i in range(size - 1, 0, -1):
        arr[low], arr[low + i] = arr[low + i], arr[low]
        if steps is not None:
            steps.append((list(arr), low))
        _sift_down(arr, low, 0, i, reverse, key, cmp, steps)


def _intro_sort(arr: list, low: int, high: int, depth: int, reverse: bool,
                key: Optional[Callable], cmp: Optional[Callable],
                steps: Optional[list]) -> None:
    """Рекурсивная интроспективная сортировка."""
    if low >= high:
        return

    # маленький кусок -> вставками
    if high - low < 16:
        _insertion_sort(arr, low, high, reverse, key, cmp, steps)
        return

    # слишком глубоко -> переключаемся на кучу
    if depth == 0:
        _heap_sort(arr, low, high, reverse, key, cmp, steps)
        return

    # разделение как в быстрой сортировке из лекции
    i = low
    j = high
    pivot = arr[(low + high) // 2]
    while i <= j:
        while _less(arr[i], pivot, reverse, key, cmp):
            i += 1
        while _less(pivot, arr[j], reverse, key, cmp):
            j -= 1
        if i <= j:
            arr[i], arr[j] = arr[j], arr[i]
            if steps is not None:
                steps.append((list(arr), i))
            i += 1
            j -= 1

    if low < j:
        _intro_sort(arr, low, j, depth - 1, reverse, key, cmp, steps)
    if i < high:
        _intro_sort(arr, i, high, depth - 1, reverse, key, cmp, steps)


def my_sort(
    array: list,
    reverse: bool = False,
    key: Optional[Callable] = None,
    cmp: Optional[Callable] = None
) -> list:
    """Сортирует список интроспективным методом и возвращает новый список."""
    if array is None:
        return []

    result = list(array)
    n = len(result)
    if n <= 1:
        return result

    max_depth = 2 * int(math.log2(n))
    _intro_sort(result, 0, n - 1, max_depth, reverse, key, cmp, None)
    return result


def sort_with_steps(
    array: list,
    reverse: bool = False,
    key: Optional[Callable] = None,
    cmp: Optional[Callable] = None
) -> tuple[list, list]:
    """Сортирует и возвращает (отсортированный список, список шагов)."""
    if array is None:
        return [], []

    result = list(array)
    n = len(result)
    if n <= 1:
        return result, []

    steps = []
    max_depth = 2 * int(math.log2(n))
    _intro_sort(result, 0, n - 1, max_depth, reverse, key, cmp, steps)
    return result, steps

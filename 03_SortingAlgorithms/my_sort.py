# -*- coding: utf-8 -*-
"""Модуль интроспективной сортировки (Quick + Heap + Insertion)."""

import math
from typing import Callable, Optional, Any


class _SortOps:
    """Хранит правила сравнения и обмена элементов."""

    def __init__(
        self,
        reverse: bool = False,
        key: Optional[Callable] = None,
        cmp: Optional[Callable] = None,
        on_swap: Optional[Callable] = None
    ) -> None:
        self.reverse = reverse
        self.key = key
        self.cmp = cmp
        self.on_swap = on_swap

    def less(self, a: Any, b: Any) -> bool:
        """True, если a должен идти раньше b."""
        if self.cmp is not None:
            res = self.cmp(a, b)
            if self.reverse:
                return res > 0
            return res < 0

        val_a = self.key(a) if self.key is not None else a
        val_b = self.key(b) if self.key is not None else b

        if self.reverse:
            return val_a > val_b
        return val_a < val_b

    def notify(self, arr: list, i: int, j: int) -> None:
        """Сообщает визуализатору об изменении."""
        if self.on_swap is not None:
            self.on_swap(arr, i, j)

    def swap(self, arr: list, i: int, j: int) -> None:
        """Меняет элементы местами и уведомляет визуализатор."""
        arr[i], arr[j] = arr[j], arr[i]
        self.notify(arr, i, j)


def _insertion_sort(arr: list, low: int, high: int, ops: _SortOps) -> None:
    """Сортировка вставками для куска [low..high]."""
    for i in range(low + 1, high + 1):
        x = arr[i]
        j = i - 1
        while j >= low and ops.less(x, arr[j]):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = x
        ops.notify(arr, j + 1, i)


def _sift_down(arr: list, low: int, root: int, size: int, ops: _SortOps) -> None:
    """Просеивает элемент вниз в куче."""
    while True:
        left = 2 * root + 1
        right = 2 * root + 2
        largest = root

        if left < size and ops.less(arr[low + largest], arr[low + left]):
            largest = left
        if right < size and ops.less(arr[low + largest], arr[low + right]):
            largest = right

        if largest == root:
            break

        ops.swap(arr, low + root, low + largest)
        root = largest


def _heap_sort(arr: list, low: int, high: int, ops: _SortOps) -> None:
    """Сортировка кучей для куска [low..high]."""
    size = high - low + 1
    for i in range(size // 2 - 1, -1, -1):
        _sift_down(arr, low, i, size, ops)
    for i in range(size - 1, 0, -1):
        ops.swap(arr, low, low + i)
        _sift_down(arr, low, 0, i, ops)


def _intro_sort(arr: list, low: int, high: int, depth: int, ops: _SortOps) -> None:
    """Рекурсивная интроспективная сортировка."""
    if low >= high:
        return

    # маленький кусок -> вставками
    if high - low < 16:
        _insertion_sort(arr, low, high, ops)
        return

    # слишком глубоко -> переключаемся на кучу
    if depth == 0:
        _heap_sort(arr, low, high, ops)
        return

    # разделение как в быстрой сортировке из лекции
    i = low
    j = high
    pivot = arr[(low + high) // 2]
    while i <= j:
        while ops.less(arr[i], pivot):
            i += 1
        while ops.less(pivot, arr[j]):
            j -= 1
        if i <= j:
            ops.swap(arr, i, j)
            i += 1
            j -= 1

    if low < j:
        _intro_sort(arr, low, j, depth - 1, ops)
    if i < high:
        _intro_sort(arr, i, high, depth - 1, ops)


def my_sort(
    array: list,
    reverse: bool = False,
    key: Optional[Callable] = None,
    cmp: Optional[Callable] = None
) -> list:
    """Сортирует список интроспективным методом и возвращает новый список."""
    # если передали None, возвращаем пустой список
    if array is None:
        return []

    # копируем, чтобы не менять исходный список
    result = list(array)
    n = len(result)
    if n <= 1:
        return result

    max_depth = 2 * int(math.log2(n))
    ops = _SortOps(reverse=reverse, key=key, cmp=cmp)
    _intro_sort(result, 0, n - 1, max_depth, ops)
    return result


def sort_with_steps(
    array: list,
    reverse: bool = False,
    key: Optional[Callable] = None,
    cmp: Optional[Callable] = None,
    on_step: Optional[Callable] = None
) -> list:
    """То же, что my_sort, но вызывает on_step(arr, i, j) на каждом шаге."""
    if array is None:
        return []

    result = list(array)
    n = len(result)
    if n <= 1:
        return result

    max_depth = 2 * int(math.log2(n))
    ops = _SortOps(reverse=reverse, key=key, cmp=cmp, on_swap=on_step)
    _intro_sort(result, 0, n - 1, max_depth, ops)
    return result
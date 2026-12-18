# -*- coding: utf-8 -*-
"""Модуль с реализацией k-d дерева для 2D точек."""

from typing import List, Optional, Tuple
import math


class KDNode:
    """Узел k-d дерева."""

    def __init__(self, point: Tuple[float, float], axis: int = 0):
        self.point = point
        self.axis = axis  # 0 - ось X, 1 - ось Y
        self.left: Optional['KDNode'] = None
        self.right: Optional['KDNode'] = None


class KDTree:
    """k-d дерево для поиска ближайших объектов."""

    def __init__(self):
        self.root: Optional[KDNode] = None

    def insert(self, point: Tuple[float, float]) -> None:
        """Вставляет точку в дерево."""
        if self.root is None:
            self.root = KDNode(point, 0)
        else:
            self._insert(self.root, point)

    def _insert(self, node: KDNode, point: Tuple[float, float]) -> None:
        axis = node.axis
        if point[axis] < node.point[axis]:
            if node.left is None:
                node.left = KDNode(point, 1 - axis)
            else:
                self._insert(node.left, point)
        else:
            if node.right is None:
                node.right = KDNode(point, 1 - axis)
            else:
                self._insert(node.right, point)

    def delete(self, point: Tuple[float, float]) -> bool:
        """Удаляет точку из дерева. Возвращает True, если точка была найдена."""
        if self.root is None:
            return False
        self.root = self._delete(self.root, point)
        return True

    def _delete(self, node: Optional[KDNode], point: Tuple[float, float]) -> Optional[KDNode]:
        if node is None:
            return None
        if node.point == point:
            # Если есть только один потомок
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # Если два потомка: находим минимум в правом поддереве
            min_node = self._find_min(node.right, node.axis)
            node.point = min_node.point
            node.right = self._delete(node.right, min_node.point)
            return node
        axis = node.axis
        if point[axis] < node.point[axis]:
            node.left = self._delete(node.left, point)
        else:
            node.right = self._delete(node.right, point)
        return node

    def _find_min(self, node: KDNode, axis: int) -> KDNode:
        """Находит узел с минимальной координатой по заданной оси."""
        min_node = node
        if node.left is not None:
            left_min = self._find_min(node.left, axis)
            if left_min.point[axis] < min_node.point[axis]:
                min_node = left_min
        if node.axis == axis and node.right is not None:
            right_min = self._find_min(node.right, axis)
            if right_min.point[axis] < min_node.point[axis]:
                min_node = right_min
        return min_node

    def nearest_neighbor(self, query: Tuple[float, float]) -> Optional[Tuple[Tuple[float, float], float]]:
        """Возвращает ближайшую точку и расстояние до неё."""
        if self.root is None:
            return None
        best = [None, float('inf')]  # [точка, расстояние]
        self._nearest(self.root, query, best)
        return best[0], math.sqrt(best[1]) if best[0] else None

    def _nearest(self, node: KDNode, query: Tuple[float, float], best: list) -> None:
        dist_sq = (node.point[0] - query[0]) ** 2 + (node.point[1] - query[1]) ** 2
        if dist_sq < best[1]:
            best[0] = node.point
            best[1] = dist_sq
        axis = node.axis
        diff = query[axis] - node.point[axis]
        if diff < 0:
            near, far = node.left, node.right
        else:
            near, far = node.right, node.left
        if near is not None:
            self._nearest(near, query, best)
        # Проверяем, может ли в дальней ветви быть точка ближе
        if far is not None and abs(diff) ** 2 < best[1]:
            self._nearest(far, query, best)

    def range_search(self, rect: Tuple[float, float, float, float]) -> List[Tuple[float, float]]:
        """Возвращает все точки внутри прямоугольной области (x_min, y_min, x_max, y_max)."""
        result = []
        self._range(self.root, rect, result)
        return result

    def _range(self, node: Optional[KDNode], rect: Tuple[float, float, float, float], result: List) -> None:
        if node is None:
            return
        x_min, y_min, x_max, y_max = rect
        x, y = node.point
        if x_min <= x <= x_max and y_min <= y <= y_max:
            result.append(node.point)
        axis = node.axis
        if axis == 0:
            if x_min <= x:
                self._range(node.left, rect, result)
            if x <= x_max:
                self._range(node.right, rect, result)
        else:
            if y_min <= y:
                self._range(node.left, rect, result)
            if y <= y_max:
                self._range(node.right, rect, result)
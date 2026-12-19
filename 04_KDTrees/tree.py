# -*- coding: utf-8 -*-
"""Модуль с реализацией k-d дерева для 2D точек."""

import math
from typing import Any, List, Optional, Tuple


class KDNode:
    """Узел k-d дерева."""

    def __init__(self, point: Tuple[float, float], data: Any = None, axis: int = 0) -> None:
        """Создаёт узел дерева."""
        self.point = point
        self.data = data
        self.axis = axis  # 0 - ось X, 1 - ось Y
        self.left: Optional['KDNode'] = None
        self.right: Optional['KDNode'] = None

    def __repr__(self) -> str:
        """Строковое представление узла."""
        return f"KDNode({self.point}, axis={self.axis})"


class KDTree:
    """k-d дерево для поиска ближайших объектов на плоскости."""

    def __init__(self) -> None:
        """Инициализирует пустое дерево."""
        self._root: Optional[KDNode] = None
        self._size = 0

    @property
    def root(self) -> Optional[KDNode]:
        """Корень дерева."""
        return self._root

    @property
    def size(self) -> int:
        """Количество элементов в дереве."""
        return self._size

    def __len__(self) -> int:
        """Длина дерева."""
        return self._size

    def insert(self, point: Tuple[float, float], data: Any = None) -> None:
        """Вставляет точку с данными в дерево."""
        if point is None:
            return
        if self._root is None:
            self._root = KDNode(point, data, 0)
            self._size = 1
        else:
            self._insert(self._root, point, data)

    def _insert(self, node: KDNode, point: Tuple[float, float], data: Any) -> None:
        """Рекурсивная вставка."""
        axis = node.axis
        if point[axis] < node.point[axis]:
            if node.left is None:
                node.left = KDNode(point, data, 1 - axis)
                self._size += 1
            else:
                self._insert(node.left, point, data)
        else:
            if node.right is None:
                node.right = KDNode(point, data, 1 - axis)
                self._size += 1
            else:
                self._insert(node.right, point, data)

    def delete(self, point: Tuple[float, float]) -> bool:
        """Удаляет точку из дерева. Возвращает True, если точка была удалена."""
        if self._root is None or point is None:
            return False

        existed = self._contains(self._root, point)
        if not existed:
            return False

        self._root = self._delete(self._root, point)
        self._size -= 1
        return True

    def _contains(self, node: Optional[KDNode], point: Tuple[float, float]) -> bool:
        """Проверяет, есть ли точка в дереве."""
        if node is None:
            return False
        if node.point == point:
            return True
        axis = node.axis
        if point[axis] < node.point[axis]:
            return self._contains(node.left, point)
        return self._contains(node.right, point)

    def _find_min(self, node: KDNode, target_axis: int) -> KDNode:
        """Находит узел с минимальной координатой по заданной оси."""
        if node.axis == target_axis:
            if node.left is None:
                return node
            return self._find_min(node.left, target_axis)

        candidates = [node]
        if node.left is not None:
            candidates.append(self._find_min(node.left, target_axis))
        if node.right is not None:
            candidates.append(self._find_min(node.right, target_axis))
        return min(candidates, key=lambda n: n.point[target_axis])

    def _delete(self, node: Optional[KDNode], point: Tuple[float, float]) -> Optional[KDNode]:
        """Рекурсивное удаление узла."""
        if node is None:
            return None

        if node.point == point:
            if node.right is not None:
                min_node = self._find_min(node.right, node.axis)
                node.point = min_node.point
                node.data = min_node.data
                node.right = self._delete(node.right, min_node.point)
                return node
            if node.left is not None:
                # если справа пусто, меняем левое и правое местами
                node.left, node.right = node.right, node.left
                min_node = self._find_min(node.right, node.axis)
                node.point = min_node.point
                node.data = min_node.data
                node.right = self._delete(node.right, min_node.point)
                return node
            return None

        axis = node.axis
        if point[axis] < node.point[axis]:
            node.left = self._delete(node.left, point)
        else:
            node.right = self._delete(node.right, point)
        return node

    def nearest_neighbor(
        self, query: Tuple[float, float]
    ) -> Optional[Tuple[Tuple[float, float], Any, float]]:
        """Возвращает ближайший объект: (точка, данные, расстояние)."""
        if self._root is None or query is None:
            return None

        best: List[Any] = [None, None, float('inf')]  # точка, данные, квадрат расстояния
        self._nearest(self._root, query, best)

        if best[0] is None:
            return None
        return best[0], best[1], math.sqrt(best[2])

    def _nearest(self, node: KDNode, query: Tuple[float, float], best: List[Any]) -> None:
        """Рекурсивный поиск ближайшего соседа."""
        dist_sq = (node.point[0] - query[0]) ** 2 + (node.point[1] - query[1]) ** 2
        if dist_sq < best[2]:
            best[0] = node.point
            best[1] = node.data
            best[2] = dist_sq

        axis = node.axis
        diff = query[axis] - node.point[axis]

        if diff < 0:
            near, far = node.left, node.right
        else:
            near, far = node.right, node.left

        if near is not None:
            self._nearest(near, query, best)

        # проверяем дальнюю ветвь, только если она может быть ближе
        if far is not None and diff ** 2 < best[2]:
            self._nearest(far, query, best)

    def range_search(
        self, rect: Tuple[float, float, float, float]
    ) -> List[Tuple[Tuple[float, float], Any]]:
        """Возвращает точки внутри прямоугольной области (x_min, y_min, x_max, y_max)."""
        if self._root is None or rect is None:
            return []
        if len(rect) != 4:
            return []

        x_min, y_min, x_max, y_max = rect
        if x_min > x_max:
            x_min, x_max = x_max, x_min
        if y_min > y_max:
            y_min, y_max = y_max, y_min

        result: List[Tuple[Tuple[float, float], Any]] = []
        self._range(self._root, (x_min, y_min, x_max, y_max), result)
        return result

    def _range(
        self,
        node: Optional[KDNode],
        rect: Tuple[float, float, float, float],
        result: List[Tuple[Tuple[float, float], Any]]
    ) -> None:
        """Рекурсивный поиск в прямоугольной области."""
        if node is None:
            return

        x_min, y_min, x_max, y_max = rect
        x, y = node.point

        if x_min <= x <= x_max and y_min <= y <= y_max:
            result.append((node.point, node.data))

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

    def range_search_radius(
        self, query: Tuple[float, float], radius: float
    ) -> List[Tuple[Tuple[float, float], Any, float]]:
        """Возвращает объекты в радиусе от точки (с точным евклидовым расстоянием)."""
        if radius < 0 or query is None:
            return []

        x, y = query
        rect = (x - radius, y - radius, x + radius, y + radius)
        candidates = self.range_search(rect)

        result = []
        for point, data in candidates:
            dist = math.sqrt((point[0] - x) ** 2 + (point[1] - y) ** 2)
            if dist <= radius:
                result.append((point, data, dist))
        return result
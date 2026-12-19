# -*- coding: utf-8 -*-
"""Тесты для модуля tree (k-d дерево)."""

import unittest

from tree import KDTree


class TestKDTree(unittest.TestCase):
    """Тесты k-d дерева."""

    def setUp(self) -> None:
        """Создаёт тестовое дерево."""
        self.tree = KDTree()
        self.points = [(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)]
        for p in self.points:
            self.tree.insert(p, f"obj{p}")

    def test_insert_and_size(self) -> None:
        """Проверка вставки и размера."""
        self.assertEqual(len(self.tree), 6)
        self.tree.insert((1, 1), "new")
        self.assertEqual(len(self.tree), 7)

    def test_nearest_neighbor(self) -> None:
        """Проверка поиска ближайшего соседа."""
        res = self.tree.nearest_neighbor((9, 2))
        self.assertIsNotNone(res)
        point, data, dist = res
        self.assertEqual(point, (8, 1))
        self.assertEqual(data, "obj(8, 1)")
        self.assertAlmostEqual(dist, 1.414, places=2)

    def test_delete(self) -> None:
        """Проверка удаления существующей и несуществующей точки."""
        self.assertTrue(self.tree.delete((5, 4)))
        self.assertEqual(len(self.tree), 5)
        self.assertFalse(self.tree.delete((5, 4)))
        res = self.tree.nearest_neighbor((5, 4))
        self.assertIsNotNone(res)
        self.assertNotEqual(res[0], (5, 4))

    def test_range_search(self) -> None:
        """Проверка поиска в прямоугольной области."""
        result = self.tree.range_search((3, 2, 8, 5))
        points = sorted(p for p, _ in result)
        self.assertEqual(points, [(5, 4), (7, 2)])

    def test_range_search_radius(self) -> None:
        """Проверка поиска в радиусе."""
        result = self.tree.range_search_radius((5, 4), 2.0)
        points = {p for p, _, _ in result}
        self.assertIn((5, 4), points)
        self.assertNotIn((2, 3), points)

    def test_empty_tree(self) -> None:
        """Проверка пустого дерева."""
        empty = KDTree()
        self.assertIsNone(empty.nearest_neighbor((0, 0)))
        self.assertEqual(empty.range_search((0, 0, 10, 10)), [])
        self.assertEqual(empty.range_search_radius((0, 0), 5), [])

    def test_none_inputs(self) -> None:
        """Проверка защиты от None."""
        self.assertEqual(self.tree.range_search(None), [])
        self.assertEqual(self.tree.range_search_radius(None, 5), [])
        self.assertFalse(self.tree.delete(None))
        self.assertIsNone(KDTree().nearest_neighbor(None))


if __name__ == "__main__":
    unittest.main()
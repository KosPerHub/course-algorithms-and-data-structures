# -*- coding: utf-8 -*-
"""Тесты для модуля kd_tree."""

import unittest
from kd_tree import KDTree


class TestKDTree(unittest.TestCase):
    """Тесты k-d дерева."""

    def setUp(self):
        """Создаёт дерево с точками перед каждым тестом."""
        self.tree = KDTree()
        self.points = [(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)]
        for p in self.points:
            self.tree.insert(p)

    def test_insert_and_nearest(self):
        """Проверка вставки и поиска ближайшего соседа."""
        nearest, dist = self.tree.nearest_neighbor((9, 2))
        self.assertEqual(nearest, (8, 1))
        self.assertAlmostEqual(dist, 1.414, places=2)

    def test_delete(self):
        """Проверка удаления."""
        self.assertTrue(self.tree.delete((5, 4)))
        nearest, _ = self.tree.nearest_neighbor((5, 4))
        self.assertNotEqual(nearest, (5, 4))

    def test_range_search(self):
        """Проверка поиска в прямоугольной области."""
        rect = (3, 2, 8, 5)
        result = self.tree.range_search(rect)
        expected = [(5, 4), (7, 2)]
        self.assertEqual(sorted(result), sorted(expected))

    def test_empty_tree(self):
        """Проверка пустого дерева."""
        empty_tree = KDTree()
        self.assertIsNone(empty_tree.nearest_neighbor((0, 0)))
        self.assertEqual(empty_tree.range_search((0, 0, 10, 10)), [])


if __name__ == "__main__":
    unittest.main()
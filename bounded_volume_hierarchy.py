from __future__ import annotations

from typing import List, Set, Tuple, Optional

from bvh import BVH, SplitMethod
from shape import Shape
from vector2d import Vector2D

from rectangle import Rectangle

import random

Point = Tuple[float, float]

# Create a new class for Node
class Node:
    def __init__(self, shape=None, left=None, right=None):
        self.shape = shape
        self.left  = left
        self.right = right
        self.box = None
        self.height = 0
        self.update()          

    def is_leaf(self):
        return self.shape is not None

    def update(self):
        if self.is_leaf():
            self.box = Rectangle(self.shape.get_min_surrounding_point(), self.shape.get_max_surrounding_point())
            self.height = 0

        else:
            l_min_x, l_min_y = self.left.box.min_pos
            l_max_x, l_max_y = self.left.box.max_pos
            r_min_x, r_min_y = self.right.box.min_pos
            r_max_x, r_max_y = self.right.box.max_pos
            new_min = (min(l_min_x, r_min_x), min(l_min_y, r_min_y))
            new_max = (max(l_max_x, r_max_x), max(l_max_y, r_max_y))
            self.box = Rectangle(new_min, new_max)
            self.height = 1 + max(self.left.height, self.right.height)        

class BoundedVolumeHierarchy(BVH):

    def __init__(self):
        self._split_method: SplitMethod = SplitMethod.SPLIT_MEDIAN
        self._root = None

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------
    def set_split_method(self, split_method: SplitMethod) -> None:
        # TODO: implement
        #raise NotImplementedError
        self._split_method = split_method

    # ------------------------------------------------------------------
    # Construction & mutation
    # ------------------------------------------------------------------
    def build_bvh(self, shape_list: List[Shape]) -> None:
        # TODO: implement
        #aise NotImplementedError

        def _build(shapes, depth):
            if len(shapes) == 1:
                return Node(shape=shapes[0])

            axis = depth % 2
            sorted_shapes = sorted(shapes, key=lambda  X: X.get_center()[axis])
            mid = len(shapes) // 2

            left = _build(sorted_shapes[:mid], depth + 1)
            right = _build(sorted_shapes[mid:], depth + 1)

            return Node(left=left, right=right)

        if shape_list == []:
            self._root = None
            return

        self._root = _build(shape_list, 0)

    def insert(self, shape: Shape) -> None:
        # TODO: implement
        #raise NotImplementedError

        new_leaf = Node(shape = shape)

        if self._root is None:
            self._root = new_leaf
            return

        self._root = self._insert(self._root, new_leaf)

    def _insert(self, node, new_leaf):
        if node.is_leaf():
            return Node(left = node, right = new_leaf)

        if self._go_left(node, new_leaf.shape):
            node.left = self._insert(node.left, new_leaf)
        else:
            node.right =  self._insert(node.right, new_leaf)

        node.update()

        return self._rebalance(node)



    def remove(self, shape: Shape) -> None:
        # TODO: implement
        #raise NotImplementedError

        removed = False

        def _remove(node):
            nonlocal removed

            if node.is_leaf():
                if not removed and node.shape == shape:
                    removed = True
                    return None
                return node

            if removed or not node.box.contains_point(shape.get_center()):
                return node

            node.left = _remove(node.left)

            if node.left is None:
                return node.right

            node.right = _remove(node.right)

            if node.right is None:
                return node.left


            node.update()

            return self._rebalance(node)

        if self._root is None:
            return

        self._root = _remove(self._root)

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def find_collision(self, point: Point) -> Set[Shape]:
        # TODO: implement
        #raise NotImplementedError

        result = set()

        def _search(node):
            if node is None:
                return
            if not node.box.contains_point(point):
                return
            if node.is_leaf():
                if node.shape.contains_point(point):
                    result.add(node.shape)
                return
            _search(node.left)
            _search(node.right)


        _search(self._root)

        return result

    def intersect_ray(self, origin: Point, direction: Vector2D) -> Optional[Shape]:
        # TODO: implement
        #raise NotImplementedError

        best_shape = None
        best_dist = float('inf')

        def _search(node):
            nonlocal best_shape, best_dist

            if node is None:
                return
            if not node.box.does_ray_intersect(origin, direction):
                return

            if node.is_leaf():
                p = node.shape.find_intersection(origin, direction)
                if p is not None:
                    d = self.distance_between_points(origin, p)
                    if d < best_dist:
                        best_dist = d
                        best_shape = node.shape

                return
            _search(node.left)
            _search(node.right)

        _search(self._root)
        return best_shape





    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------
    def __str__(self) -> str:  # noqa: Dunder missing
        # TODO: implement
        #raise NotImplementedError
        def _collect(node, depth, lines):
            if node is None:
                return

            indent = "\t" * depth

            if node.is_leaf():
                lines.append(f"{indent}{node.shape.a} {node.shape.b} {node.shape.c}")
            else:
                lines.append(f"{indent}[{node.box.min_pos}, {node.box.max_pos}]")
                _collect(node.left,  depth + 1, lines)
                _collect(node.right, depth + 1, lines)   

        lines = []
        _collect(self._root, 0, lines)

        return "\n".join(lines)

    # Added Helper
    def _perimeter(self, min_pt, max_pt):
        min_x, min_y = min_pt
        max_x, max_y = max_pt

        return 2 * ((max_x - min_x) + (max_y - min_y))

    def _expansion(self, node, shape):
        b_min_x, b_min_y = node.box.min_pos
        b_max_x, b_max_y = node.box.max_pos
        s_min_x, s_min_y = shape.get_min_surrounding_point()
        s_max_x, s_max_y = shape.get_max_surrounding_point()

        new_min = (min(b_min_x, s_min_x), min(b_min_y, s_min_y))
        new_max = (max(b_max_x, s_max_x), max(b_max_y, s_max_y))

        return self._perimeter(new_min, new_max) - self._perimeter(node.box.min_pos, node.box.max_pos)

    def _go_left(self, node, shape):
        L = node.left
        R = node.right

        if L.is_leaf() and not R.is_leaf():
            return True
        if R.is_leaf() and not L.is_leaf():
            return False

        eL = self._expansion(L, shape)
        eR = self._expansion(R, shape)

        if eL < eR:
            return True
        if eR < eL:
            return False


        if L.height < R.height:
            return True
        if R.height < L.height:
            return False

        return random.choice([True, False])

    def _rotate_right(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        y.update()
        x.update()

        return x

    def _rotate_left(self, y):
        x = y.right
        y.right = x.left
        x.left = y
        y.update()
        x.update()

        return x

    def _rebalance(self, node):
        balance = node.left.height - node.right.height

        if balance > 1:
            if node.left.left.height < node.left.right.height:
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)

        if balance < -1:
            if node.right.right.height < node.right.left.height:
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node





             


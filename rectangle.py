from __future__ import annotations

from typing import Tuple, Optional

from shape import Shape
from vector2d import Vector2D

Point = Tuple[float, float]


class Rectangle(Shape):
    """Axis-aligned bounding box used by the BVH. This starter version only contains
    the public API signatures"""

    def __init__(self, min_pos: Point, max_pos: Point):
        self.min_pos: Point = min_pos
        self.max_pos: Point = max_pos

    # ---------------------------------------------------------------
    # Shape interface – to be implemented
    # ---------------------------------------------------------------
    def get_min_surrounding_point(self) -> Point:  # noqa: D401
        #raise NotImplementedError

        return self.min_pos

    def get_max_surrounding_point(self) -> Point:  # noqa: D401
        #raise NotImplementedError

        return self.max_pos

    def get_center(self) -> Point:
        #raise NotImplementedError

        min_x, min_y = self.min_pos
        max_x, max_y = self.max_pos

        cx = (min_x + max_x) / 2
        cy = (min_y + max_y) / 2

        return (cx, cy)

    def find_intersection(self, origin: Point, direction: Vector2D) -> Optional[Point]:
        #raise NotImplementedError
        p1 = origin
        p2 = (origin[0] + direction.x, origin[1] + direction.y)

        best_point = None
        best_t = float('inf')

        def on_segment(q,s,e):
            return (min(s[0], e[0]) - self.EPSILON <= q[0] <= max(s[0], e[0]) + self.EPSILON
                    and min(s[1], e[1]) - self.EPSILON <= q[1] <= max(s[1], e[1]) + self.EPSILON)

        def ray_param(q, origin, direction):
            return (q[0] - origin[0]) * direction.x + (q[1] - origin[1]) * direction.y

        min_x, min_y = self.min_pos
        max_x, max_y = self.max_pos

        c1 = (min_x, min_y)
        c2 = (max_x, min_y)
        c3 = (max_x, max_y)
        c4 = (min_x, max_y)

        for s,e in [(c1, c2), (c2, c3), (c3, c4), (c4, c1)]:
            q = Shape.line_line_intersection(p1[0], p1[1], p2[0], p2[1], s[0], s[1], e[0], e[1])

            if q is None:
                continue
            if not on_segment(q, s, e):
                continue

            t = ray_param(q, origin, direction)
            if t < -self.EPSILON:
                continue

            if t < best_t:
                best_t, best_point = t, q

        return best_point


    def contains_point(self, point: Point) -> bool:
        #raise NotImplementedError

        px, py = point
        min_x, min_y = self.min_pos
        max_x, max_y = self.max_pos

        x_ok = min_x - self.EPSILON <= px <= max_x + self.EPSILON
        y_ok = min_y - self.EPSILON <= py <= max_y + self.EPSILON


        return x_ok and y_ok



    # ---------------------------------------------------------------
    # Additional helpers needed by BVH – to be implemented
    # ---------------------------------------------------------------
    def does_ray_intersect(self, origin: Point, direction: Vector2D) -> bool:
        #raise NotImplementedError
        if self.contains_point(origin):
            return True

        return self.find_intersection(origin, direction) is not None







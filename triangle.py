from __future__ import annotations

from typing import Optional, Tuple

from shape import Shape
from vector2d import Vector2D

Point = Tuple[float, float]


class Triangle(Shape):

    def __init__(self, a: Point, b: Point, c: Point):
        self.a: Point = a
        self.b: Point = b
        self.c: Point = c

    # ------------------------------------------------------------------
    # Shape interface – to be implemented
    # ------------------------------------------------------------------
    def get_min_surrounding_point(self) -> Point:
        #raise NotImplementedError
        min_x = min(self.a[0], self.b[0], self.c[0])
        min_y = min(self.a[1], self.b[1], self.c[1])

        return (min_x, min_y)

    def get_max_surrounding_point(self) -> Point:
        #raise NotImplementedError
        max_x = max(self.a[0], self.b[0], self.c[0])
        maxy = max(self.a[1], self.b[1], self.c[1])

        return (max_x, maxy)

    def get_center(self) -> Point:
        #raise NotImplementedError
        cx = (self.a[0] + self.b[0] + self.c[0]) / 3
        cy = (self.a[1] + self.b[1] + self.c[1]) / 3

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

        for s,e in [(self.a, self.b), (self.b, self.c), (self.c, self.a)]:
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

        def cross(o, u, v):
            return (u[0] - o[0]) * (v[1] - o[1]) - (u[1] - o[1]) * (v[0] - o[0]) 

        d1 = cross(self.a, self.b, point)
        d2 = cross(self.b, self.c, point)
        d3 = cross(self.c, self.a, point)

        has_neg = any(d < -self.EPSILON for d in (d1, d2, d3))
        has_pos = any(d > self.EPSILON for d in (d1, d2, d3))

        return not (has_neg and has_pos)


    # ------------------------------------------------------------------
    # Dunder helpers
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"Triangle({self.a}, {self.b}, {self.c})"

    def __eq__(self, other):
        if not isinstance(other, Triangle):
            return False
        return self.a == other.a and self.b == other.b and self.c == other.c

    def __hash__(self):
        return hash((self.a, self.b, self.c)) 
import pytest
from triangle import Triangle
from vector2d import Vector2D
from bounded_volume_hierarchy import BoundedVolumeHierarchy
from rectangle import Rectangle

from bvh import SplitMethod
from bounded_volume_hierarchy import BoundedVolumeHierarchy, Node


def fig2_triangles():
    t1 = Triangle((0, 0), (1, 0), (1, 2))
    t2 = Triangle((1, 5), (2, 3), (3, 5))
    t3 = Triangle((2, 2), (3, 1), (4, 2))
    t4 = Triangle((4, 5), (5, 3), (5, 5))
    return t1, t2, t3, t4

FIG2_STR = "\n".join([
    "[(0, 0), (5, 5)]",
    "\t[(0, 0), (3, 5)]",
    "\t\t(0, 0) (1, 0) (1, 2)",
    "\t\t(1, 5) (2, 3) (3, 5)",
    "\t[(2, 1), (5, 5)]",
    "\t\t(2, 2) (3, 1) (4, 2)",
    "\t\t(4, 5) (5, 3) (5, 5)",
])

def fig2_bvh():
    t1, t2, t3, t4 = fig2_triangles()
    bvh = BoundedVolumeHierarchy()
    bvh.build_bvh([t1, t2, t3, t4])
    return bvh, (t1, t2, t3, t4)


def test_empty_bvh():
    bvh = BoundedVolumeHierarchy()


def test_edge_cases():
    t = Triangle((3, 0), (5, 0), (5, 1))
    assert t.contains_point((3, 0))
    assert t.contains_point((4, 0))

    origin = (0, 0)
    direction = Vector2D(1, 0)
    assert t.find_intersection(origin, direction) == (3, 0)

    origin = (4, -1)
    direction = Vector2D(0, 1)
    assert t.find_intersection(origin, direction) == (4, 0)

    origin = (4, 0)
    direction = Vector2D(1, 0)
    assert t.find_intersection(origin, direction) == (5, 0)

    origin = (4, 0)
    direction = Vector2D(0, 1)
    assert t.find_intersection(origin, direction) == (4, 0)

    origin = (4.5, 0.5)
    direction = Vector2D(0, 1)
    assert t.find_intersection(origin, direction) == (4.5, 0.75)




def test_triangle_min_max_negative():
    t = Triangle((-2, 3), (4, -1), (0.5, 7))
    assert t.get_min_surrounding_point() == (-2, -1)
    assert t.get_max_surrounding_point() == (4, 7)

def test_rectangle_basic():
    r = Rectangle((0, 0), (4, 2))

    assert r.get_min_surrounding_point() == (0, 0)
    assert r.get_max_surrounding_point() == (4, 2)
    assert r.get_center() == pytest.approx((2, 1))

    assert r.contains_point((2, 1)) 
    assert not r.contains_point((5, 1)) 

def test_node_leaf():
    t1, _, _, _ = fig2_triangles()
    leaf = Node(shape=t1)
    assert leaf.is_leaf()
    assert leaf.height == 0
    assert leaf.box.min_pos == (0, 0)
    assert leaf.box.max_pos == (1, 2)


def test_str_handmade_tree():
    t1, t2, t3, t4 = fig2_triangles()
    left = Node(left=Node(shape=t1), right=Node(shape=t2))
    right = Node(left=Node(shape=t3), right=Node(shape=t4))
    bvh = BoundedVolumeHierarchy()
    bvh._root = Node(left=left, right=right)
    assert str(bvh) == FIG2_STR


def test_str_empty():
    assert str(BoundedVolumeHierarchy()) == ""

def test_set_split_method():
    bvh = BoundedVolumeHierarchy()
    bvh.set_split_method(SplitMethod.SPLIT_MEDIAN) 


def test_build_fig2():
    bvh, _ = fig2_bvh()
    assert str(bvh) == FIG2_STR


def test_find_collision_fig2():
    bvh, (t1, t2, t3, t4) = fig2_bvh()
    assert bvh.find_collision((2.5, 2)) == {t3}  
    assert bvh.find_collision((0.5, 0.2)) == {t1}
    assert bvh.find_collision((4.5, 4.5)) == {t4}
    assert bvh.find_collision((4, 4)) == set()    
    assert bvh.find_collision((10, 10)) == set()


def test_intersect_ray_fig2():
    bvh, (t1, t2, t3, t4) = fig2_bvh()
    assert bvh.intersect_ray((6, 1), Vector2D(-1, 0)) is t3  
    assert bvh.intersect_ray((-1, 1), Vector2D(1, 0)) is t1
    assert bvh.intersect_ray((2.5, -1), Vector2D(0, 1)) is t3  
    assert bvh.intersect_ray((10, 10), Vector2D(1, 0)) is None


def test_insert_into_empty_and_second():
    t1, t2, _, _ = fig2_triangles()
    bvh = BoundedVolumeHierarchy()
    bvh.insert(t1)
    assert str(bvh) == "(0, 0) (1, 0) (1, 2)"

    bvh.insert(t2)
    assert str(bvh) == "\n".join([
        "[(0, 0), (3, 5)]",
        "\t(0, 0) (1, 0) (1, 2)",
        "\t(1, 5) (2, 3) (3, 5)",
    ])

def test_step8_remove_fig2():
    bvh, (t1, t2, t3, t4) = fig2_bvh()

    bvh.remove(t3)   
    assert str(bvh) == "\n".join([
        "[(0, 0), (5, 5)]",
        "\t[(0, 0), (3, 5)]",
        "\t\t(0, 0) (1, 0) (1, 2)",
        "\t\t(1, 5) (2, 3) (3, 5)",
        "\t(4, 5) (5, 3) (5, 5)",
    ])

    bvh.remove(t4)            
    assert str(bvh) == "\n".join([
        "[(0, 0), (3, 5)]",
        "\t(0, 0) (1, 0) (1, 2)",
        "\t(1, 5) (2, 3) (3, 5)",
    ])
from guard.navigation import Navigator
from guard.perception import has_line_of_sight, in_vision_cone


def test_vision_cone_checks_angle_and_distance():
    assert in_vision_cone((0, 0), (1, 0), (8, 0))
    assert not in_vision_cone((0, 0), (1, 0), (0, 4))
    assert not in_vision_cone((0, 0), (1, 0), (11, 0))


def test_obstacle_blocks_line_of_sight():
    obstacle = (4, -1, 1, 2)
    assert not has_line_of_sight((0, 0), (8, 0), (obstacle,))
    assert has_line_of_sight((0, 0), (3, 0), (obstacle,))


def test_navigator_routes_around_obstacle():
    navigator = Navigator(world_size=20.0, cell_size=0.5)
    obstacle = (4, 2, 1, 5)
    path = navigator._find_path((2, 4), (7, 4), (obstacle,))
    assert path
    assert any(point[1] < 2 or point[1] > 7 for point in path)

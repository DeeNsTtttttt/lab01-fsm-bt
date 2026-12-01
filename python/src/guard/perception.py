"""Vision-cone and line-of-sight helpers for the guard."""

import math


def in_vision_cone(guard_pos, guard_dir, target_pos, fov_deg=60.0, max_dist=10.0) -> bool:
    dx, dy = target_pos[0] - guard_pos[0], target_pos[1] - guard_pos[1]
    distance = math.hypot(dx, dy)
    direction_length = math.hypot(*guard_dir)
    if distance > max_dist or direction_length == 0:
        return False
    if distance == 0:
        return True
    cosine = (dx * guard_dir[0] + dy * guard_dir[1]) / (distance * direction_length)
    return cosine >= math.cos(math.radians(fov_deg / 2))


def segment_intersects_rect(start, end, rect) -> bool:
    """Return whether the segment crosses an axis-aligned (x, y, w, h) rectangle."""
    x, y, width, height = rect
    t_min, t_max = 0.0, 1.0
    for origin, delta, low, high in (
        (start[0], end[0] - start[0], x, x + width),
        (start[1], end[1] - start[1], y, y + height),
    ):
        if abs(delta) < 1e-9:
            if origin < low or origin > high:
                return False
            continue
        first, second = (low - origin) / delta, (high - origin) / delta
        if first > second:
            first, second = second, first
        t_min, t_max = max(t_min, first), min(t_max, second)
        if t_min > t_max:
            return False
    return True


def has_line_of_sight(start, end, obstacles) -> bool:
    return not any(segment_intersects_rect(start, end, obstacle) for obstacle in obstacles)


def can_see_player(guard_pos, guard_dir, player_pos, obstacles) -> bool:
    return in_vision_cone(guard_pos, guard_dir, player_pos) and has_line_of_sight(guard_pos, player_pos, obstacles)

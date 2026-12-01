"""Small grid navigator for the 20 × 20 m pygame test room."""

import heapq
import math


def circle_hits_rect(position, radius, rect) -> bool:
    x, y, width, height = rect
    nearest_x = min(max(position[0], x), x + width)
    nearest_y = min(max(position[1], y), y + height)
    return math.hypot(position[0] - nearest_x, position[1] - nearest_y) < radius


class Navigator:
    def __init__(self, cell_size: float = 0.5, world_size: float = 20.0, radius: float = 0.25):
        self.cell_size = cell_size
        self.world_size = world_size
        self.cells = round(world_size / cell_size)
        self.radius = radius
        self.path: list[tuple[float, float]] = []
        self.path_index = 0
        self.target = None
        self.repath_in = 0.0

    def move(self, position, target, speed: float, dt: float, obstacles):
        if target is None:
            return position, (0.0, 0.0)
        self.repath_in -= dt
        target_moved = self.target is None or math.dist(target, self.target) > 0.8
        if target_moved or self.repath_in <= 0 or self.path_index >= len(self.path):
            self.path = self._find_path(position, target, obstacles)
            self.path_index = 0
            self.target = target
            self.repath_in = 0.35

        next_point = target
        while self.path_index < len(self.path):
            next_point = self.path[self.path_index]
            if math.dist(position, next_point) <= 0.12:
                self.path_index += 1
                continue
            break
        distance = math.dist(position, next_point)
        if distance == 0:
            return position, (0.0, 0.0)
        step = min(distance, speed * dt)
        direction = ((next_point[0] - position[0]) / distance, (next_point[1] - position[1]) / distance)
        candidate = (position[0] + direction[0] * step, position[1] + direction[1] * step)
        if not self._clear(candidate, obstacles):
            self.repath_in = 0.0
            return position, (0.0, 0.0)
        return candidate, direction

    def _find_path(self, start, goal, obstacles):
        start_cell = self._nearest_free(self._cell(start), obstacles)
        goal_cell = self._nearest_free(self._cell(goal), obstacles)
        if start_cell is None or goal_cell is None:
            return [goal] if self._clear(goal, obstacles) else []
        frontier = [(0.0, start_cell)]
        came_from = {start_cell: None}
        cost = {start_cell: 0.0}
        while frontier:
            _, current = heapq.heappop(frontier)
            if current == goal_cell:
                break
            for neighbor in self._neighbors(current):
                if not self._cell_clear(neighbor, obstacles):
                    continue
                new_cost = cost[current] + 1
                if new_cost >= cost.get(neighbor, float("inf")):
                    continue
                cost[neighbor] = new_cost
                priority = new_cost + abs(goal_cell[0] - neighbor[0]) + abs(goal_cell[1] - neighbor[1])
                heapq.heappush(frontier, (priority, neighbor))
                came_from[neighbor] = current
        if goal_cell not in came_from:
            return []
        cells = []
        current = goal_cell
        while current != start_cell:
            cells.append(current)
            current = came_from[current]
        cells.reverse()
        points = [self._center(cell) for cell in cells]
        if self._clear(goal, obstacles) and (not points or math.dist(points[-1], goal) > 0.15):
            points.append(goal)
        return points

    def _nearest_free(self, cell, obstacles):
        if self._cell_clear(cell, obstacles):
            return cell
        candidates = sorted(
            ((x, y) for x in range(self.cells) for y in range(self.cells)),
            key=lambda candidate: abs(candidate[0] - cell[0]) + abs(candidate[1] - cell[1]),
        )
        return next((candidate for candidate in candidates if self._cell_clear(candidate, obstacles)), None)

    def _cell(self, position):
        return (
            min(max(int(position[0] / self.cell_size), 0), self.cells - 1),
            min(max(int(position[1] / self.cell_size), 0), self.cells - 1),
        )

    def _center(self, cell):
        return ((cell[0] + 0.5) * self.cell_size, (cell[1] + 0.5) * self.cell_size)

    def _cell_clear(self, cell, obstacles):
        if not (0 <= cell[0] < self.cells and 0 <= cell[1] < self.cells):
            return False
        return self._clear(self._center(cell), obstacles)

    def _clear(self, position, obstacles):
        if not (self.radius <= position[0] <= self.world_size - self.radius):
            return False
        if not (self.radius <= position[1] <= self.world_size - self.radius):
            return False
        return not any(circle_hits_rect(position, self.radius, obstacle) for obstacle in obstacles)

    def _neighbors(self, cell):
        x, y = cell
        return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))

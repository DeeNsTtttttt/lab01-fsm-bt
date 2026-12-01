"""World state and movement for the two-mode guard demo."""

import math

from guard.brain import GuardBrain
from guard.fsm import State
from guard.navigation import Navigator, circle_hits_rect
from guard.perception import can_see_player

WORLD_SIZE = 20.0
OBSTACLES = (
    (6.2, 3.0, 1.1, 5.2),
    (12.8, 2.0, 1.1, 5.0),
    (4.0, 12.3, 5.0, 1.1),
    (14.0, 12.0, 3.5, 1.1),
)
WAYPOINTS = ((3.0, 3.0), (17.0, 3.0), (17.0, 17.0), (3.0, 17.0))


class GuardSimulation:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.player = (10.0, 10.0)
        self.guard = (3.0, 3.0)
        self.guard_dir = (1.0, 0.0)
        self.waypoint_index = 1
        self.brain = GuardBrain()
        self.guard_nav = Navigator(radius=0.27)
        self.player_radius = 0.24
        self.elapsed = 0.0
        self.messages = ["Стражник патрулирует. Подойдите к нему, чтобы проверить обнаружение."]

    @property
    def mode(self) -> str:
        return self.brain.mode

    @property
    def state(self) -> State:
        return self.brain.state

    def set_mode(self, mode: str) -> None:
        self.brain.set_mode(mode)
        self.guard_nav = Navigator(radius=0.27)
        self.messages.append(f"Режим переключён: {mode}; стражник начинает патруль заново.")

    def update(self, dt: float, movement: tuple[float, float]) -> None:
        self.elapsed += dt
        self._move_player(movement, dt)
        distance = math.dist(self.guard, self.player)
        visible = can_see_player(self.guard, self.guard_dir, self.player, OBSTACLES)
        previous = self.state
        history_size = len(self.brain.fsm.history)
        self.brain.update(dt, visible, distance, self.player)
        if len(self.brain.fsm.history) > history_size:
            before, reason, after = self.brain.fsm.history[-1]
            self.messages.append(f"[{self.elapsed:05.1f}s] {before.name} -> {after.name}: {reason}")
            self.messages = self.messages[-5:]

        if self.state == State.ALERT:
            self.guard_dir = self._direction(self.guard, self.player, self.guard_dir)
        elif self.state == State.PATROL:
            target = WAYPOINTS[self.waypoint_index]
            self.guard, direction = self.guard_nav.move(self.guard, target, 1.8, dt, OBSTACLES)
            if direction != (0.0, 0.0):
                self.guard_dir = direction
            if math.dist(self.guard, target) < 0.25:
                self.waypoint_index = (self.waypoint_index + 1) % len(WAYPOINTS)
                self.guard_nav = Navigator(radius=0.27)
        elif self.state in {State.CHASE, State.SEARCH}:
            target = self.player if visible and self.state == State.CHASE else self.brain.last_known
            if self.state == State.SEARCH and target is not None:
                target = self._search_target(target)
            self.guard, direction = self.guard_nav.move(self.guard, target, 2.6, dt, OBSTACLES)
            if direction != (0.0, 0.0):
                self.guard_dir = direction
        elif self.state == State.ATTACK:
            self.guard_dir = self._direction(self.guard, self.player, self.guard_dir)

        if previous == State.SEARCH and self.state != State.SEARCH:
            self.guard_nav = Navigator(radius=0.27)

    def _move_player(self, movement, dt):
        length = math.hypot(*movement)
        if length == 0:
            return
        dx, dy = movement[0] / length, movement[1] / length
        distance = 3.5 * dt
        next_x = (self.player[0] + dx * distance, self.player[1])
        next_y = (self.player[0], self.player[1] + dy * distance)
        next_xy = (self.player[0] + dx * distance, self.player[1] + dy * distance)
        for candidate in (next_xy, next_x, next_y):
            if self._player_clear(candidate):
                self.player = candidate
                return

    def _player_clear(self, position):
        return (
            self.player_radius <= position[0] <= WORLD_SIZE - self.player_radius
            and self.player_radius <= position[1] <= WORLD_SIZE - self.player_radius
            and not any(circle_hits_rect(position, self.player_radius, obstacle) for obstacle in OBSTACLES)
        )

    def _search_target(self, center):
        offsets = ((0.65, 0), (0, 0.65), (-0.65, 0), (0, -0.65))
        index = int(self.brain.search_for / 2.0) % len(offsets)
        offset = offsets[index]
        return (
            min(max(center[0] + offset[0], 0.5), WORLD_SIZE - 0.5),
            min(max(center[1] + offset[1], 0.5), WORLD_SIZE - 0.5),
        )

    @staticmethod
    def _direction(start, end, fallback):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = math.hypot(dx, dy)
        return fallback if length == 0 else (dx / length, dy / length)

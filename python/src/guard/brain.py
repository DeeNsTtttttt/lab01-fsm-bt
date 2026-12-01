"""Shared perception timers and selectable FSM / Behavior Tree decisions."""

from guard.bt import build_guard_tree
from guard.fsm import GuardFSM, State


class GuardBrain:
    def __init__(self, mode: str = "FSM") -> None:
        self.mode = mode
        self.fsm = GuardFSM()
        self.tree = build_guard_tree()
        self.seen_for = 0.0
        self.lost_for = 0.0
        self.search_for = 0.0
        self.last_known = None

    @property
    def state(self) -> State:
        return self.fsm.state

    def set_mode(self, mode: str) -> None:
        if mode not in {"FSM", "BT"}:
            raise ValueError(f"Unknown AI mode: {mode}")
        if self.mode != mode:
            self.mode = mode
            self.reset()

    def reset(self) -> None:
        self.fsm = GuardFSM()
        self.seen_for = self.lost_for = self.search_for = 0.0
        self.last_known = None

    def update(self, dt: float, can_see: bool, distance: float, player_pos: tuple[float, float]) -> None:
        previous = self.state
        if can_see:
            self.seen_for += dt
            self.lost_for = 0.0
            self.last_known = player_pos
        else:
            self.seen_for = 0.0
            if previous in {State.CHASE, State.ATTACK}:
                self.lost_for += dt
        if previous == State.SEARCH:
            self.search_for += dt

        context = {
            "can_see": can_see,
            "distance": distance,
            "seen_for": self.seen_for,
            "lost_for": self.lost_for,
            "search_for": self.search_for,
        }
        if self.mode == "FSM":
            next_state = self.fsm.decide(context)
        else:
            blackboard = {**context, "state": previous.name}
            self.tree.tick(blackboard)
            next_state = State[blackboard["next_state"]]

        reason = self._reason(previous, next_state, can_see)
        changed = self.fsm.commit(next_state, reason)
        if changed and next_state == State.SEARCH:
            self.search_for = 0.0
        if changed and next_state == State.PATROL:
            self.lost_for = 0.0

    @staticmethod
    def _reason(previous: State, current: State, can_see: bool) -> str:
        reasons = {
            (State.PATROL, State.ALERT): "обнаружен игрок",
            (State.ALERT, State.CHASE): "видимость подтверждена 1 с",
            (State.ALERT, State.PATROL): "игрок потерян до подтверждения",
            (State.CHASE, State.ATTACK): "цель в радиусе атаки 1,5 м",
            (State.ATTACK, State.CHASE): "цель вышла из радиуса атаки",
            (State.CHASE, State.SEARCH): "цель потеряна на 3 с",
            (State.ATTACK, State.SEARCH): "цель потеряна на 3 с",
            (State.SEARCH, State.CHASE): "цель повторно обнаружена",
            (State.SEARCH, State.ATTACK): "цель повторно обнаружена в радиусе атаки",
            (State.SEARCH, State.PATROL): "поиск завершён через 10 с",
        }
        return reasons.get((previous, current), "игрок виден" if can_see else "нет видимой цели")

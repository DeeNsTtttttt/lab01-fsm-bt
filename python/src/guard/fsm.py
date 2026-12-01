"""Finite-state controller for the lab's guard NPC."""

from enum import Enum, auto


class State(Enum):
    PATROL = auto()
    ALERT = auto()
    CHASE = auto()
    ATTACK = auto()
    SEARCH = auto()


class GuardFSM:
    """Choose the next state from the current state and sensor context."""

    def __init__(self) -> None:
        self.state = State.PATROL
        self.history: list[tuple[State, str, State]] = []

    def decide(self, context: dict) -> State:
        visible = context["can_see"]
        distance = context["distance"]
        seen_for = context["seen_for"]
        lost_for = context["lost_for"]
        search_for = context["search_for"]

        if visible:
            confirmed = seen_for >= 1.0 or self.state in {State.CHASE, State.ATTACK, State.SEARCH}
            if confirmed and distance <= 1.5:
                return State.ATTACK
            if confirmed:
                return State.CHASE
            return State.ALERT

        if self.state == State.ALERT:
            return State.PATROL
        if self.state in {State.CHASE, State.ATTACK}:
            return State.SEARCH if lost_for >= 3.0 else State.CHASE
        if self.state == State.SEARCH:
            return State.PATROL if search_for >= 10.0 else State.SEARCH
        return State.PATROL

    def commit(self, next_state: State, reason: str) -> bool:
        if next_state == self.state:
            return False
        self.history.append((self.state, reason, next_state))
        self.state = next_state
        return True

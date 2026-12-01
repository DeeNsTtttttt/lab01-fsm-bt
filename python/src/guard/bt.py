"""Минимальное дерево поведения: Sequence / Selector / Condition / Action."""

from enum import Enum
from typing import Callable


class Status(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"


class Node:
    def tick(self, bb: dict) -> Status:  # bb — blackboard
        raise NotImplementedError


class Condition(Node):
    def __init__(self, fn: Callable[[dict], bool]):
        self.fn = fn

    def tick(self, bb):
        return Status.SUCCESS if self.fn(bb) else Status.FAILURE


class Action(Node):
    def __init__(self, fn: Callable[[dict], Status]):
        self.fn = fn

    def tick(self, bb):
        return self.fn(bb)


class Sequence(Node):
    def __init__(self, *children: Node):
        self.children = children

    def tick(self, bb):
        for c in self.children:
            s = c.tick(bb)
            if s != Status.SUCCESS:
                return s
        return Status.SUCCESS


class Selector(Node):
    def __init__(self, *children: Node):
        self.children = children

    def tick(self, bb):
        for c in self.children:
            s = c.tick(bb)
            if s != Status.FAILURE:
                return s
        return Status.FAILURE


def build_guard_tree() -> Node:
    """Priority tree equivalent to the FSM: attack, chase, alert, search, patrol."""

    def branch(condition: Callable[[dict], bool], state: str) -> Sequence:
        return Sequence(
            Condition(condition),
            Action(lambda bb: bb.update(next_state=state) or Status.RUNNING),
        )

    def confirmed(bb: dict) -> bool:
        return bb["seen_for"] >= 1.0 or bb["state"] in {"CHASE", "ATTACK", "SEARCH"}

    return Selector(
        branch(lambda bb: bb["can_see"] and confirmed(bb) and bb["distance"] <= 1.5, "ATTACK"),
        branch(lambda bb: bb["can_see"] and confirmed(bb), "CHASE"),
        branch(lambda bb: bb["can_see"], "ALERT"),
        branch(
            lambda bb: (
                not bb["can_see"]
                and (
                    (bb["state"] in {"CHASE", "ATTACK"} and bb["lost_for"] >= 3.0)
                    or (bb["state"] == "SEARCH" and bb["search_for"] < 10.0)
                )
            ),
            "SEARCH",
        ),
        branch(lambda bb: bb["state"] in {"CHASE", "ATTACK"} and bb["lost_for"] < 3.0, "CHASE"),
        Action(lambda bb: bb.update(next_state="PATROL") or Status.RUNNING),
    )

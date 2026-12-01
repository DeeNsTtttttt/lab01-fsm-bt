"""Сценарий записи демо: автопилот прогоняет стражника через все состояния в обоих режимах."""

from guard.fsm import State
from guard.recorder import PlayerAutopilot
from guard.simulation import GuardSimulation

ALL_STATES = {state for state in State}
SEGMENT_S = 45.0
FPS = 30


def run_episode(mode: str, seconds: float = SEGMENT_S) -> tuple[set[State], list[str]]:
    simulation = GuardSimulation()
    simulation.set_mode(mode)
    autopilot = PlayerAutopilot(simulation)
    visited = {simulation.state}
    transitions: list[str] = []
    previous = simulation.state
    for _ in range(round(seconds * FPS)):
        simulation.update(1.0 / FPS, autopilot.movement())
        visited.add(simulation.state)
        if simulation.state is not previous:
            transitions.append(f"{simulation.elapsed:04.0f}:{previous.name}->{simulation.state.name}")
            previous = simulation.state
    return visited, transitions


def test_scenario_covers_every_state_in_fsm_mode():
    assert run_episode("FSM")[0] == ALL_STATES


def test_scenario_covers_every_state_in_behaviour_tree_mode():
    assert run_episode("BT")[0] == ALL_STATES


def test_scenario_is_deterministic():
    """Один и тот же сценарий без клавиатуры и случайности даёт те же переходы."""
    assert run_episode("FSM", 30.0)[1] == run_episode("FSM", 30.0)[1]
    assert run_episode("FSM", 30.0)[1], "в сценарии должны быть переходы состояний"

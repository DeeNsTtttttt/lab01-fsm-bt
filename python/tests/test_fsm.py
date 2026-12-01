from guard.brain import GuardBrain
from guard.fsm import GuardFSM, State


def test_fsm_full_cycle():
    fsm = GuardFSM()
    context = {"can_see": True, "distance": 8.0, "seen_for": 0.2, "lost_for": 0.0, "search_for": 0.0}
    assert fsm.decide(context) == State.ALERT
    fsm.commit(State.ALERT, "seen")
    context["seen_for"] = 1.0
    assert fsm.decide(context) == State.CHASE
    fsm.commit(State.CHASE, "confirmed")
    context.update(distance=1.2)
    assert fsm.decide(context) == State.ATTACK
    fsm.commit(State.ATTACK, "range")
    context.update(can_see=False, lost_for=3.0)
    assert fsm.decide(context) == State.SEARCH
    fsm.commit(State.SEARCH, "lost")
    context.update(search_for=10.0)
    assert fsm.decide(context) == State.PATROL


def test_alert_cancels_if_player_disappears_early():
    fsm = GuardFSM()
    fsm.commit(State.ALERT, "seen")
    context = {"can_see": False, "distance": 8.0, "seen_for": 0.0, "lost_for": 0.0, "search_for": 0.0}
    assert fsm.decide(context) == State.PATROL


def test_fsm_and_bt_reach_same_states():
    brains = [GuardBrain("FSM"), GuardBrain("BT")]
    scenario = (
        (0.2, True, 8.0),
        (0.8, True, 8.0),
        (0.2, True, 1.2),
        (1.0, False, 5.0),
        (2.1, False, 5.0),
        (10.0, False, 5.0),
    )
    for dt, visible, distance in scenario:
        for brain in brains:
            brain.update(dt, visible, distance, (5.0, 5.0))
        assert brains[0].state == brains[1].state
    assert brains[0].state == State.PATROL
    assert [row[2] for row in brains[0].fsm.history] == [row[2] for row in brains[1].fsm.history]

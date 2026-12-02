
from algorithms.round_robin import RoundRobin
from algorithms.weighted_round_robin import WeightedRoundRobin
from algorithms.least_connections import LeastConnections


def make_state(conn, healthy=(True, True, True)):
    return {
        "servers": [
            {
                "id": i + 1,
                "active_conn": conn[i],
                "weight": (3, 2, 1)[i],
                "healthy": healthy[i]
            }
            for i in range(3)
        ]
    }


def test_20_states():
    rr = RoundRobin()
    wrr = WeightedRoundRobin()
    lc = LeastConnections()

    states = []

    # 15 states with all servers healthy
    for i in range(15):
        states.append(
            make_state(
                conn=(
                    i % 6,
                    (i * 2) % 7,
                    (i * 3) % 8
                )
            )
        )

    # 3 states with one failed server
    states.append(make_state((2, 1, 0), (False, True, True)))
    states.append(make_state((2, 1, 0), (True, False, True)))
    states.append(make_state((2, 1, 0), (True, True, False)))

    # 1 state with two failed servers
    states.append(make_state((2, 1, 0), (False, True, False)))

    # 1 state with no healthy server
    states.append(make_state((2, 1, 0), (False, False, False)))

    assert len(states) == 20

    for index, state in enumerate(states, start=1):
        rr_result = rr.select_server(state)
        wrr_result = wrr.select_server(state)
        lc_result = lc.select_server(state)

        healthy_ids = {
            s["id"] for s in state["servers"]
            if s["healthy"]
        }

        for result in (rr_result, wrr_result, lc_result):
            if healthy_ids:
                assert result in healthy_ids, (
                    f"State {index}: selected unhealthy server"
                )
            else:
                assert result is None, (
                    f"State {index}: expected None"
                )

    print("Successfully checked 20 states for RR, WRR and LC.")


import heapq
import random
import statistics

from algorithms.round_robin import RoundRobin
from algorithms.weighted_round_robin import WeightedRoundRobin
from algorithms.least_connections import LeastConnections


N_REQUESTS = 10000
ARRIVAL_INTERVAL = 0.001
BASE_SERVICE_TIME = 0.010

WEIGHTS = {
    1: 3,
    2: 2,
    3: 1
}


def simulate(algorithm, seed=42):

    rng = random.Random(seed)

    # Thoi diem hoan thanh cua tung server
    finish_heap = {
        1: [],
        2: [],
        3: []
    }

    # Thoi diem server co the xu ly request tiep theo
    next_available = {
        1: 0.0,
        2: 0.0,
        3: 0.0
    }

    state = {
        "servers": [
            {
                "id": s,
                "active_conn": 0,
                "weight": WEIGHTS[s],
                "healthy": True
            }
            for s in WEIGHTS
        ]
    }

    response_times = []
    distribution = {1: 0, 2: 0, 3: 0}

    for i in range(N_REQUESTS):

        arrival = i * ARRIVAL_INTERVAL

        # Cap nhat so ket noi con hoat dong
        for server in state["servers"]:

            sid = server["id"]

            while (
                finish_heap[sid]
                and finish_heap[sid][0] <= arrival
            ):
                heapq.heappop(finish_heap[sid])

            server["active_conn"] = len(
                finish_heap[sid]
            )

        # Lua chon server
        server_id = algorithm.select_server(state)

        if server_id is None:
            continue

        # Thoi gian xu ly ngau nhien
        processing = rng.uniform(
            0.8, 1.2
        ) * BASE_SERVICE_TIME

        service_time = (
            processing / WEIGHTS[server_id]
        )

        # Server xu ly tuan tu, mot worker
        start = max(
            arrival,
            next_available[server_id]
        )

        finish = start + service_time

        next_available[server_id] = finish

        heapq.heappush(
            finish_heap[server_id],
            finish
        )

        response_time = finish - arrival

        response_times.append(response_time)

        distribution[server_id] += 1

    response_times.sort()

    average_rt = statistics.mean(response_times)

    p95_index = int(0.95 * len(response_times)) - 1

    p95_rt = response_times[p95_index]

    return {
        "average_ms": average_rt * 1000,
        "p95_ms": p95_rt * 1000,
        "distribution": distribution
    }


def main():

    algorithms = {
        "rr": RoundRobin(),
        "wrr": WeightedRoundRobin(),
        "lc": LeastConnections()
    }

    for name, algorithm in algorithms.items():

        result = simulate(algorithm)

        print("\nAlgorithm:", name.upper())

        print(
            "Average Response Time:",
            round(result["average_ms"], 3),
            "ms"
        )

        print(
            "P95:",
            round(result["p95_ms"], 3),
            "ms"
        )

        print(
            "Distribution:",
            result["distribution"]
        )


if __name__ == "__main__":
    main()

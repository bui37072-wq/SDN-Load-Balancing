
import csv
import os

from algorithms.round_robin import RoundRobin
from algorithms.weighted_round_robin import WeightedRoundRobin
from algorithms.least_connections import LeastConnections
from algorithms.simulation import simulate


def main():

    os.makedirs("experiments", exist_ok=True)

    algorithms = {
        "rr": RoundRobin(),
        "wrr": WeightedRoundRobin(),
        "lc": LeastConnections()
    }

    with open(
        "experiments/simulation_summary.csv",
        "w",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "algo",
            "average_rt_ms",
            "p95_ms",
            "server_1",
            "server_2",
            "server_3"
        ])

        for name, algorithm in algorithms.items():

            result = simulate(algorithm)

            distribution = result["distribution"]

            writer.writerow([
                name,
                result["average_ms"],
                result["p95_ms"],
                distribution[1],
                distribution[2],
                distribution[3]
            ])

    print("Export completed!")


if __name__ == "__main__":
    main()

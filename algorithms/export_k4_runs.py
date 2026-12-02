
import csv
import os
import statistics

from algorithms.simulation import simulate, create_algorithm


def main():
    os.makedirs("experiments", exist_ok=True)

    raw_file = "experiments/K4_5runs_raw.csv"
    summary_file = "experiments/K4_5runs_summary.csv"

    algorithms = ["rr", "wrr", "lc"]
    seeds = [42, 43, 44, 45, 46]

    results = []

    # Chay 5 lan cho moi thuat toan
    with open(raw_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "scenario", "algo", "run_id", "seed",
            "average_rt_ms", "p95_ms", "throughput_rps",
            "completed_requests", "failed_requests",
            "failure_rate_pct",
            "server_1", "server_2", "server_3"
        ])

        for name in algorithms:
            print("\n==========", name.upper(), "==========")

            for run_id, seed in enumerate(seeds, start=1):
                algorithm = create_algorithm(name)

                result = simulate(
                    algorithm,
                    scenario="K4",
                    seed=seed
                )

                distribution = result["distribution"]

                row = {
                    "algo": name,
                    "run_id": run_id,
                    "seed": seed,
                    "average_rt_ms": result["average_ms"],
                    "p95_ms": result["p95_ms"],
                    "throughput_rps": result["throughput"],
                    "completed_requests": result["completed_requests"],
                    "failed_requests": result["failed_requests"],
                    "failure_rate_pct": result["failure_rate"],
                    "server_1": distribution[1],
                    "server_2": distribution[2],
                    "server_3": distribution[3]
                }

                results.append(row)

                writer.writerow([
                    "K4",
                    name,
                    run_id,
                    seed,
                    round(result["average_ms"], 3),
                    round(result["p95_ms"], 3),
                    round(result["throughput"], 3),
                    result["completed_requests"],
                    result["failed_requests"],
                    round(result["failure_rate"], 3),
                    distribution[1],
                    distribution[2],
                    distribution[3]
                ])

                print(
                    "Run:", run_id,
                    "| Seed:", seed,
                    "| Average RT:", round(result["average_ms"], 3),
                    "ms | P95:", round(result["p95_ms"], 3),
                    "ms | Throughput:", round(result["throughput"], 3),
                    "req/s"
                )

    # Tinh trung binh 5 lan
    metrics = [
        "average_rt_ms",
        "p95_ms",
        "throughput_rps",
        "completed_requests",
        "failed_requests",
        "failure_rate_pct",
        "server_1",
        "server_2",
        "server_3"
    ]

    with open(summary_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "scenario", "algo", "runs"
        ] + [
            metric + "_mean" for metric in metrics
        ])

        for name in algorithms:
            group = [
                row for row in results
                if row["algo"] == name
            ]

            averages = [
                round(
                    statistics.mean(row[metric] for row in group),
                    3
                )
                for metric in metrics
            ]

            writer.writerow([
                "K4", name, len(group)
            ] + averages)

            print("\n", name.upper(), "AVERAGE:")
            for metric, value in zip(metrics, averages):
                print(metric, "=", value)

    print("\n========== EXPORT COMPLETED ==========")
    print("Raw results:", raw_file)
    print("Summary:", summary_file)


if __name__ == "__main__":
    main()

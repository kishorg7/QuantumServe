
import csv
from copy import deepcopy
from pathlib import Path
from statistics import mean
from time import perf_counter

from backend.data_loader import load_data
from backend.classical_optimizer import classical_optimize
from backend.quantum_optimizer import quantum_optimize


OUTPUT_DIR = Path(__file__).resolve().parents[1] / "docs"

SEEDS = [42, 43, 44]


def create_scenarios():

    baseline = deepcopy(load_data())
    baseline["scenario_name"] = "Baseline Scenario"

    reduced = deepcopy(baseline)
    reduced["scenario_name"] = "Reduced Food Supply"
    reduced["donors"][0]["meals"] = 35

    deadline = deepcopy(baseline)
    deadline["scenario_name"] = "Strict Transportation Deadline"
    deadline["donors"][0]["pickup_deadline_minutes"] = 12

    return [baseline, reduced, deadline]


def benchmark():

    scenarios = create_scenarios()
    records = []

    print("=" * 76)
    print("QUANTUMSERVE - PERFORMANCE BENCHMARK")
    print("Classical Exhaustive Search vs Quantum QAOA")
    print("=" * 76)

    print("Scenarios:", len(scenarios))
    print("Trials per scenario:", len(SEEDS))
    print("QAOA layers: 2")
    print("Measurements per trial: 8192")
    print("Execution environment: Local quantum simulation")

    for scenario in scenarios:

        name = scenario["scenario_name"]

        print("\n" + "=" * 76)
        print("SCENARIO:", name)
        print("=" * 76)

        scenario_records = []

        for trial, seed in enumerate(SEEDS, start=1):

            print(
                f"\nRunning trial {trial}/{len(SEEDS)} "
                f"(seed={seed})...",
                flush=True
            )

            start = perf_counter()

            classical = classical_optimize(scenario)

            classical_time = perf_counter() - start

            start = perf_counter()

            quantum = quantum_optimize(
                scenario,
                layers=2,
                shots=8192,
                seed=seed
            )

            quantum_time = perf_counter() - start

            found = quantum["solution_found"]

            matched = (
                found
                and classical["meals_rescued"]
                == quantum["meals_rescued"]
                and classical["total_distance_km"]
                == quantum["total_distance_km"]
            )

            quality = None

            if found:
                optimal_meals = classical["meals_rescued"]

                quality = (
                    quantum["meals_rescued"]
                    / optimal_meals * 100
                    if optimal_meals > 0
                    else 100.0
                )

            record = {
                "scenario": name,
                "trial": trial,
                "seed": seed,
                "classical_meals": classical["meals_rescued"],
                "quantum_meals": quantum.get("meals_rescued"),
                "classical_distance_km": classical["total_distance_km"],
                "quantum_distance_km": quantum.get("total_distance_km"),
                "classical_time_seconds": classical_time,
                "quantum_time_seconds": quantum_time,
                "quantum_solution_found": found,
                "meal_recovery_quality_percent": quality,
                "valid_samples_percent": quantum.get(
                    "valid_sample_percentage"
                ),
                "matched_optimum": matched
            }

            records.append(record)
            scenario_records.append(record)

            print(
                "Classical meals rescued:",
                record["classical_meals"]
            )

            print(
                "Quantum meals rescued:",
                record["quantum_meals"]
            )

            print(f"Classical time: {classical_time:.6f} s")
            print(f"Quantum time:   {quantum_time:.6f} s")
            print("Matched optimum:", matched)

        print("\nSCENARIO SUMMARY")
        print("-" * 76)

        average_classical = mean(
            r["classical_time_seconds"]
            for r in scenario_records
        )

        average_quantum = mean(
            r["quantum_time_seconds"]
            for r in scenario_records
        )

        valid_rates = [
            r["valid_samples_percent"]
            for r in scenario_records
            if r["valid_samples_percent"] is not None
        ]

        matches = sum(
            r["matched_optimum"]
            for r in scenario_records
        )

        print(f"Average classical time: {average_classical:.6f} s")
        print(f"Average quantum time:   {average_quantum:.6f} s")

        if valid_rates:
            print(
                f"Average valid samples:  "
                f"{mean(valid_rates):.2f}%"
            )

        print(f"Optimal matches: {matches}/{len(SEEDS)}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "benchmark_results.csv"

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

    total_matches = sum(
        r["matched_optimum"]
        for r in records
    )

    match_rate = total_matches / len(records) * 100

    print("\n" + "=" * 76)
    print("FINAL BENCHMARK SUMMARY")
    print("=" * 76)

    print(f"Total experiments: {len(records)}")
    print(f"Optimal solutions matched: {total_matches}")
    print(f"Optimal match rate: {match_rate:.2f}%")

    print("\nResults saved to:")
    print(output_file)

    print(
        "\nNote: Quantum results use local simulation. "
        "No quantum speed advantage is claimed."
    )

    print("\nBENCHMARK COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    benchmark()

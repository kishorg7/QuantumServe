
from itertools import product
from time import perf_counter
from backend.data_loader import load_data


def evaluate_allocation(bits, data):
    """Evaluate a possible food redistribution plan."""

    donors = data["donors"]
    recipients = data["recipients"]
    distances = data["distance_matrix_km"]
    travel_times = data["travel_time_matrix_minutes"]

    n = len(donors)
    m = len(recipients)

    received = [0] * m
    allocations = []
    total_meals = 0
    total_distance = 0

    for i in range(n):

        # Prevent a donor from being assigned twice
        if sum(bits[i * m:(i + 1) * m]) > 1:
            return None

        for j in range(m):

            if bits[i * m + j] == 1:

                meals = donors[i]["meals"]

                # Check the simulated transportation deadline
                if travel_times[i][j] > donors[i]["pickup_deadline_minutes"]:
                    return None

                received[j] += meals

                # Prevent exceeding recipient demand
                if received[j] > recipients[j]["demand"]:
                    return None

                total_meals += meals
                total_distance += distances[i][j]

                allocations.append({
                    "donor": donors[i]["name"],
                    "recipient": recipients[j]["name"],
                    "meals": meals,
                    "distance_km": distances[i][j],
                    "travel_time_minutes": travel_times[i][j]
                })

    total_supply = sum(d["meals"] for d in donors)
    total_demand = sum(r["demand"] for r in recipients)

    return {
        "binary_solution": list(bits),
        "allocations": allocations,
        "meals_rescued": total_meals,
        "unallocated_meals": total_supply - total_meals,
        "unmet_demand": total_demand - total_meals,
        "total_distance_km": total_distance,
        "rescue_percentage": round(
            total_meals / total_supply * 100, 2
        ) if total_supply else 0
    }


def classical_optimize(data):
    """Find the optimal allocation using exhaustive search."""

    start_time = perf_counter()

    n = len(data["donors"])
    m = len(data["recipients"])

    best_result = None
    best_score = None

    total_combinations = 0
    valid_combinations = 0

    # Generate every possible binary allocation
    for bits in product([0, 1], repeat=n * m):

        total_combinations += 1

        result = evaluate_allocation(bits, data)

        if result is None:
            continue

        valid_combinations += 1

        # Prioritize rescued meals, then shorter distance
        score = (
            result["meals_rescued"],
            -result["total_distance_km"]
        )

        if best_score is None or score > best_score:
            best_score = score
            best_result = result

    best_result["total_combinations"] = total_combinations
    best_result["valid_combinations"] = valid_combinations

    best_result["execution_time_seconds"] = round(
        perf_counter() - start_time, 6
    )

    return best_result


def display_results(result):

    print("\n" + "=" * 50)
    print("      QUANTUMSERVE - CLASSICAL OPTIMIZER")
    print("=" * 50)

    print("\nOPTIMAL FOOD ALLOCATION:\n")

    for item in result["allocations"]:

        print(f"{item['donor']} -> {item['recipient']}")
        print(f"  Meals: {item['meals']}")
        print(f"  Distance: {item['distance_km']} km")
        print(f"  Travel time: {item['travel_time_minutes']} minutes")
        print()

    print("OPTIMIZATION SUMMARY:")
    print(f"Meals rescued: {result['meals_rescued']}")
    print(f"Unallocated meals: {result['unallocated_meals']}")
    print(f"Unmet demand: {result['unmet_demand']}")
    print(f"Total distance: {result['total_distance_km']} km")
    print(f"Rescue percentage: {result['rescue_percentage']}%")

    print("\nALGORITHM PERFORMANCE:")
    print(f"Total combinations: {result['total_combinations']}")
    print(f"Valid combinations: {result['valid_combinations']}")
    print(f"Binary solution: {result['binary_solution']}")
    print(f"Execution time: {result['execution_time_seconds']} seconds")

    print("\nClassical optimization completed successfully!")
    print("=" * 50)


if __name__ == "__main__":

    data = load_data()
    result = classical_optimize(data)
    display_results(result)

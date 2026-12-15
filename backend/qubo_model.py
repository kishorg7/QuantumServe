
from itertools import combinations, product

from backend.data_loader import load_data
from backend.classical_optimizer import (
    evaluate_allocation,
    classical_optimize
)


def build_qubo(data):
    """Convert food redistribution into a QUBO problem."""

    donors = data["donors"]
    recipients = data["recipients"]
    distances = data["distance_matrix_km"]
    travel_times = data["travel_time_matrix_minutes"]

    n = len(donors)
    m = len(recipients)
    num_variables = n * m

    linear = [0.0] * num_variables
    quadratic = {}

    # Prioritize rescued meals over transportation distance
    reward_weight = sum(sum(row) for row in distances) + 1

    # Make constraint violations more expensive
    # than the reward from an individual allocation
    penalty = reward_weight * max(
        d["meals"] for d in donors
    ) + 1

    def add_penalty(a, b):
        key = tuple(sorted((a, b)))
        quadratic[key] = quadratic.get(key, 0) + penalty

    # Objective: maximize meals and minimize distance
    for i in range(n):
        for j in range(m):

            k = i * m + j

            linear[k] = (
                distances[i][j]
                - reward_weight * donors[i]["meals"]
            )

            # Reject batches exceeding recipient demand
            if donors[i]["meals"] > recipients[j]["demand"]:
                linear[k] += penalty

            # Reject allocations exceeding the time limit
            if (
                travel_times[i][j]
                > donors[i]["pickup_deadline_minutes"]
            ):
                linear[k] += penalty

    # Constraint 1:
    # Each donor can be assigned at most once
    for i in range(n):
        for j1, j2 in combinations(range(m), 2):
            add_penalty(
                i * m + j1,
                i * m + j2
            )

    # Constraint 2:
    # Prevent exceeding recipient capacity
    for j in range(m):

        capacity = recipients[j]["demand"]

        for i1, i2 in combinations(range(n), 2):

            combined_meals = (
                donors[i1]["meals"]
                + donors[i2]["meals"]
            )

            if combined_meals > capacity:
                add_penalty(
                    i1 * m + j,
                    i2 * m + j
                )

        # Check whether pairwise penalties are sufficient
        # for this small scenario
        eligible = [
            i for i in range(n)
            if donors[i]["meals"] <= capacity
            and travel_times[i][j]
            <= donors[i]["pickup_deadline_minutes"]
        ]

        for size in range(3, len(eligible) + 1):
            for group in combinations(eligible, size):

                total = sum(
                    donors[i]["meals"] for i in group
                )

                pairwise_valid = all(
                    donors[a]["meals"] + donors[b]["meals"]
                    <= capacity
                    for a, b in combinations(group, 2)
                )

                if total > capacity and pairwise_valid:
                    raise ValueError(
                        "This scenario requires an extended "
                        "capacity constraint formulation."
                    )

    return linear, quadratic, reward_weight, penalty


def qubo_energy(bits, linear, quadratic):
    """Calculate the mathematical cost of a solution."""

    energy = sum(
        linear[i] * bits[i]
        for i in range(len(bits))
    )

    for (i, j), coefficient in quadratic.items():
        energy += coefficient * bits[i] * bits[j]

    return energy


def verify_qubo(data):
    """Verify the QUBO against the classical optimizer."""

    linear, quadratic, reward_weight, penalty = build_qubo(data)

    best_energy = float("inf")
    best_bits = None

    num_variables = len(linear)

    for bits in product([0, 1], repeat=num_variables):

        energy = qubo_energy(bits, linear, quadratic)

        if energy < best_energy:
            best_energy = energy
            best_bits = bits

    result = evaluate_allocation(best_bits, data)
    classical = classical_optimize(data)

    print("\n" + "=" * 50)
    print("        QUANTUMSERVE - QUBO MODEL")
    print("=" * 50)

    print("\nMODEL CONFIGURATION:")
    print(f"Binary variables: {num_variables}")
    print(f"Required qubits: {num_variables}")
    print(f"Possible states: {2 ** num_variables}")
    print(f"Reward weight: {reward_weight}")
    print(f"Constraint penalty: {penalty}")
    print(f"Quadratic interactions: {len(quadratic)}")

    print("\nLINEAR COEFFICIENTS:")
    for i, value in enumerate(linear):
        print(f"x{i}: {value}")

    print("\nQUBO VERIFICATION:")
    print(f"Minimum energy: {best_energy}")
    print(f"Optimal binary solution: {list(best_bits)}")

    if result is None:
        raise ValueError("QUBO produced an invalid solution.")

    print(f"Meals rescued: {result['meals_rescued']}")
    print(f"Total distance: {result['total_distance_km']} km")

    if (
        result["meals_rescued"] == classical["meals_rescued"]
        and result["total_distance_km"]
        == classical["total_distance_km"]
    ):
        print("\nClassical and QUBO results match!")
        print("QUBO model verified successfully!")
    else:
        raise ValueError("QUBO and classical results differ.")

    print("=" * 50)


if __name__ == "__main__":

    data = load_data()
    verify_qubo(data)

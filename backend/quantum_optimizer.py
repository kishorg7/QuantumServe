
import numpy as np

from time import perf_counter
from scipy.optimize import minimize
from qiskit.quantum_info import Statevector, SparsePauliOp

from backend.data_loader import load_data

from backend.qubo_model import (
    build_qubo,
    qubo_energy
)

from backend.qaoa_circuit import (
    qubo_to_ising,
    build_qaoa_circuit,
    get_scale
)

from backend.classical_optimizer import (
    evaluate_allocation,
    classical_optimize
)


def quantum_optimize(data, layers=2, shots=8192, seed=42):
    """Optimize food redistribution using simulated QAOA."""

    start_time = perf_counter()

    linear, quadratic, _, _ = build_qubo(data)

    offset, h, J = qubo_to_ising(
        linear, quadratic
    )

    num_qubits = len(linear)
    scale = get_scale(h, J)

    # Construct the quantum cost Hamiltonian
    terms = []

    for i, coefficient in enumerate(h):
        terms.append(
            ("Z", [i], coefficient / scale)
        )

    for (i, j), coefficient in J.items():
        terms.append(
            ("ZZ", [i, j], coefficient / scale)
        )

    hamiltonian = SparsePauliOp.from_sparse_list(
        terms,
        num_qubits=num_qubits
    )

    evaluations = 0
    best_energy = float("inf")
    best_params = None
    energy_history = []

    def objective(params):
        """Calculate expected energy of a QAOA circuit."""

        nonlocal evaluations, best_energy, best_params

        gammas = params[:layers]
        betas = params[layers:]

        circuit = build_qaoa_circuit(
            h, J, gammas, betas
        )

        state = Statevector.from_instruction(circuit)

        energy = float(
            np.real(state.expectation_value(hamiltonian))
        )

        evaluations += 1

        if energy < best_energy:
            best_energy = energy
            best_params = params.copy()

        energy_history.append(
            float(best_energy * scale + offset)
        )

        return energy

    # Use multiple starting points
    rng = np.random.default_rng(seed)

    initial_params = np.array(
        [0.8] * layers + [0.4] * layers
    )

    initial_energy = (
        objective(initial_params) * scale + offset
    )

    starting_points = [initial_params]

    for _ in range(3):
        starting_points.append(
            rng.uniform(-np.pi, np.pi, 2 * layers)
        )

    print("\nOptimizing QAOA parameters...", flush=True)

    for index, params in enumerate(starting_points):

        minimize(
            objective,
            params,
            method="COBYLA",
            options={
                "maxiter": 200,
                "rhobeg": 0.5,
                "tol": 0.0001
            }
        )

        print(
            f"Optimization run {index + 1}/4 completed",
            flush=True
        )

    # Construct the optimized quantum circuit
    gammas = best_params[:layers]
    betas = best_params[layers:]

    optimized_circuit = build_qaoa_circuit(
        h, J, gammas, betas
    )

    # Sample the optimized quantum state
    state = Statevector.from_instruction(
        optimized_circuit
    )

    state.seed(seed)

    counts = dict(state.sample_counts(shots=shots))

    # Find the best valid sampled allocation
    best_result = None
    best_score = None

    valid_shots = 0
    valid_states = 0
    selected_count = 0
    selected_state = None

    for bitstring, count in counts.items():

        # Qiskit displays qubit 0 on the right
        bits = [
            int(bit)
            for bit in bitstring[::-1]
        ]

        result = evaluate_allocation(bits, data)

        if result is None:
            continue

        valid_shots += int(count)
        valid_states += 1

        score = (
            result["meals_rescued"],
            -result["total_distance_km"]
        )

        if best_score is None or score > best_score:

            best_score = score
            best_result = result
            selected_count = int(count)
            selected_state = bitstring

    metadata = {
        "algorithm": "QAOA",
        "solution_found": best_result is not None,
        "num_qubits": num_qubits,
        "layers": layers,
        "shots": shots,
        "unique_states": len(counts),
        "valid_states": valid_states,
        "valid_shots": valid_shots,
        "valid_sample_percentage": round(
            valid_shots / shots * 100, 2
        ),
        "optimizer_evaluations": evaluations,
        "initial_expected_energy": float(initial_energy),
        "optimized_expected_energy": float(
            best_energy * scale + offset
        ),
        "gammas": gammas.tolist(),
        "betas": betas.tolist(),
        "circuit_depth": optimized_circuit.depth(),
        "total_gates": optimized_circuit.size(),
        "energy_history": energy_history,
        "measurement_counts": {
            key: int(value)
            for key, value in counts.items()
        }
    }

    if best_result is not None:

        best_result.update(metadata)

        best_result["qubo_energy"] = qubo_energy(
            best_result["binary_solution"],
            linear,
            quadratic
        )

        best_result["selected_state"] = selected_state

        best_result["selected_state_count"] = selected_count

        best_result["selected_state_percentage"] = round(
            selected_count / shots * 100, 2
        )

        result = best_result

    else:
        result = metadata

    result["execution_time_seconds"] = round(
        perf_counter() - start_time, 6
    )

    return result


def display_quantum_results(result):

    print("\n" + "=" * 50)
    print("      QUANTUMSERVE - QUANTUM OPTIMIZER")
    print("=" * 50)

    print("\nQUANTUM CONFIGURATION:")
    print(f"Qubits: {result['num_qubits']}")
    print(f"QAOA layers: {result['layers']}")
    print(f"Circuit depth: {result['circuit_depth']}")
    print(f"Total gates: {result['total_gates']}")
    print(f"Measurements: {result['shots']}")

    print("\nPARAMETER OPTIMIZATION:")

    print(
        f"Initial expected energy: "
        f"{result['initial_expected_energy']:.4f}"
    )

    print(
        f"Optimized expected energy: "
        f"{result['optimized_expected_energy']:.4f}"
    )

    print(
        f"Optimizer evaluations: "
        f"{result['optimizer_evaluations']}"
    )

    print("\nMEASUREMENT ANALYSIS:")
    print(f"Unique states: {result['unique_states']}")
    print(f"Valid states: {result['valid_states']}")
    print(f"Valid measurements: {result['valid_shots']}")

    print(
        f"Valid sample percentage: "
        f"{result['valid_sample_percentage']}%"
    )

    if not result["solution_found"]:

        print("\nNo valid allocation was sampled.")
        print("Quantum optimization requires another run.")
        return

    print("\nQUANTUM FOOD ALLOCATION:\n")

    for item in result["allocations"]:

        print(f"{item['donor']} -> {item['recipient']}")
        print(f"  Meals: {item['meals']}")
        print(f"  Distance: {item['distance_km']} km")
        print()

    print("OPTIMIZATION SUMMARY:")
    print(f"Meals rescued: {result['meals_rescued']}")
    print(f"Unallocated meals: {result['unallocated_meals']}")
    print(f"Unmet demand: {result['unmet_demand']}")
    print(f"Total distance: {result['total_distance_km']} km")
    print(f"Rescue percentage: {result['rescue_percentage']}%")
    print(f"Binary solution: {result['binary_solution']}")
    print(f"QUBO energy: {result['qubo_energy']}")

    print("\nPERFORMANCE:")
    print(f"Selected state: {result['selected_state']}")

    print(
        f"Selected state measurements: "
        f"{result['selected_state_count']}"
    )

    print(
        f"Execution time: "
        f"{result['execution_time_seconds']} seconds"
    )

    print("\nQuantum optimization completed successfully!")
    print("=" * 50)


def compare_results(classical, quantum):

    print("\n" + "=" * 50)
    print("        CLASSICAL VS QUANTUM COMPARISON")
    print("=" * 50)

    if not quantum["solution_found"]:

        print("No valid quantum solution available.")
        return

    print(
        f"{'Metric':<23}"
        f"{'Classical':<14}"
        f"{'Quantum':<12}"
    )

    print("-" * 50)

    metrics = [
        ("Meals rescued", "meals_rescued"),
        ("Unallocated meals", "unallocated_meals"),
        ("Unmet demand", "unmet_demand"),
        ("Distance (km)", "total_distance_km"),
        ("Rescue (%)", "rescue_percentage"),
        ("Time (seconds)", "execution_time_seconds")
    ]

    for label, key in metrics:

        print(
            f"{label:<23}"
            f"{classical[key]:<14}"
            f"{quantum[key]:<12}"
        )

    if (
        classical["meals_rescued"]
        == quantum["meals_rescued"]
        and classical["total_distance_km"]
        == quantum["total_distance_km"]
    ):

        print("\nQAOA matched the classical optimal solution!")

    else:

        print("\nQAOA found a valid approximate solution.")

    print("=" * 50)


if __name__ == "__main__":

    data = load_data()

    classical_result = classical_optimize(data)

    quantum_result = quantum_optimize(data)

    display_quantum_results(quantum_result)

    compare_results(
        classical_result,
        quantum_result
    )


import numpy as np

from itertools import product
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

from backend.data_loader import load_data
from backend.qubo_model import build_qubo, qubo_energy


def qubo_to_ising(linear, quadratic):
    """Convert QUBO coefficients into an Ising Hamiltonian."""

    h = -np.array(linear, dtype=float) / 2
    J = {}

    offset = sum(linear) / 2

    for (i, j), coefficient in quadratic.items():

        offset += coefficient / 4

        h[i] -= coefficient / 4
        h[j] -= coefficient / 4

        J[(i, j)] = coefficient / 4

    return float(offset), h, J


def ising_energy(bits, offset, h, J):
    """Calculate the energy of a binary quantum state."""

    z = 1 - 2 * np.array(bits, dtype=float)

    energy = offset + np.dot(h, z)

    for (i, j), coefficient in J.items():
        energy += coefficient * z[i] * z[j]

    return float(energy)


def verify_hamiltonian(linear, quadratic, offset, h, J):
    """Verify that QUBO and Ising energies are equivalent."""

    max_error = 0.0

    for bits in product([0, 1], repeat=len(linear)):

        original_energy = qubo_energy(
            bits, linear, quadratic
        )

        converted_energy = ising_energy(
            bits, offset, h, J
        )

        error = abs(original_energy - converted_energy)

        max_error = max(max_error, error)

    if max_error > 1e-8:
        raise ValueError("Hamiltonian verification failed.")

    return max_error


def get_scale(h, J):
    """Normalize Hamiltonian coefficients."""

    coefficients = list(abs(h))
    coefficients += [abs(value) for value in J.values()]

    return max(coefficients + [1.0])


def build_qaoa_circuit(h, J, gammas, betas):
    """Construct a QAOA quantum circuit."""

    if len(gammas) != len(betas):
        raise ValueError("Parameter lengths must match.")

    num_qubits = len(h)
    scale = get_scale(h, J)

    circuit = QuantumCircuit(num_qubits)

    # Initialize all qubits in superposition
    for i in range(num_qubits):
        circuit.h(i)

    # Apply QAOA layers
    for gamma, beta in zip(gammas, betas):

        # Cost Hamiltonian: single-qubit terms
        for i, coefficient in enumerate(h):
            circuit.rz(
                2 * gamma * coefficient / scale,
                i
            )

        # Cost Hamiltonian: two-qubit interactions
        for (i, j), coefficient in J.items():
            circuit.rzz(
                2 * gamma * coefficient / scale,
                i,
                j
            )

        # Mixer Hamiltonian
        for i in range(num_qubits):
            circuit.rx(2 * beta, i)

    return circuit


def test_qaoa_circuit():

    data = load_data()

    linear, quadratic, _, _ = build_qubo(data)

    offset, h, J = qubo_to_ising(
        linear, quadratic
    )

    error = verify_hamiltonian(
        linear, quadratic, offset, h, J
    )

    # Initial test parameters, not optimized yet
    gammas = [0.8]
    betas = [0.4]

    circuit = build_qaoa_circuit(
        h, J, gammas, betas
    )

    print("\n" + "=" * 50)
    print("       QUANTUMSERVE - QAOA CIRCUIT")
    print("=" * 50)

    print("\nHAMILTONIAN VERIFICATION:")
    print(f"Maximum conversion error: {error}")
    print("Ising Hamiltonian verified successfully!")

    print("\nQUANTUM CIRCUIT CONFIGURATION:")
    print(f"Number of qubits: {circuit.num_qubits}")
    print(f"QAOA layers: {len(gammas)}")
    print(f"Possible states: {2 ** circuit.num_qubits}")
    print(f"Circuit depth: {circuit.depth()}")
    print(f"Total quantum gates: {circuit.size()}")

    print("\nQUANTUM GATE COUNTS:")

    for gate, count in circuit.count_ops().items():
        print(f"{gate}: {count}")

    # Add measurements
    measured_circuit = circuit.copy()
    measured_circuit.measure_all()

    # Run the quantum simulation
    simulator = AerSimulator()

    compiled = transpile(
        measured_circuit,
        simulator,
        seed_transpiler=42
    )

    result = simulator.run(
        compiled,
        shots=1024,
        seed_simulator=42
    ).result()

    counts = result.get_counts()

    print("\nTOP 10 MEASUREMENT RESULTS:")

    sorted_counts = sorted(
        counts.items(),
        key=lambda item: item[1],
        reverse=True
    )

    for state, count in sorted_counts[:10]:
        print(f"State {state}: {count} measurements")

    print("\nSIMULATION SUMMARY:")
    print(f"Total measurements: {sum(counts.values())}")
    print(f"Unique states measured: {len(counts)}")

    print("\nQAOA circuit executed successfully!")
    print("Ready for quantum parameter optimization.")
    print("=" * 50)


if __name__ == "__main__":
    test_qaoa_circuit()

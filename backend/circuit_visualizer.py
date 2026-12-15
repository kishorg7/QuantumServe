
from backend.qubo_model import build_qubo

from backend.qaoa_circuit import (
    qubo_to_ising,
    build_qaoa_circuit
)


def generate_circuit(scenario, quantum_result):
    """Reconstruct the optimized QAOA quantum circuit."""

    linear, quadratic, _, _ = build_qubo(scenario)

    _, h, J = qubo_to_ising(linear, quadratic)

    gammas = quantum_result["gammas"]
    betas = quantum_result["betas"]

    circuit = build_qaoa_circuit(
        h,
        J,
        gammas,
        betas
    )

    return {
        "num_qubits": circuit.num_qubits,
        "layers": len(gammas),
        "depth": circuit.depth(),
        "total_gates": circuit.size(),
        "gate_counts": {
            name: int(count)
            for name, count in circuit.count_ops().items()
        },
        "gammas": gammas,
        "betas": betas,
        "circuit_text": str(
            circuit.draw(output="text", fold=100)
        )
    }

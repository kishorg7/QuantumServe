
import pytest
from copy import deepcopy
from itertools import product

from backend.data_loader import load_data
from backend.classical_optimizer import (
    classical_optimize,
    evaluate_allocation
)
from backend.qubo_model import build_qubo, qubo_energy
from backend.qaoa_circuit import qubo_to_ising, ising_energy
from backend.scenario_validator import validate_scenario


# TEST 1: Dataset loading
def test_dataset_loading():
    data = load_data()

    assert len(data["donors"]) == 3
    assert len(data["recipients"]) == 3
    assert sum(d["meals"] for d in data["donors"]) == 130
    assert sum(r["demand"] for r in data["recipients"]) == 150


# TEST 2: Classical optimization
def test_classical_optimization():
    result = classical_optimize(load_data())

    assert result["meals_rescued"] == 130
    assert result["unallocated_meals"] == 0
    assert result["unmet_demand"] == 20
    assert result["total_distance_km"] == 11
    assert result["rescue_percentage"] == 100
    assert result["total_combinations"] == 512
    assert result["valid_combinations"] == 20


# TEST 3: Duplicate donor allocation
def test_duplicate_donor_constraint():
    data = load_data()

    bits = [1, 1, 0, 0, 0, 0, 0, 0, 0]

    assert evaluate_allocation(bits, data) is None


# TEST 4: Recipient capacity
def test_recipient_capacity_constraint():
    data = load_data()

    bits = [1, 0, 0, 0, 0, 0, 1, 0, 0]

    assert evaluate_allocation(bits, data) is None


# TEST 5: Transportation deadline
def test_transportation_deadline():
    data = deepcopy(load_data())

    data["donors"][0]["pickup_deadline_minutes"] = 1

    bits = [0, 0, 1, 0, 0, 0, 0, 0, 0]

    assert evaluate_allocation(bits, data) is None


# TEST 6: Custom scenario
def test_custom_scenario():
    data = deepcopy(load_data())

    data["scenario_name"] = "Automated Custom Test"
    data["donors"][0]["meals"] = 35

    validate_scenario(data)

    result = classical_optimize(data)

    assert result["meals_rescued"] == 125
    assert result["unallocated_meals"] == 0
    assert result["unmet_demand"] == 25
    assert result["total_distance_km"] == 11


# TEST 7: QUBO mathematical model
def test_qubo_model():
    data = load_data()

    linear, quadratic, _, _ = build_qubo(data)

    states = list(product([0, 1], repeat=len(linear)))

    minimum_energy = min(
        qubo_energy(bits, linear, quadratic)
        for bits in states
    )

    assert minimum_energy == pytest.approx(-5579)

    for bits in states:
        energy = qubo_energy(bits, linear, quadratic)

        if energy == pytest.approx(minimum_energy):
            result = evaluate_allocation(bits, data)

            assert result is not None
            assert result["meals_rescued"] == 130
            assert result["total_distance_km"] == 11


# TEST 8: Ising Hamiltonian conversion
def test_ising_hamiltonian():
    data = load_data()

    linear, quadratic, _, _ = build_qubo(data)

    offset, h, J = qubo_to_ising(linear, quadratic)

    for bits in product([0, 1], repeat=len(linear)):

        expected = qubo_energy(bits, linear, quadratic)

        # Calculate Ising energy independently.
        z = [1 - 2 * bit for bit in bits]

        actual = (
            offset
            + sum(h[i] * z[i] for i in range(len(z)))
            + sum(
                value * z[i] * z[j]
                for (i, j), value in J.items()
            )
        )

        assert actual == pytest.approx(expected, abs=1e-8)


# TEST 9: Invalid input rejection
def test_invalid_scenario():
    data = deepcopy(load_data())

    data["donors"][0]["meals"] = -10

    with pytest.raises(ValueError):
        validate_scenario(data)


# TEST 10: Unsupported capacity configuration
def test_unsupported_capacity():
    data = deepcopy(load_data())

    for donor in data["donors"]:
        donor["meals"] = 20

    data["recipients"][0]["demand"] = 50

    with pytest.raises(ValueError):
        validate_scenario(data)


# Temporary isolated database for API tests
@pytest.fixture
def client(tmp_path, monkeypatch):
    from backend import database

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_quantumserve.db"
    )

    from backend.app import app

    database.init_db()

    monkeypatch.setitem(app.config, "TESTING", True)

    with app.test_client() as test_client:
        yield test_client


# TEST 11: Flask API and SQLite integration
def test_classical_api_and_database(client):
    health = client.get("/api/health")

    assert health.status_code == 200

    response = client.post(
        "/api/optimize/classical",
        json=load_data()
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["result"]["meals_rescued"] == 130

    experiment_id = data["experiment_id"]

    history_response = client.get("/api/history")

    assert history_response.status_code == 200

    history = history_response.get_json()

    assert history["total_experiments"] == 1
    assert history["experiments"][0]["id"] == experiment_id

    details = client.get(
        f"/api/history/{experiment_id}"
    )

    assert details.status_code == 200

    invalid = client.post(
        "/api/scenario/validate",
        json={}
    )

    assert invalid.status_code == 400


# TEST 12: Quantum optimization and circuit
def test_quantum_api_and_circuit(client):
    scenario = load_data()

    response = client.post(
        "/api/optimize/compare",
        json=scenario
    )

    assert response.status_code == 200

    data = response.get_json()

    classical = data["classical"]
    quantum = data["quantum"]

    assert quantum["solution_found"] is True
    assert quantum["num_qubits"] == 9
    assert quantum["layers"] == 2
    assert quantum["shots"] == 8192
    assert quantum["total_gates"] == 81

    assert sum(
        quantum["measurement_counts"].values()
    ) == quantum["shots"]

    assert (
        quantum["optimized_expected_energy"]
        <= quantum["initial_expected_energy"]
    )

    verified = evaluate_allocation(
        quantum["binary_solution"],
        scenario
    )

    assert verified is not None

    assert (
        verified["meals_rescued"]
        == quantum["meals_rescued"]
    )

    assert (
        quantum["meals_rescued"]
        <= classical["meals_rescued"]
    )

    if quantum["meals_rescued"] == classical["meals_rescued"]:
        assert (
            quantum["total_distance_km"]
            >= classical["total_distance_km"]
        )

    experiment_id = data["experiment_id"]

    circuit_response = client.get(
        f"/api/history/{experiment_id}/circuit"
    )

    assert circuit_response.status_code == 200

    circuit = circuit_response.get_json()["circuit"]

    assert circuit["num_qubits"] == 9
    assert circuit["total_gates"] == 81
    assert circuit["gate_counts"]["h"] == 9
    assert circuit["gate_counts"]["rx"] == 18
    assert circuit["gate_counts"]["rz"] == 18
    assert circuit["gate_counts"]["rzz"] == 36
    assert len(circuit["circuit_text"]) > 0

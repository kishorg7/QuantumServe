
from flask import Flask, jsonify, request
from flask_cors import CORS

from backend.data_loader import load_data
from backend.classical_optimizer import classical_optimize
from backend.quantum_optimizer import quantum_optimize
from backend.scenario_validator import validate_scenario
from backend.circuit_visualizer import generate_circuit

from backend.database import (
    init_db,
    save_experiment,
    get_experiments,
    get_experiment,
    count_experiments
)


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

init_db()

CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:5173",
            "http://127.0.0.1:5173"
        ]
    }
})


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "application": "QuantumServe",
        "description": (
            "Hybrid Quantum-Classical Optimization "
            "for Surplus Food Redistribution"
        ),
        "version": "1.3.0",
        "status": "running",
        "database": "SQLite",
        "custom_scenarios": True,
        "circuit_visualization": True
    })


@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "status": "healthy",
        "backend": "Flask",
        "application": "QuantumServe",
        "database": "SQLite"
    })


@app.route("/api/scenario", methods=["GET"])
def get_scenario():

    return jsonify(load_data())


@app.route("/api/dashboard", methods=["GET"])
def get_dashboard():

    data = load_data()

    total_supply = sum(
        donor["meals"]
        for donor in data["donors"]
    )

    total_demand = sum(
        recipient["demand"]
        for recipient in data["recipients"]
    )

    return jsonify({
        "total_donors": len(data["donors"]),
        "total_recipients": len(data["recipients"]),
        "available_meals": total_supply,
        "required_meals": total_demand,
        "food_shortage": max(
            0, total_demand - total_supply
        ),
        "possible_connections": (
            len(data["donors"])
            * len(data["recipients"])
        ),
        "total_experiments": count_experiments()
    })


def get_requested_scenario():

    if not request.get_data():
        return validate_scenario(load_data())

    data = request.get_json(silent=True)

    if data is None:
        raise ValueError("Provide a valid JSON scenario.")

    return validate_scenario(data)


@app.route("/api/scenario/validate", methods=["POST"])
def check_scenario():

    try:

        data = validate_scenario(
            request.get_json(silent=True)
        )

        return jsonify({
            "success": True,
            "message": "Scenario validated successfully.",
            "scenario": data
        })

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


@app.route("/api/optimize/<mode>", methods=["POST"])
def run_optimization(mode):

    if mode not in ["classical", "quantum", "compare"]:

        return jsonify({
            "success": False,
            "error": "Unknown optimization method."
        }), 404

    try:

        data = get_requested_scenario()

    except ValueError as error:

        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    try:

        if mode == "classical":

            result = classical_optimize(data)

            experiment_id = save_experiment(
                "Classical", data, result
            )

            return jsonify({
                "success": True,
                "algorithm": "Classical Exhaustive Search",
                "experiment_id": experiment_id,
                "result": result
            })

        if mode == "quantum":

            result = quantum_optimize(data)

            experiment_id = save_experiment(
                "QAOA", data, result
            )

            return jsonify({
                "success": result["solution_found"],
                "algorithm": "QAOA",
                "experiment_id": experiment_id,
                "result": result
            })

        classical_result = classical_optimize(data)
        quantum_result = quantum_optimize(data)

        matched_optimum = (
            quantum_result["solution_found"]
            and classical_result["meals_rescued"]
            == quantum_result["meals_rescued"]
            and classical_result["total_distance_km"]
            == quantum_result["total_distance_km"]
        )

        comparison = {
            "success": True,
            "classical": classical_result,
            "quantum": quantum_result,
            "matched_optimum": matched_optimum
        }

        experiment_id = save_experiment(
            "Comparison",
            data,
            comparison
        )

        comparison["experiment_id"] = experiment_id

        return jsonify(comparison)

    except Exception:

        app.logger.exception("Optimization failed")

        return jsonify({
            "success": False,
            "error": "Optimization failed."
        }), 500


@app.route("/api/history", methods=["GET"])
def history():

    return jsonify({
        "success": True,
        "total_experiments": count_experiments(),
        "experiments": get_experiments()
    })


@app.route(
    "/api/history/<int:experiment_id>",
    methods=["GET"]
)
def experiment_details(experiment_id):

    experiment = get_experiment(experiment_id)

    if experiment is None:

        return jsonify({
            "success": False,
            "error": "Experiment not found."
        }), 404

    return jsonify({
        "success": True,
        "experiment": experiment
    })


# Reconstruct an actual saved quantum circuit
@app.route(
    "/api/history/<int:experiment_id>/circuit",
    methods=["GET"]
)
def experiment_circuit(experiment_id):

    experiment = get_experiment(experiment_id)

    if experiment is None:

        return jsonify({
            "success": False,
            "error": "Experiment not found."
        }), 404

    if experiment["algorithm"] == "Comparison":

        quantum_result = experiment["result"]["quantum"]

    elif experiment["algorithm"] == "QAOA":

        quantum_result = experiment["result"]

    else:

        return jsonify({
            "success": False,
            "error": "This experiment has no quantum circuit."
        }), 400

    try:

        circuit = generate_circuit(
            experiment["scenario"],
            quantum_result
        )

        return jsonify({
            "success": True,
            "experiment_id": experiment_id,
            "circuit": circuit
        })

    except Exception:

        app.logger.exception(
            "Circuit reconstruction failed"
        )

        return jsonify({
            "success": False,
            "error": "Unable to reconstruct quantum circuit."
        }), 500


if __name__ == "__main__":

    print("\nStarting QuantumServe Backend...")
    print("Database: SQLite")
    print("Custom scenarios: Enabled")
    print("Circuit visualization: Enabled")
    print("Server: http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

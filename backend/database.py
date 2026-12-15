
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database storage location
DB_PATH = BASE_DIR / "data" / "quantumserve.db"


def init_db():
    """Create the SQLite database and experiments table."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    algorithm TEXT NOT NULL,
                    scenario_name TEXT NOT NULL,
                    scenario_json TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
            """)

    print("QuantumServe database initialized successfully!")


def save_experiment(algorithm, scenario, result):
    """Save an optimization experiment to the database."""

    created_at = datetime.now(timezone.utc).isoformat()

    scenario_name = scenario.get(
        "scenario_name",
        "Custom Scenario"
    )

    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:

            cursor = connection.execute("""
                INSERT INTO experiments (
                    created_at,
                    algorithm,
                    scenario_name,
                    scenario_json,
                    result_json
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                created_at,
                algorithm,
                scenario_name,
                json.dumps(scenario),
                json.dumps(result)
            ))

            experiment_id = cursor.lastrowid

    return experiment_id


def get_experiments(limit=20):
    """Retrieve recent optimization experiments."""

    with closing(sqlite3.connect(DB_PATH)) as connection:

        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT *
            FROM experiments
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    experiments = []

    for row in rows:

        experiments.append({
            "id": row["id"],
            "created_at": row["created_at"],
            "algorithm": row["algorithm"],
            "scenario_name": row["scenario_name"],
            "scenario": json.loads(row["scenario_json"]),
            "result": json.loads(row["result_json"])
        })

    return experiments


def get_experiment(experiment_id):
    """Retrieve one experiment using its ID."""

    with closing(sqlite3.connect(DB_PATH)) as connection:

        connection.row_factory = sqlite3.Row

        row = connection.execute("""
            SELECT *
            FROM experiments
            WHERE id = ?
        """, (experiment_id,)).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "created_at": row["created_at"],
        "algorithm": row["algorithm"],
        "scenario_name": row["scenario_name"],
        "scenario": json.loads(row["scenario_json"]),
        "result": json.loads(row["result_json"])
    }


def count_experiments():
    """Count the total number of stored experiments."""

    with closing(sqlite3.connect(DB_PATH)) as connection:

        count = connection.execute("""
            SELECT COUNT(*) FROM experiments
        """).fetchone()[0]

    return count


if __name__ == "__main__":

    init_db()

    print(f"Database location: {DB_PATH}")
    print(f"Stored experiments: {count_experiments()}")

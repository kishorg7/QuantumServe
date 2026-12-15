
import json
from pathlib import Path

# Locate the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate the dataset
DATA_PATH = BASE_DIR / "data" / "scenario.json"


def load_data():
    """Load food redistribution data from the JSON file."""

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def display_summary(data):
    """Display a summary of available food and demand."""

    donors = data["donors"]
    recipients = data["recipients"]

    total_supply = sum(donor["meals"] for donor in donors)
    total_demand = sum(
        recipient["demand"] for recipient in recipients
    )

    print("\n" + "=" * 45)
    print("       QUANTUMSERVE - DATASET SUMMARY")
    print("=" * 45)

    print("\nFOOD DONORS:")
    for donor in donors:
        print(f"{donor['name']}: {donor['meals']} meals")

    print("\nFOOD RECIPIENTS:")
    for recipient in recipients:
        print(f"{recipient['name']}: {recipient['demand']} meals")

    print("\nREDISTRIBUTION SUMMARY:")
    print(f"Total donors: {len(donors)}")
    print(f"Total recipients: {len(recipients)}")
    print(f"Available meals: {total_supply}")
    print(f"Required meals: {total_demand}")
    print(f"Food shortage: {max(0, total_demand - total_supply)}")

    print("\nDISTANCE MATRIX (KM):")
    for row in data["distance_matrix_km"]:
        print(row)

    print("\nDataset loaded successfully!")
    print("=" * 45)


if __name__ == "__main__":
    dataset = load_data()
    display_summary(dataset)

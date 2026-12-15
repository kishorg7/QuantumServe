
from backend.qubo_model import build_qubo


def validate_scenario(data):
    """Validate custom food redistribution scenarios."""

    if not isinstance(data, dict):
        raise ValueError("Scenario must be a JSON object.")

    def check_text(value, label):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} cannot be empty.")

    def check_number(value, label, minimum=1):
        if type(value) is not int:
            raise ValueError(f"{label} must be a whole number.")

        if not minimum <= value <= 10000:
            raise ValueError(
                f"{label} must be between {minimum} and 10000."
            )

    check_text(data.get("scenario_name"), "Scenario name")

    donors = data.get("donors")
    recipients = data.get("recipients")

    if not isinstance(donors, list) or not 1 <= len(donors) <= 3:
        raise ValueError("Enter between 1 and 3 donors.")

    if not isinstance(recipients, list) or not 1 <= len(recipients) <= 3:
        raise ValueError("Enter between 1 and 3 recipients.")

    donor_ids = set()
    recipient_ids = set()

    for donor in donors:

        if not isinstance(donor, dict):
            raise ValueError("Invalid donor record.")

        check_text(donor.get("id"), "Donor ID")
        check_text(donor.get("name"), "Donor name")
        check_text(donor.get("food_type"), "Food type")

        check_number(donor.get("meals"), "Available meals")

        check_number(
            donor.get("pickup_deadline_minutes"),
            "Pickup deadline"
        )

        if donor["id"] in donor_ids:
            raise ValueError("Duplicate donor ID.")

        donor_ids.add(donor["id"])

    for recipient in recipients:

        if not isinstance(recipient, dict):
            raise ValueError("Invalid recipient record.")

        check_text(recipient.get("id"), "Recipient ID")
        check_text(recipient.get("name"), "Recipient name")

        check_number(
            recipient.get("demand"),
            "Recipient demand"
        )

        if recipient["id"] in recipient_ids:
            raise ValueError("Duplicate recipient ID.")

        recipient_ids.add(recipient["id"])

    matrix_names = [
        "distance_matrix_km",
        "travel_time_matrix_minutes"
    ]

    for name in matrix_names:

        matrix = data.get(name)

        if not isinstance(matrix, list):
            raise ValueError(f"Missing or invalid {name}.")

        if len(matrix) != len(donors):
            raise ValueError(f"Incorrect row count in {name}.")

        for row in matrix:

            if not isinstance(row, list):
                raise ValueError(f"Invalid row in {name}.")

            if len(row) != len(recipients):
                raise ValueError(
                    f"Incorrect column count in {name}."
                )

            for value in row:
                check_number(value, name, minimum=0)

    # Verify that our current QUBO formulation
    # supports the scenario's capacity constraints.
    build_qubo(data)

    return data

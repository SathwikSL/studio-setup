
import csv
from tickets.loader import load_tickets


def create_csv(tmp_path, rows):
    file_path = tmp_path / "test_tickets.csv"

    fieldnames = [
        "ticket_id",
        "customer_name",
        "service_type",
        "status",
        "created_date",
        "description"
    ]

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return file_path


def test_valid_row(tmp_path):
    rows = [{
        "ticket_id": "101",
        "customer_name": "Rahul",
        "service_type": "AC Repair",
        "status": "Open",
        "created_date": "2026-12-01",
        "description": "AC not cooling"
    }]

    file_path = create_csv(tmp_path, rows)
    valid, invalid = load_tickets(file_path)

    assert len(valid) == 1
    assert len(invalid) == 0


def test_missing_field(tmp_path):
    rows = [{
        "ticket_id": "102",
        "customer_name": "",
        "service_type": "Plumbing",
        "status": "Open",
        "created_date": "2026-12-01",
        "description": "Water leakage"
    }]

    file_path = create_csv(tmp_path, rows)
    valid, invalid = load_tickets(file_path)

    assert len(valid) == 0
    assert len(invalid) == 1


def test_bad_date(tmp_path):
    rows = [{
        "ticket_id": "103",
        "customer_name": "Meera",
        "service_type": "Plumbing",
        "status": "Open",
        "created_date": "invalid-date",
        "description": "Pipe leakage"
    }]

    file_path = create_csv(tmp_path, rows)
    valid, invalid = load_tickets(file_path)

    assert len(valid) == 0
    assert len(invalid) == 1


def test_bad_enum(tmp_path):
    rows = [{
        "ticket_id": "104",
        "customer_name": "Ajay",
        "service_type": "Electrical",
        "status": "Pending",
        "created_date": "2026-12-01",
        "description": "Switch not working"
    }]

    file_path = create_csv(tmp_path, rows)
    valid, invalid = load_tickets(file_path)

    assert len(valid) == 0
    assert len(invalid) == 1


def test_empty_file(tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("", encoding="utf-8")

    valid, invalid = load_tickets(file_path)

    assert len(valid) == 0
    assert len(invalid) == 0

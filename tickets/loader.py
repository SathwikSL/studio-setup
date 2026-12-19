
import csv
from pydantic import ValidationError
from tickets.models import Ticket
from tickets.logging_config import setup_logging


def load_tickets(csv_path):
    logger = setup_logging()

    valid_tickets = []
    invalid_tickets = []

    logger.info("Starting CSV validation: %s", csv_path)

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):
            try:
                ticket = Ticket.model_validate(row)
                valid_tickets.append(ticket)

                logger.info(
                    "Row %s: Ticket %s validated successfully",
                    row_number,
                    ticket.ticket_id
                )

            except ValidationError as error:
                invalid_tickets.append({
                    "row_number": row_number,
                    "data": row,
                    "error": str(error)
                })

                logger.warning(
                    "Row %s: Ticket validation failed: %s",
                    row_number,
                    error
                )

    logger.info(
        "Validation completed. Valid: %s, Invalid: %s",
        len(valid_tickets),
        len(invalid_tickets)
    )

    return valid_tickets, invalid_tickets


def display_tickets(valid_tickets, invalid_tickets):

    print("\n========== INVALID TICKETS ==========")

    for item in invalid_tickets:
        print(f"\nCSV Row       : {item['row_number']}")
        print(f"Ticket Data   : {item['data']}")
        print(f"Error         : {item['error']}")

    print("\n========== SUMMARY ==========")
    print(f"Total Valid Tickets   : {len(valid_tickets)}")
    print(f"Total Invalid Tickets : {len(invalid_tickets)}")
    print(f"Total Tickets         : {len(valid_tickets) + len(invalid_tickets)}")

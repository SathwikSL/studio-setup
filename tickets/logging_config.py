
import logging


def setup_logging():
    logging.basicConfig(
        filename="tickets.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        force=True
    )

    return logging.getLogger("tickets")

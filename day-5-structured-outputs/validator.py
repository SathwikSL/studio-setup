
import json
from pydantic import ValidationError
from schemas import ComplaintOutput


def validate_output(raw_output: str) -> ComplaintOutput:
    """
    Validate the LLM JSON response using Pydantic.
    """

    try:
        data = json.loads(raw_output)

        validated_data = ComplaintOutput.model_validate(data)

        return validated_data

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON format: {error}"
        ) from error

    except ValidationError as error:
        raise ValueError(
            f"Schema validation failed: {error}"
        ) from error

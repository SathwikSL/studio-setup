
import pytest
from validator import validate_output


def test_valid_complaint():
    raw = """
    {
        "equipment": "MRI machine",
        "urgency": "High",
        "hospital": "City Hospital",
        "next_action": "Send a technician"
    }
    """

    result = validate_output(raw)

    assert result.equipment == "MRI machine"
    assert result.urgency == "High"
    assert result.hospital == "City Hospital"


def test_missing_hospital():
    raw = """
    {
        "equipment": "X-ray machine",
        "urgency": "Medium",
        "hospital": null,
        "next_action": "Schedule inspection"
    }
    """

    result = validate_output(raw)

    assert result.hospital is None


def test_invalid_urgency():
    raw = """
    {
        "equipment": "MRI machine",
        "urgency": "Critical",
        "hospital": "City Hospital",
        "next_action": "Send technician"
    }
    """

    with pytest.raises(ValueError):
        validate_output(raw)


def test_invalid_json():
    raw = '{"equipment": "MRI machine",'

    with pytest.raises(ValueError):
        validate_output(raw)


def test_missing_required_field():
    raw = """
    {
        "equipment": "MRI machine",
        "urgency": "High",
        "hospital": "City Hospital"
    }
    """

    with pytest.raises(ValueError):
        validate_output(raw)


def test_extra_field():
    raw = """
    {
        "equipment": "MRI machine",
        "urgency": "High",
        "hospital": "City Hospital",
        "next_action": "Send technician",
        "extra": "Unexpected value"
    }
    """

    with pytest.raises(ValueError):
        validate_output(raw)


import os
import json
import argparse
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from validator import validate_output


BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

if not API_KEY:
    raise RuntimeError(
        "OPENROUTER_API_KEY not found in the root .env file."
    )

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY
)


def load_prompt(version):
    prompt_path = BASE_DIR / "prompts" / f"{version}.txt"

    if not prompt_path.exists():
        raise FileNotFoundError(
            f"Prompt file not found: {prompt_path}"
        )

    return prompt_path.read_text(encoding="utf-8")


def get_llm_response(system_prompt, complaint):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": complaint
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The LLM returned an empty response.")

    return content


def process_complaint(complaint, version="v2"):

    prompt = load_prompt(version)

    # Add complaint to v1 or replace placeholder in v2.
    if version == "v2":
        system_prompt = prompt.replace("{complaint}", complaint)
    else:
        system_prompt = prompt

    for attempt in range(2):

        try:
            print(f"\nLLM attempt: {attempt + 1}")

            raw_output = get_llm_response(
                system_prompt,
                complaint if version == "v1" else ""
            )

            validated_output = validate_output(raw_output)

            return validated_output

        except ValueError as error:

            print(f"Validation error: {error}")

            if attempt == 0:
                print("Retrying once with correction instructions...")

                system_prompt += """

IMPORTANT CORRECTION:
Your previous response failed JSON or schema validation.
Return a corrected JSON object containing exactly:
equipment, urgency, hospital, next_action.
Urgency must be Low, Medium, or High.
Use null for an unknown hospital.
Return only valid JSON.
"""

            else:
                raise RuntimeError(
                    "LLM output remained invalid after one retry."
                ) from error

    raise RuntimeError("Complaint processing failed.")


def main():

    parser = argparse.ArgumentParser(
        description="Medical Equipment Complaint Trigger CLI"
    )

    parser.add_argument(
        "--prompt",
        choices=["v1", "v2"],
        default="v2",
        help="Choose prompt version"
    )

    args = parser.parse_args()

    print("\n===== MEDICAL EQUIPMENT COMPLAINT TRIGGER =====")
    print("Prompt version:", args.prompt)

    complaint = input("\nEnter complaint: ").strip()

    if not complaint:
        print("Complaint cannot be empty.")
        return

    try:
        result = process_complaint(
            complaint,
            args.prompt
        )

        print("\n===== VALIDATED JSON OUTPUT =====")

        print(
            json.dumps(
                result.model_dump(),
                indent=4
            )
        )

        print("\nStatus: Successfully validated!")

    except Exception as error:
        print("\nProcessing failed:", error)


if __name__ == "__main__":
    main()

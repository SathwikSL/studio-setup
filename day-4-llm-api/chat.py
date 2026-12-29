
import os
import csv
from pathlib import Path
from datetime import datetime, timezone

from openai import OpenAI
from dotenv import load_dotenv

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
    before_sleep_log
)
import logging
from openai import APIStatusError

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
CSV_FILE = Path(__file__).resolve().parent / "cost_log.csv"

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

if not API_KEY:
    raise ValueError("API key not found. Check your .env file.")

# Connect to OpenRouter
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=API_KEY,
    max_retries=0
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# Check whether an error should be retried
def should_retry(exception):

    if isinstance(exception, APIStatusError):
        return (
            exception.status_code == 429
            or 500 <= exception.status_code <= 599
        )

    return False


# Retry configuration with exponential backoff
@retry(
    retry=retry_if_exception(should_retry),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True
)
def create_chat_stream(messages):

    return client.chat.completions.create(
        model=MODEL,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True}
    )

# Model pricing per 1 million tokens (USD)
INPUT_PRICE = 0.15
OUTPUT_PRICE = 0.60


# Create CSV file automatically
def create_csv():
    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                "timestamp",
                "model",
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "input_cost_usd",
                "output_cost_usd",
                "estimated_cost_usd",
                "usage_available"
            ])


# Calculate API cost
def calculate_cost(input_tokens, output_tokens):

    input_cost = (input_tokens / 1_000_000) * INPUT_PRICE
    output_cost = (output_tokens / 1_000_000) * OUTPUT_PRICE

    total_cost = input_cost + output_cost

    return input_cost, output_cost, total_cost


# Save usage and cost to CSV
def log_cost(input_tokens, output_tokens, total_tokens, usage_available):

    input_cost, output_cost, total_cost = calculate_cost(
        input_tokens, output_tokens
    )

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            MODEL,
            input_tokens,
            output_tokens,
            total_tokens,
            f"{input_cost:.12f}",
            f"{output_cost:.12f}",
            f"{total_cost:.12f}",
            usage_available
        ])

    return total_cost


# Create CSV before starting chatbot
create_csv()

# Conversation history
messages = [
    {
        "role": "system",
        "content": "You are a helpful AI assistant."
    }
]

print("\n===== AI STREAMING CHATBOT =====")
print("Type 'exit' to quit.\n")

while True:

    user_input = input("You: ").strip()

    if user_input.lower() == "exit":
        print("Chatbot closed.")
        break

    if not user_input:
        continue

    messages.append({
        "role": "user",
        "content": user_input
    })

    print("\nAssistant: ", end="", flush=True)

    try:
        stream = create_chat_stream(messages)

        assistant_response = ""
        usage = None

        # Stream AI response
        for chunk in stream:

            if chunk.choices:
                content = chunk.choices[0].delta.content

                if content:
                    print(content, end="", flush=True)
                    assistant_response += content

            if chunk.usage:
                usage = chunk.usage

        print("\n")

        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        # Token tracking and cost calculation
        if usage:

            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens
            total_tokens = usage.total_tokens

            cost = log_cost(
                input_tokens,
                output_tokens,
                total_tokens,
                True
            )

            print("Input tokens:", input_tokens)
            print("Output tokens:", output_tokens)
            print("Total tokens:", total_tokens)
            print(f"Estimated cost: ${cost:.12f}")
            print("Cost saved to cost_log.csv")

        else:
            print("Token usage unavailable.")
            log_cost(0, 0, 0, False)

        print()

    except Exception as e:

        print("\nAPI Error:", e)
        messages.pop()

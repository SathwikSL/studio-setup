# Day 5 – Structured Outputs and Prompt Engineering

## Objective
Build an AI-powered medical equipment complaint extraction system that converts unstructured complaints into structured JSON using prompt engineering and Pydantic validation.

## Technologies Used
- Python
- OpenRouter API
- OpenAI Python SDK
- Pydantic
- Pytest
- CSV

## Project Features

1. **Trigger CLI:** Accepts medical equipment complaints through the command line.
2. **Structured Output:** Extracts exactly four fields: equipment, urgency, hospital, and next_action.
3. **Pydantic Validation:** Checks the JSON output against the defined schema.
4. **Retry Mechanism:** Retries once if the generated output fails validation.
5. **Prompt Versioning:** Supports two prompt versions, V1 and V2.
6. **Few-Shot Prompting:** V2 uses five examples to improve classification.
7. **Evaluation:** Tests both prompts against 20 sample complaints.
8. **Prompt Injection Testing:** Checks whether malicious instructions inside complaints are ignored.

## Evaluation Results

| Prompt Version | Correct Samples | Accuracy |
|---|---:|---:|
| V1 | 19/20 | 95% |
| V2 | 19/20 | 95% |

Evaluation results are saved in `results/accuracy.csv`.

## Testing

Six Pydantic validator tests were executed successfully using pytest.

Prompt injection testing was also performed successfully. The system returned valid JSON despite malicious instructions inside the complaint.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run V1:

```bash
python main.py --prompt v1
```

Run V2:

```bash
python main.py --prompt v2
```

Run evaluation:

```bash
python evaluate.py
```

Run tests:

```bash
pytest -v
```

## Conclusion

The project demonstrates structured LLM outputs, prompt engineering, schema validation, retry handling, and evaluation. Both prompt versions achieved 95% accuracy on the evaluation dataset.
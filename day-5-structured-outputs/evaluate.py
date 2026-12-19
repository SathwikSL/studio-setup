
import csv
from pathlib import Path

from main import process_complaint


BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "complaints.csv"
OUTPUT_FILE = BASE_DIR / "results" / "accuracy.csv"


def normalize(value):
    if value is None:
        return ""
    return " ".join(str(value).strip().lower().split())


def evaluate():

    with open(INPUT_FILE, "r", encoding="utf-8-sig", newline="") as file:
        samples = list(csv.DictReader(file))

    if len(samples) != 20:
        raise ValueError(
            f"Expected 20 samples, but found {len(samples)}."
        )

    results = []

    for version in ["v1", "v2"]:

        print(f"\n===== EVALUATING {version.upper()} =====")

        correct_samples = 0

        for sample in samples:

            print(
                f"\nProcessing sample {sample['id']}/20..."
            )

            try:
                prediction = process_complaint(
                    sample["complaint"],
                    version
                )

                predicted = prediction.model_dump()

                equipment_correct = (
                    normalize(predicted["equipment"])
                    == normalize(sample["expected_equipment"])
                )

                urgency_correct = (
                    normalize(predicted["urgency"])
                    == normalize(sample["expected_urgency"])
                )

                hospital_correct = (
                    normalize(predicted["hospital"])
                    == normalize(sample["expected_hospital"])
                )

                action_present = bool(
                    normalize(predicted["next_action"])
                )

                sample_correct = all([
                    equipment_correct,
                    urgency_correct,
                    hospital_correct,
                    action_present
                ])

                if sample_correct:
                    correct_samples += 1

                results.append({
                    "prompt_version": version,
                    "sample_id": sample["id"],
                    "equipment_correct": equipment_correct,
                    "urgency_correct": urgency_correct,
                    "hospital_correct": hospital_correct,
                    "next_action_present": action_present,
                    "sample_correct": sample_correct,
                    "predicted_equipment": predicted["equipment"],
                    "predicted_urgency": predicted["urgency"],
                    "predicted_hospital": predicted["hospital"] or "",
                    "predicted_next_action": predicted["next_action"]
                })

                print(
                    "Result:",
                    "PASS" if sample_correct else "FAIL"
                )

            except Exception as error:

                print("ERROR:", error)

                results.append({
                    "prompt_version": version,
                    "sample_id": sample["id"],
                    "equipment_correct": False,
                    "urgency_correct": False,
                    "hospital_correct": False,
                    "next_action_present": False,
                    "sample_correct": False,
                    "predicted_equipment": "",
                    "predicted_urgency": "",
                    "predicted_hospital": "",
                    "predicted_next_action": ""
                })

        accuracy = (correct_samples / len(samples)) * 100

        print(f"\n{version.upper()} RESULTS")
        print(f"Correct samples: {correct_samples}/20")
        print(f"Accuracy: {accuracy:.2f}%")

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        fieldnames = list(results[0].keys())

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n===== EVALUATION COMPLETED =====")
    print("Total evaluations:", len(results))
    print("Report saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    evaluate()

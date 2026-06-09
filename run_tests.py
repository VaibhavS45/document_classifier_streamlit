"""Run simple tests against the lightweight classifier and utils.
Usage: python run_tests.py
"""
import json
from pathlib import Path

from main import classify_document, structured_output

SAMPLES_DIR = Path(__file__).parent / "samples"


def run_sample(path):
    text = path.read_text(encoding="utf-8")
    print(f"\n--- Testing {path.name} ---")
    cls = classify_document(text)
    print("Classification:", cls)
    out = structured_output(text, cls['label'])
    print("Structured output keys:", list(out['extracted_fields'].keys()))
    return {"file": path.name, "classification": cls, "output": out}


def main():
    results = []
    for f in sorted(SAMPLES_DIR.glob("*.txt")):
        results.append(run_sample(f))

    # save results
    out_path = Path("test_results.json")
    out_path.write_text(json.dumps(results, indent=2))
    print('\nSaved results to', out_path)


if __name__ == "__main__":
    main()

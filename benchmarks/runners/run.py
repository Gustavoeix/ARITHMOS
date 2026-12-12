import json
from pathlib import Path
from arithmos.bench import benchmark

report = benchmark()
fixture = Path(__file__).resolve().parents[1] / "problems" / "modular.json"
expected = json.loads(fixture.read_text())
if [r["formula"] for r in report["records"]] != [
    f for f in expected for _ in range(2)
] or not all(r["correct"] for r in report["records"]):
    raise SystemExit("benchmark mismatch")
print(json.dumps(report, indent=2))

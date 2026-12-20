"""Shared command line for a standalone experiment. No network or third-party imports."""
import argparse
import json
from pathlib import Path


def main(experiment):
    parser = argparse.ArgumentParser(description=experiment.__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare every row with results.json")
    mode.add_argument("--write", action="store_true", help="Regenerate results.json")
    mode.add_argument("--case", type=int, help="Print a zero-based case")
    args = parser.parse_args()
    result = experiment()
    path = Path(__file__).with_name("results.json")
    if args.check:
        if json.loads(path.read_text(encoding="utf-8")) != result:
            raise SystemExit("Mismatch with results.json. Inspect the changed cases.")
        print(f"Reproduced {len(result['cases'])} cases.")
    if args.write:
        rows = ",\n".join("    " + json.dumps(row, sort_keys=True) for row in result["cases"])
        path.write_text('{\n  "summary": ' + json.dumps(result["summary"], sort_keys=True)
                        + ',\n  "cases": [\n' + rows + '\n  ]\n}\n', encoding="utf-8")
    if args.case is not None and not 0 <= args.case < len(result['cases']):
        parser.error("case number outside the experiment")
    print(json.dumps(result["summary"] if args.case is None else result["cases"][args.case],
                     indent=2, sort_keys=True))

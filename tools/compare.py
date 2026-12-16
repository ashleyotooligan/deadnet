"""Paired starting inventories; report convergence over 100 seeds."""
import argparse
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from deadnet.dialect import naming
from deadnet.protocol import write


def compare(count):
    rows = []
    for i in range(count):
        for split in (False, True):
            _, result = naming(i, split)
            rows.append(result)
    summary = {}
    for kind in ("loop", "split"):
        group = [r for r in rows if r["topology"] == kind]
        turns = [r["turns"] for r in group if r["component_agreement"]]
        summary[kind] = {"runs": len(group), "agreed_by_budget": len(turns),
                         "one_name": sum(r["one_name"] for r in group),
                         "median_turns_agreed": statistics.median(turns) if turns else None,
                         "max_turns_agreed": max(turns, default=None)}
    return {"budget": 500, "summary": summary, "runs": rows}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", default="runs/comparison.json")
    args = cli.parse_args()
    data = compare(100)
    write(args.out, data)
    print(data["summary"])

"""Regenerate missing archived trajectories without appending to the search log."""
import json
import sys

from experiments.eval import R, load, simulate


def restore(versions):
    rows = [json.loads(line) for line in (R / "log.jsonl").read_text().splitlines()]
    archived = [row for row in rows if row["file"]]
    unknown = versions - {row["id"] for row in archived}
    if unknown:
        raise SystemExit(f"Unknown versions: {sorted(unknown)}")
    for row in archived:
        if versions and row["id"] not in versions:
            continue
        target = R / (row["file"] + ".npz")
        if target.exists():
            continue
        policy = load(R / (row["id"] + ".py"))
        result = simulate(policy, row["mu"], file=row["file"])
        if any(result[k] != row[k] for k in ("steps", "reason", "x", "y", "clear")):
            raise RuntimeError(f"{target} differs from the archive. Check dependency versions.")
        print(target, flush=True)


if __name__ == "__main__":
    restore(set(sys.argv[1:]))

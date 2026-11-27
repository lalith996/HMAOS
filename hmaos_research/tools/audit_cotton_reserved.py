"""Independent line-by-line audit of the one-time reserved cotton result."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output/sat_cotton_reserved"
DELAY, EVERY = 10, 4
FP, FN, ABSTAIN, QUERY = 2.0, 4.0, .6, .12


def main() -> None:
    report = json.loads((OUT / "reserved_report.json").read_text())
    rows = [json.loads(line) for line in (OUT / "reserved_decisions.jsonl").read_text().splitlines()]
    violations = []
    for name, expected in report["source_sha256"].items():
        source = ROOT / name
        if not source.exists() or hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            violations.append(f"reserved source hash mismatch {name}")
    manifest = json.loads((OUT / "freeze_manifest.json").read_text())
    for name, expected in manifest["sha256"].items():
        source = ROOT / name
        if not source.exists() or hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            violations.append(f"frozen source hash mismatch {name}")
    observed = defaultdict(list)
    common = defaultdict(set)
    seen = set()
    for r in rows:
        key = (r["experiment"], r["plot"], r["date"], r["method"])
        if key in seen:
            violations.append(f"duplicate {key}")
        seen.add(key)
        common[key[:3]].add((r["target_depletion"], r["target_alert"]))
        if (r["target_depletion"] >= .65) != r["target_alert"]:
            violations.append(f"threshold mismatch {key}")
        today = date.fromisoformat(r["date"])
        old = r["last_routine_date"]
        pending = r["pending_date"]
        if old and (today - date.fromisoformat(old)).days < DELAY:
            violations.append(f"routine observation too recent {key}")
        if pending and not 0 < (today - date.fromisoformat(pending)).days < DELAY:
            violations.append(f"pending observation not strictly past {key}")
        if r["queried"]:
            if r["event_index"] % EVERY != 0 or pending is None or r["used_date"] != pending:
                violations.append(f"invalid request {key}")
        elif r["used_date"] != old:
            violations.append(f"unrequested source changed {key}")
        if r["used_date"] and date.fromisoformat(r["used_date"]) >= today:
            violations.append(f"future observation used {key}")
        observed[(r["experiment"], r["method"])].append(r)
    for key, targets in common.items():
        if len(targets) != 1:
            violations.append(f"methods have different target {key}")
    recalculated = {}
    for key, group in observed.items():
        expense = 0.0
        counts = {"correct": 0, "false_alarms": 0, "missed_alerts": 0,
                  "abstentions": 0, "queries": 0}
        for r in group:
            if r["queried"]:
                counts["queries"] += 1
                expense += QUERY
            if r["advice"] is None:
                counts["abstentions"] += 1
                expense += ABSTAIN
            elif bool(r["advice"]) == r["target_alert"]:
                counts["correct"] += 1
            elif r["advice"] == 1:
                counts["false_alarms"] += 1
                expense += FP
            else:
                counts["missed_alerts"] += 1
                expense += FN
        expected = report["by_experiment"][key[0]][key[1]]
        for name, count in counts.items():
            if count != expected[name]:
                violations.append(f"{name} mismatch {key}")
        if len(group) != expected["decisions"] or abs(expense/len(group) - expected["loss_per_decision"]) > 1e-10:
            violations.append(f"loss or denominator mismatch {key}")
        recalculated["/".join(key)] = {"decisions": len(group), "loss": expense/len(group), **counts}
    audit = {"rows": len(rows), "unique_plot_dates": len(common),
             "experiment_method_groups": len(observed), "violations": violations,
             "recalculated": recalculated}
    (OUT / "independent_audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True)+"\n")
    print(json.dumps({k: audit[k] for k in ("rows", "unique_plot_dates", "experiment_method_groups", "violations")}, indent=2))
    if violations:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

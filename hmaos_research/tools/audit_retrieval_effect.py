"""Check whether source retrieval changes current HMAOS actions or state."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
import tempfile

from hmaos.engine import DecisionInputs, run_decision
from hmaos.sources import read_power, sha256
from hmaos.twin import Cell, Weather


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    power = ROOT / "data/raw/nasa_power/pune/power_20250201_20250228.json"
    evidence = ROOT / "docs/evidence.json"
    destination = ROOT / "results/retrieval_effect"
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        empty = Path(directory) / "empty.json"
        empty.write_text("[]\n")
        for day in read_power(power):
            cells = (Cell(0, 0, 40.0, 100.0, 10.0, 20.0, 0.2, 6.5, 5.0,
                          crop="tomato"),)
            inputs = DecisionInputs(cells=cells,
                                    weather=Weather(day["PRECTOTCORR"], day["T2M"], 4.0,
                                                    f"POWER {day['date']}; ET assumed"),
                                    irrigation_budget_mm=8.0,
                                    moisture_source="scenario_assumption",
                                    capacity_source="scenario_assumption",
                                    decision_date=day["date"])
            off = run_decision(inputs, empty)
            on = run_decision(inputs, evidence)
            rows.append({"date": day["date"],
                         "retrieval_off_actions": off["approved_actions"],
                         "retrieval_on_actions": on["approved_actions"],
                         "retrieval_off_state": off["simulated_state"]["cells"],
                         "retrieval_on_state": on["simulated_state"]["cells"],
                         "retrieval_off_citations": sum(len(x["evidence"]) for x in off["source_explanations"]),
                         "retrieval_on_citations": sum(len(x["evidence"]) for x in on["source_explanations"])})
    report = {"status": "retrieval_traceability_check_not_rag_agronomic_ablation",
              "weather_sha256": sha256(power), "evidence_sha256": sha256(evidence),
              "n_matched_days": len(rows),
              "actions_identical_all_days": all(r["retrieval_off_actions"] == r["retrieval_on_actions"] for r in rows),
              "simulated_states_identical_all_days": all(r["retrieval_off_state"] == r["retrieval_on_state"] for r in rows),
              "retrieval_on_citation_count": sum(r["retrieval_on_citations"] for r in rows),
              "retrieval_off_citation_count": sum(r["retrieval_off_citations"] for r in rows),
              "rotation_planner_operational": False,
              "four_arm_rotation_by_retrieval_test": "not estimable: no executable rotation planner or crop outcome model",
              "reason": "Bibliographic context is now retrieved before proposals but is not read by the allocation rule; explanation citations are also attached afterward. The separate observation-schema gate and planner have their own retrieval tests."}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "matched_days.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

"""Engineering replay of inspected results through the label-free service.

This is numerical equivalence verification, not another independent test.
"""
from datetime import date, timedelta
import json
import math
from pathlib import Path

from hmaos.cotton_advisory_service import (Observation, ForcingDay, EvidencePacket,
                                         ReceivedFeedback, FrozenModel, advise)
from hmaos.cotton_flux_model import plot_context, weather
from run_sat_flux import BASE, RAW, OUT, verify, sha, write


def main():
    verify()
    fitted = json.loads((OUT/"fitted_model.json").read_text())
    report = json.loads((OUT/"reserved_report.json").read_text())
    selected = report["candidate"]
    if selected != "flux_online_10_45":
        raise ValueError("This explicit refactor is for the selected 10/45 configuration")
    model = FrozenModel(fitted["flux"]["eto_coefficient"], fitted["flux"]["water_coefficient"],
            tuple(fitted["flux"]["residuals"]), tuple(fitted["residuals"]),
            "fitted_model.json#sha256="+sha(OUT/"fitted_model.json"))
    saved = [json.loads(s) for s in (OUT/"reserved_decisions.jsonl").read_text().splitlines()]
    met = weather(str(RAW))
    logs, errors = [], []
    for e in report["by_experiment"]:
        group = sorted([r for r in saved if r["method"] == selected and r["case"]["experiment"] == e],
                       key=lambda r:(r["case"]["date"],r["case"]["plot"]))
        prior_outcomes = []  # Evaluator-owned; never sent before their receipt date.
        for row in group:
            c = row["case"]
            now = date.fromisoformat(c["date"])
            info = plot_context(str(RAW),e).get(c["plot"])
            obs = None
            daily = None
            if c["last_date"]:
                old = date.fromisoformat(c["last_date"])
                obs = Observation(c["last_date"], (old+timedelta(days=10)).isoformat(), c["last"],
                                  f"USDA:33213621.v1/{e}/{c['plot']}/{c['last_date']}")
                if info:
                    daily = []
                    for i in range(1,(now-old).days):
                        day = old+timedelta(days=i)
                        stamp = day.isoformat()
                        rain, eto = met["RAIN"].get(stamp), met["REFET"].get(stamp)
                        if rain is None or eto is None or not math.isfinite(rain) or not math.isfinite(eto) or min(rain,eto)<0:
                            daily = None
                            break
                        daily.append(ForcingDay(stamp, (day+timedelta(days=1)).isoformat(),eto,rain,
                            info["irrigation_mm"].get(stamp,0.),f"USDA:33213621.v1/AZMET+{e}/{c['plot']}"))
            packet = EvidencePacket(c["date"],e,c["plot"],obs,tuple(daily) if daily is not None else None,
                       info["taw_mm"] if info else None,f"USDA:33213621.v1/{e}/SLFC1+SLWP","assumed_replay")
            feedback = tuple(f for f in prior_outcomes if f.received_on <= c["date"])
            decision = advise(packet,model,method="flux_online",feedback=feedback)
            expected = row["decision"]
            for key in ("advice","probability","forecast","online_bias"):
                a,b=decision[key],expected[key]
                equal = a == b if a is None or b is None else math.isclose(a,b,abs_tol=1e-12)
                if not equal:
                    errors.append({"experiment":e,"plot":c["plot"],"date":c["date"],"field":key,"actual":a,"expected":b})
            logs.append({"experiment":e,"plot":c["plot"],"decision_date":c["date"],**decision})
            if decision["uncorrected_forecast"] is not None:
                # Only the evaluator can see this current answer, after advice.
                prior_outcomes.append(ReceivedFeedback(c["date"],(now+timedelta(days=10)).isoformat(),
                    c["target"],decision["uncorrected_forecast"],e,c["plot"],"USDA:33213621.v1"))
    with (OUT/"service_advice.jsonl").open("w") as f:
        for r in logs:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+"\n")
    status={"status":"PASS" if not errors else "FAIL", "decisions_checked":len(logs),
            "mismatches":errors,"comparison":"engineering equivalence on already consumed 2023 records; not new validation",
            "service_sha256":sha(BASE/"src/hmaos/cotton_advisory_service.py"),
            "verifier_sha256":sha(Path(__file__)),"advice_sha256":sha(OUT/"service_advice.jsonl")}
    write(OUT/"service_verification.json",status)
    print(json.dumps(status,indent=2))
    if errors:raise SystemExit(1)


if __name__ == "__main__":
    main()

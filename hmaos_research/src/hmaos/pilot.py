"""Prospective trial assignment and observation checks; never generates outcomes."""

from __future__ import annotations

from collections import defaultdict
import csv
import json
from pathlib import Path
import random

from .sources import sha256


def plan_from_csv(plots_csv: Path, destination: Path, *, seed: int) -> dict:
    """Randomize real, user-supplied plots within farm/block/crop strata."""
    with plots_csv.open(newline="") as stream:
        plots = list(csv.DictReader(stream))
    if not plots:
        raise ValueError("Provide real plot identifiers in the input CSV")
    required = {"farm_id", "block_id", "plot_id", "crop", "cropped_area_m2"}
    if any(not required <= set(row) or any(not row[key].strip() for key in required) for row in plots):
        raise ValueError(f"Required nonblank columns: {', '.join(sorted(required))}")
    identifiers = [(row["farm_id"], row["plot_id"]) for row in plots]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Duplicate farm/plot identifier")
    for row in plots:
        try:
            area = float(row["cropped_area_m2"])
        except ValueError as exc:
            raise ValueError("Every real plot needs numeric cropped_area_m2") from exc
        if area <= 0:
            raise ValueError("Every real plot needs positive cropped_area_m2")
    strata = defaultdict(list)
    for row in plots:
        strata[(row["farm_id"], row["block_id"], row["crop"])].append(row)
    rng = random.Random(seed)
    assignments = []
    for key, members in sorted(strata.items()):
        if len(members) < 2:
            raise ValueError(f"Stratum {key} needs at least two real plots")
        members = sorted(members, key=lambda row: row["plot_id"])
        rng.shuffle(members)
        for index, row in enumerate(members):
            assignments.append({**row, "arm": "hmaos" if index % 2 == 0 else "standard_practice",
                                "assignment_status": "planned_not_executed"})
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(assignments[0]))
        writer.writeheader()
        writer.writerows(assignments)
    protocol = {"seed": seed, "input_file": str(plots_csv), "assignment_file": str(destination),
                "assignment_sha256": sha256(destination),
                "n_plots": len(assignments), "n_strata": len(strata),
                "allocation": "within farm/block/crop; difference between arms <= 1 per stratum",
                "status": "planned_assignment_only_no_field_outcomes",
                "primary_outcome": "observed fresh harvest kg per measured cropped m²",
                "analysis_unit": "physical plot, not plant, sample or day"}
    destination.with_suffix(".protocol.json").write_text(json.dumps(protocol, indent=2) + "\n")
    return protocol

"""Conservative input normalization for crop-model validation.

Parsing a date does not establish a treatment assignment. Source annotations are
kept separate from dates and unresolved semantics block simulation eligibility.
"""
from datetime import date, datetime
import math
import re


def parse_operation_dates(value, column_year: int) -> dict:
    """Use the visible month/day and year header; preserve all annotations.

    No crop or replant abbreviation is silently expanded. In particular, an
    unqualified event in a shared corn/soybean row is not assigned to both crops.
    """
    if isinstance(value, (datetime, date)):
        return {"events": [{"date": date(column_year, value.month, value.day).isoformat(),
                            "annotation": ""}],
                "prefix": "", "encoded_year": value.year,
                "year_from_header": True, "unparsed": False}
    raw = str(value).strip()
    matches = list(re.finditer(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?![\d/])", raw))
    if not matches:
        return {"events": [], "prefix": raw, "encoded_year": None,
                "year_from_header": True, "unparsed": True}
    events = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(raw)
        annotation = raw[match.end():end].strip(" ,;.\t\n")
        events.append({"date": date(column_year, int(match[1]), int(match[2])).isoformat(),
                       "annotation": annotation})
    prefix = raw[:matches[0].start()].strip()
    return {"events": events, "prefix": prefix, "encoded_year": None,
            "year_from_header": True, "unparsed": bool(prefix)}


def nitrogen_mass_kg_ha(value: float, basis: str) -> float:
    """Convert explicitly labelled mineral-N mass to kg N/ha.

    Ratios use integer molar masses (14/18 and 14/62), adequate to precision of
    most field assays. Unknown units must be resolved at source, never guessed.
    """
    factors = {"kg_N_ha": 1.0, "kg_NH4_ha": 14.0 / 18.0,
               "kg_NO3_ha": 14.0 / 62.0}
    if not math.isfinite(value) or value < 0:
        raise ValueError("Mineral N must be finite and nonnegative")
    if basis not in factors:
        raise ValueError("Explicit supported nitrogen mass basis required")
    return value * factors[basis]


def profile_mean(values, bounds_cm, top_cm: float, bottom_cm: float) -> float:
    """Depth-weight a volumetric state over the measured interval.

    Valid for volumetric water content; not a stock or gravimetric concentration
    conversion. Never extrapolates below the model profile or across gaps.
    """
    if not math.isfinite(top_cm) or not math.isfinite(bottom_cm) or top_cm < 0 or bottom_cm <= top_cm:
        raise ValueError("Invalid measurement depth")
    if len(bounds_cm) != len(values) + 1 or not values:
        raise ValueError("Layer bounds and values do not match")
    if not all(math.isfinite(x) for x in [*bounds_cm, *values]):
        raise ValueError("Profile contains non-finite values")
    if bounds_cm[0] > top_cm or bounds_cm[-1] < bottom_cm:
        raise ValueError("Measured interval extends outside model profile")
    if any(b <= a for a, b in zip(bounds_cm, bounds_cm[1:])):
        raise ValueError("Layer bounds must increase strictly")
    return sum(v * max(0., min(b, bottom_cm) - max(a, top_cm))
               for v, a, b in zip(values, bounds_cm, bounds_cm[1:])) / (bottom_cm - top_cm)

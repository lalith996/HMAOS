"""Optional, credentialed reader for India's official daily mandi-price feed.

Prices are market observations. They are not farm-gate revenue or evidence of
HMAOS intervention benefit. No observation is generated when the API is down.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import urlopen


RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"
RESOURCE_PAGE = "https://data.gov.in/resource/current-daily-price-various-commodities-various-markets-mandi"
API_BASE = f"https://api.data.gov.in/resource/{RESOURCE_ID}"
KEY_ENV = "HMAOS_DATA_GOV_IN_API_KEY"


def _arrival_date(value: str) -> str:
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(value.strip(), fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError(f"Unrecognized market arrival date: {value!r}")


def _price(value: object) -> float:
    result = float(value)
    if result < 0 or result == float("inf") or result != result:
        raise ValueError("Invalid market price")
    return result


def parse_market_records(payload: dict) -> list[dict]:
    """Validate observed rows while preserving their reported price unit."""
    if not isinstance(payload.get("records"), list):
        raise ValueError("OGD response has no records list")
    output = []
    for row in payload["records"]:
        if not isinstance(row, dict):
            raise ValueError("Market record is not an object")
        required = ("state", "district", "market", "commodity", "arrival_date",
                    "min_price", "max_price", "modal_price")
        if any(row.get(field) in (None, "") for field in required):
            raise ValueError("Market record missing a required field")
        minimum, maximum, modal = (_price(row[name]) for name in
                                   ("min_price", "max_price", "modal_price"))
        if not minimum <= modal <= maximum:
            raise ValueError("Modal price outside reported range")
        output.append({"state": str(row["state"]).strip(),
                       "district": str(row["district"]).strip(),
                       "market": str(row["market"]).strip(),
                       "commodity": str(row["commodity"]).strip(),
                       "variety": str(row.get("variety") or "").strip(),
                       "arrival_date": _arrival_date(str(row["arrival_date"])),
                       "min_price": minimum, "max_price": maximum,
                       "modal_price": modal,
                       "reported_price_unit": row.get("unit") or None})
    return output


def fetch_market_snapshot(directory: Path, *, state: str, commodity: str,
                          limit: int = 100, api_key: str | None = None,
                          api_key_file: Path | None = None) -> dict:
    """Cache one exact API response; never write the API key to disk or output."""
    key = api_key or os.environ.get(KEY_ENV)
    if not key and api_key_file is not None and api_key_file.exists():
        key = api_key_file.read_text().strip()
    if not key:
        raise RuntimeError(f"Configure {KEY_ENV} or a local API key file to access the official OGD API")
    if not 1 <= limit <= 10000 or not state.strip() or not commodity.strip():
        raise ValueError("State, commodity and a limit from 1 to 10000 are required")
    filters = {"state": state.strip(), "commodity": commodity.strip()}
    query = urlencode({"api-key": key, "format": "json", "limit": limit,
                       **{f"filters[{name}]": value for name, value in filters.items()}})
    try:
        with urlopen(f"{API_BASE}?{query}", timeout=30) as response:
            body = response.read()
    except Exception:
        # urllib errors may contain the request URL, including the credential.
        raise RuntimeError("Official OGD API request failed; check portal availability and key") from None
    try:
        payload = json.loads(body)
        records = parse_market_records(payload)
    except (ValueError, TypeError, KeyError) as exc:
        raise ValueError("Official OGD API returned invalid market records") from exc
    if not records:
        raise ValueError("Official OGD API returned no matching market observations")
    now = datetime.now(timezone.utc).isoformat()
    directory.mkdir(parents=True, exist_ok=True)
    safe_state = re.sub(r"[^a-z0-9]+", "_", state.strip().lower()).strip("_")
    safe_commodity = re.sub(r"[^a-z0-9]+", "_", commodity.strip().lower()).strip("_")
    filename = f"mandi_{safe_state}_{safe_commodity}_{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    target = directory / filename
    target.write_bytes(body)
    manifest = {"source_page": RESOURCE_PAGE, "resource_id": RESOURCE_ID,
                "retrieved_utc": now, "state_filter": filters["state"],
                "commodity_filter": filters["commodity"], "limit": limit,
                "record_count": len(records),
                "earliest_arrival_date": min(row["arrival_date"] for row in records),
                "latest_arrival_date": max(row["arrival_date"] for row in records),
                "sha256": hashlib.sha256(body).hexdigest(),
                "price_unit_status": "as reported by source; missing unit remains unknown",
                "file": str(target)}
    target.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest

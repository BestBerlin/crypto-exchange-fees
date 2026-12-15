"""Recalculate the 15 December 2026 derivatives sample, offline. Python 3.9+."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "observations.csv"
RESULT = ROOT / "results.json"
NOTIONAL = Decimal("10000")
BPS = {"fraction": Decimal("10000"), "percent": Decimal("100"),
       "ppm": Decimal("0.01"), "bps": Decimal("1")}
FIELDS = ("venue tier product unit maker taker observed_utc source_url evidence_url "
          "request_header digest_scope evidence_sha256").split()


def calculate():
    with SOURCE.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected CSV header")
        source = list(reader)
    if len(source) != 10 or len({r["venue"].strip().casefold() for r in source}) != 10:
        raise ValueError("This edition requires ten distinct venues")
    rows, takers = [], []
    for line, row in enumerate(source, 2):
        def require(ok, reason):
            if not ok:
                raise ValueError(f"CSV line {line}: {reason}")

        require(None not in row and all(row[k] for k in FIELDS if k != "request_header"),
                "missing or extra field")
        require(row["unit"] in BPS, "unknown rate unit")
        require(row["digest_scope"] in {"decoded response body", "rendered text"},
                "unknown digest scope")
        require(re.fullmatch(r"[0-9a-f]{64}", row["evidence_sha256"]), "invalid digest")
        for key in ("source_url", "evidence_url"):
            url = urlsplit(row[key])
            require(url.scheme == "https" and url.hostname and url.username is None,
                    "expected a public HTTPS URL")
        stamp = row["observed_utc"]
        require(stamp.endswith("Z") and datetime.fromisoformat(stamp[:-1]).date().isoformat()
                == "2026-12-15", "unexpected observation date")
        require(row["request_header"] == ("x-cosmos-block-height: 118120687"
                if row["venue"] == "dYdX" else ""), "unexpected request header")
        for key in ("maker", "taker"):
            require(re.fullmatch(r"[0-9]{1,7}(?:[.][0-9]{1,12})?", row[key]),
                    "expected an unsigned decimal")
        maker, taker = (Decimal(row[k]) * BPS[row["unit"]] for k in ("maker", "taker"))
        require(max(maker, taker) <= 10000, "rate exceeds the fill value")
        maker_cost, taker_cost = (NOTIONAL * fee / 10000 for fee in (maker, taker))
        takers.append(taker_cost)
        rows.append({"venue": row["venue"], "tier": row["tier"], "product": row["product"],
                     "maker_bps": maker, "taker_bps": taker, "maker_usd": maker_cost,
                     "taker_usd": taker_cost, "taker_minus_maker_usd": taker_cost - maker_cost,
                     **{key: row[key] for key in FIELDS[6:]}})
    return {"observed_date_utc": "2026-12-15", "observations_sha256": sha256(SOURCE.read_bytes()).hexdigest(),
            "single_fill_notional_usd": int(NOTIONAL), "venue_count": len(rows),
            "taker_usd": {"min": min(takers), "median": median(takers), "max": max(takers)},
            "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate results.json from the CSV")
    mode.add_argument("--check", action="store_true", help="compare against results.json (default)")
    args = parser.parse_args()
    result = calculate()
    encoded = json.dumps(result, indent=2, ensure_ascii=False, default=float) + "\n"
    if json.loads(encoded, parse_float=Decimal) != result:
        raise ValueError("Cannot represent a decimal exactly in the JSON output")
    if args.write:
        RESULT.write_bytes(encoded.encode("utf-8"))
    elif not RESULT.is_file() or RESULT.read_bytes() != encoded.encode("utf-8"):
        raise SystemExit("Verification failed. Check the CSV and results.json before regenerating.")
    print("Recalculated" if args.write else "Verified", len(result["rows"]), "venues.")
    print("Taker fees in USD at a single USD 10,000 fill:",
          ", ".join(f"{key} {fee:.2f}" for key, fee in result["taker_usd"].items()))


if __name__ == "__main__":
    main()

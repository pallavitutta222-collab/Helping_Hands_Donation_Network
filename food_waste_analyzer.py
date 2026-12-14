"""Field-research food waste and surplus redistribution analyzer.

Processes daily surplus logs collected from restaurants, hotels, and dhabas
(such as F3 and Suhana mentioned in the SIP report) to quantify:
- Edible food rescued for NGOs/orphanages/old-age homes (meals saved)
- Spoiled food diverted to biogas plants (methane & fertilizer output)
- Per-outlet surplus rates and zero-waste diversion efficiency
"""

from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

from biogas_calculator import simulate_anaerobic_digestion

KG_PER_MEAL = 0.45


@dataclass(frozen=True)
class OutletSummary:
    outlet_name: str
    outlet_type: str
    records: int
    total_prepared_kg: float
    total_surplus_kg: float
    total_edible_kg: float
    total_spoiled_kg: float
    estimated_meals_rescued: int
    surplus_rate_pct: float


def analyze_waste_csv(csv_path: str | Path) -> dict[str, Any]:
    """Analyze a food-waste field research CSV file and return summary metrics."""
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Input CSV not found: {path}")

    outlet_buckets: dict[tuple[str, str], list[dict[str, float]]] = defaultdict(list)
    total_prepared = 0.0
    total_surplus = 0.0
    total_edible = 0.0
    total_spoiled = 0.0

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            prepared = float(row["prepared_kg"])
            surplus = float(row["surplus_kg"])
            edible = float(row["edible_kg"])
            spoiled = float(row["spoiled_kg"])

            total_prepared += prepared
            total_surplus += surplus
            total_edible += edible
            total_spoiled += spoiled

            key = (row["outlet_name"].strip(), row["outlet_type"].strip())
            outlet_buckets[key].append(
                {
                    "prepared": prepared,
                    "surplus": surplus,
                    "edible": edible,
                    "spoiled": spoiled,
                }
            )

    outlets: list[OutletSummary] = []
    for (name, otype), entries in sorted(outlet_buckets.items()):
        prep = sum(e["prepared"] for e in entries)
        surp = sum(e["surplus"] for e in entries)
        edib = sum(e["edible"] for e in entries)
        spoil = sum(e["spoiled"] for e in entries)
        surplus_rate = round((surp / prep) * 100.0, 2) if prep > 0 else 0.0
        outlets.append(
            OutletSummary(
                outlet_name=name,
                outlet_type=otype,
                records=len(entries),
                total_prepared_kg=round(prep, 2),
                total_surplus_kg=round(surp, 2),
                total_edible_kg=round(edib, 2),
                total_spoiled_kg=round(spoil, 2),
                estimated_meals_rescued=int(round(edib / KG_PER_MEAL)),
                surplus_rate_pct=surplus_rate,
            )
        )

    biogas = simulate_anaerobic_digestion(total_spoiled)
    diversion_pct = round(
        ((total_edible + total_spoiled) / total_surplus) * 100.0, 2
    ) if total_surplus > 0 else 0.0

    return {
        "source_file": str(path),
        "totals": {
            "prepared_kg": round(total_prepared, 2),
            "surplus_kg": round(total_surplus, 2),
            "edible_rescued_kg": round(total_edible, 2),
            "estimated_meals_rescued": int(round(total_edible / KG_PER_MEAL)),
            "spoiled_to_biogas_kg": round(total_spoiled, 2),
            "zero_waste_diversion_pct": diversion_pct,
        },
        "biogas_recovery": asdict(biogas),
        "outlets": [asdict(o) for o in outlets],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze restaurant/dhaba food waste field-research data."
    )
    parser.add_argument(
        "--input",
        default="data/field_research_sample.csv",
        help="Path to field research CSV file.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output JSON report.",
    )
    args = parser.parse_args()

    report = analyze_waste_csv(args.input)
    if args.json:
        print(json.dumps(report, indent=2))
        return

    totals = report["totals"]
    biogas = report["biogas_recovery"]
    print("=== Helping Hands Field Research Analytics ===")
    print(f"Prepared Food       : {totals['prepared_kg']} kg")
    print(f"Total Surplus       : {totals['surplus_kg']} kg")
    print(f"Edible Rescued      : {totals['edible_rescued_kg']} kg (~{totals['estimated_meals_rescued']} meals)")
    print(f"Spoiled to Biogas   : {totals['spoiled_to_biogas_kg']} kg -> {biogas['biogas_m3']} m3 biogas ({biogas['energy_kwh']} kWh)")
    print(f"Zero-Waste Diversion: {totals['zero_waste_diversion_pct']}%")
    print("\nPer-Outlet Breakdown:")
    for outlet in report["outlets"]:
        print(
            f"  - {outlet['outlet_name']} ({outlet['outlet_type']}): "
            f"{outlet['total_edible_kg']} kg edible ({outlet['estimated_meals_rescued']} meals), "
            f"{outlet['total_spoiled_kg']} kg biogas, "
            f"{outlet['surplus_rate_pct']}% surplus rate"
        )


if __name__ == "__main__":
    main()

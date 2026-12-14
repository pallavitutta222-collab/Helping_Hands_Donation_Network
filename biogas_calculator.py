"""Biogas yield and zero-waste environmental impact calculator.

Models the four-stage anaerobic digestion process described in the
Helping Hands Donation Network SIP report:
1. Input Stage (Slurry Formation): spoiled food waste + water.
2. Digester Stage: airtight anaerobic decomposition.
3. Gas Formation Stage: 50-75% methane (CH4), 25-45% carbon dioxide (CO2), trace gases.
4. Pressure Generation & Slurry Outlet: renewable biogas + organic fertilizer.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json

# Standard empirical conversion factors for food-waste anaerobic digestion
BIOGAS_M3_PER_KG_FOOD_WASTE = 0.12
SLURRY_WATER_RATIO = 1.0  # 1 liter water per 1 kg organic waste
ENERGY_KWH_PER_M3_CH4 = 9.97
COOKING_HOURS_PER_M3_BIOGAS = 2.2
ORGANIC_FERTILIZER_YIELD_RATIO = 0.28  # ~28% solid-rich digested slurry output
LANDFILL_CO2E_KG_AVOIDED_PER_KG_WASTE = 1.9


@dataclass(frozen=True)
class BiogasSimulationResult:
    """Structured output for a spoiled food anaerobic digestion batch."""

    waste_kg: float
    water_liters: float
    slurry_total_liters: float
    biogas_m3: float
    methane_pct: float
    co2_pct: float
    trace_gas_pct: float
    methane_m3: float
    co2_m3: float
    energy_kwh: float
    cooking_hours: float
    organic_fertilizer_kg: float
    landfill_co2e_avoided_kg: float


def simulate_anaerobic_digestion(
    waste_kg: float,
    methane_pct: float = 62.0,
) -> BiogasSimulationResult:
    """Compute biogas, methane, energy, and fertilizer yields for spoiled food.

    Args:
        waste_kg: Mass of spoiled/non-edible organic food waste in kilograms.
        methane_pct: Target methane percentage in biogas (report range: 50-75%).

    Raises:
        ValueError: If waste_kg is negative or methane_pct is outside [50, 75].
    """
    if waste_kg < 0:
        raise ValueError("waste_kg must be non-negative.")
    if not 50.0 <= methane_pct <= 75.0:
        raise ValueError("methane_pct must stay within the report range of 50% to 75%.")

    water_liters = round(waste_kg * SLURRY_WATER_RATIO, 2)
    slurry_total_liters = round(waste_kg + water_liters, 2)
    biogas_m3 = round(waste_kg * BIOGAS_M3_PER_KG_FOOD_WASTE, 3)

    # Keep CO2 within 25-45% and trace gases >= 2% while summing to 100%
    co2_pct = round(min(45.0, max(25.0, 97.0 - methane_pct)), 1)
    trace_gas_pct = round(100.0 - methane_pct - co2_pct, 1)

    methane_m3 = round(biogas_m3 * (methane_pct / 100.0), 3)
    co2_m3 = round(biogas_m3 * (co2_pct / 100.0), 3)
    energy_kwh = round(methane_m3 * ENERGY_KWH_PER_M3_CH4, 2)
    cooking_hours = round(biogas_m3 * COOKING_HOURS_PER_M3_BIOGAS, 2)
    organic_fertilizer_kg = round(waste_kg * ORGANIC_FERTILIZER_YIELD_RATIO, 2)
    landfill_co2e_avoided_kg = round(
        waste_kg * LANDFILL_CO2E_KG_AVOIDED_PER_KG_WASTE, 2
    )

    return BiogasSimulationResult(
        waste_kg=round(waste_kg, 2),
        water_liters=water_liters,
        slurry_total_liters=slurry_total_liters,
        biogas_m3=biogas_m3,
        methane_pct=round(methane_pct, 1),
        co2_pct=co2_pct,
        trace_gas_pct=trace_gas_pct,
        methane_m3=methane_m3,
        co2_m3=co2_m3,
        energy_kwh=energy_kwh,
        cooking_hours=cooking_hours,
        organic_fertilizer_kg=organic_fertilizer_kg,
        landfill_co2e_avoided_kg=landfill_co2e_avoided_kg,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Simulate anaerobic digestion yield for spoiled food waste."
    )
    parser.add_argument(
        "--waste-kg",
        type=float,
        required=True,
        help="Spoiled/non-edible food waste mass in kg.",
    )
    parser.add_argument(
        "--methane-pct",
        type=float,
        default=62.0,
        help="Methane share in biogas (50-75%%, default: 62).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON output.",
    )
    args = parser.parse_args()

    result = simulate_anaerobic_digestion(
        waste_kg=args.waste_kg,
        methane_pct=args.methane_pct,
    )
    if args.json:
        print(json.dumps(asdict(result), indent=2))
        return

    print("=== Helping Hands Biogas Plant Simulation ===")
    print(f"1. Input Slurry     : {result.waste_kg} kg waste + {result.water_liters} L water = {result.slurry_total_liters} L slurry")
    print(f"2. Gas Output       : {result.biogas_m3} m3 biogas ({result.methane_pct}% CH4, {result.co2_pct}% CO2, {result.trace_gas_pct}% trace)")
    print(f"3. Methane Yield    : {result.methane_m3} m3 CH4 (~{result.energy_kwh} kWh | {result.cooking_hours} hrs cooking)")
    print(f"4. Outlet Fertilizer: {result.organic_fertilizer_kg} kg nutrient-rich organic manure")
    print(f"5. Climate Impact   : {result.landfill_co2e_avoided_kg} kg CO2e landfill emissions avoided")


if __name__ == "__main__":
    main()

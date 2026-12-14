"""Automated unit and integration tests for Helping Hands Donation Network."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
DATA_DIR = ROOT_DIR / "data"

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from biogas_calculator import simulate_anaerobic_digestion  # noqa: E402
from database import (  # noqa: E402
    create_donation,
    create_food_request,
    fetch_dashboard_snapshot,
    init_db,
    update_request_delivery,
    verify_donation,
)
from food_waste_analyzer import analyze_waste_csv  # noqa: E402
from server import create_server  # noqa: E402


class TestBiogasCalculator(unittest.TestCase):
    def test_simulation_values(self) -> None:
        res = simulate_anaerobic_digestion(waste_kg=100.0, methane_pct=65.0)
        self.assertEqual(res.water_liters, 100.0)
        self.assertEqual(res.slurry_total_liters, 200.0)
        self.assertEqual(res.biogas_m3, 12.0)
        self.assertEqual(res.methane_pct, 65.0)
        self.assertEqual(res.co2_pct, 32.0)
        self.assertEqual(res.trace_gas_pct, 3.0)
        self.assertGreater(res.energy_kwh, 70.0)
        self.assertEqual(res.organic_fertilizer_kg, 28.0)

    def test_validation_guards(self) -> None:
        with self.assertRaises(ValueError):
            simulate_anaerobic_digestion(-5.0)
        with self.assertRaises(ValueError):
            simulate_anaerobic_digestion(10.0, methane_pct=40.0)
        with self.assertRaises(ValueError):
            simulate_anaerobic_digestion(10.0, methane_pct=80.0)


class TestFoodWasteAnalyzer(unittest.TestCase):
    def test_sample_csv_analysis(self) -> None:
        report = analyze_waste_csv(DATA_DIR / "field_research_sample.csv")
        self.assertGreater(report["totals"]["edible_rescued_kg"], 100.0)
        self.assertGreater(report["totals"]["spoiled_to_biogas_kg"], 20.0)
        self.assertEqual(report["totals"]["zero_waste_diversion_pct"], 100.0)
        outlet_names = {o["outlet_name"] for o in report["outlets"]}
        self.assertIn("F3 Family Restaurant", outlet_names)
        self.assertIn("Suhana Dhaba", outlet_names)


class TestDatabaseAndServerAPI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_hh.db"
        init_db(db_path=self.db_path, reset=True)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_spoiled_donation_routes_to_biogas(self) -> None:
        before = len(fetch_dashboard_snapshot(self.db_path)["biogas_batches"])
        created = create_donation(
            {
                "donor_name": "Test Kitchen",
                "food_item": "Spoiled Curry",
                "quantity_kg": 20.0,
                "location": "Kamkole",
                "condition_type": "spoiled",
            },
            db_path=self.db_path,
        )
        self.assertEqual(created["status"], "Diverted to Biogas")
        after = len(fetch_dashboard_snapshot(self.db_path)["biogas_batches"])
        self.assertEqual(after, before + 1)

    def test_edible_workflow_end_to_end(self) -> None:
        donation = create_donation(
            {
                "donor_name": "Suhana Dhaba",
                "food_item": "Fresh Dal & Rice",
                "quantity_kg": 10.0,
                "location": "NH-65",
                "condition_type": "edible",
            },
            db_path=self.db_path,
        )
        req = create_food_request(
            {
                "donation_id": donation["id"],
                "organization_name": "Asha Orphanage",
                "contact_person": "Sita",
                "delivery_address": "Sangareddy",
            },
            db_path=self.db_path,
        )
        updated = update_request_delivery(
            request_id=req["id"],
            delivery_status="Delivered",
            volunteer_id=1,
            db_path=self.db_path,
        )
        self.assertEqual(updated["delivery_status"], "Delivered")
        verified = verify_donation(donation["id"], "NGO Auditor", db_path=self.db_path)
        self.assertEqual(verified["ngo_verified"], 1)

    def test_http_server_endpoints(self) -> None:
        server = create_server(host="127.0.0.1", port=0, db_path=self.db_path)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base_url = f"http://127.0.0.1:{port}"

        try:
            with urllib.request.urlopen(f"{base_url}/") as resp:
                html = resp.read().decode("utf-8")
                self.assertEqual(resp.status, 200)
                self.assertIn("Helping Hands Donation Network", html)

            with urllib.request.urlopen(f"{base_url}/api/health") as resp:
                health = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(health["status"], "ok")

            req = urllib.request.Request(
                f"{base_url}/api/donations",
                data=json.dumps(
                    {
                        "donor_name": "F3 Family Restaurant",
                        "food_item": "Evening Biryani Batch",
                        "quantity_kg": 12.0,
                        "location": "Kamkole",
                        "condition_type": "edible",
                    }
                ).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                self.assertEqual(resp.status, 201)
                created = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(created["status"], "Available")

            with urllib.request.urlopen(f"{base_url}/api/export/ngo-report.csv") as resp:
                csv_text = resp.read().decode("utf-8")
                self.assertIn("Evening Biryani Batch", csv_text)

            bad_req = urllib.request.Request(
                f"{base_url}/api/donations",
                data=b"{}",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(bad_req)
            self.assertEqual(ctx.exception.code, 400)
            ctx.exception.close()
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()

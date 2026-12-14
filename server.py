"""Helping Hands Donation Network - Local Full-Stack Server.

Serves the responsive frontend from ./docs and exposes REST API endpoints
backed by SQLite (via scripts/database.py) using only Python's standard library.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import socket
import sys
from typing import Any
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent
DOCS_DIR = ROOT_DIR / "docs"
SCRIPTS_DIR = ROOT_DIR / "scripts"
DATA_DIR = ROOT_DIR / "data"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from biogas_calculator import simulate_anaerobic_digestion  # noqa: E402
from database import (  # noqa: E402
    DEFAULT_DB_PATH,
    create_donation,
    create_food_request,
    create_support_ticket,
    fetch_dashboard_snapshot,
    init_db,
    register_volunteer,
    update_request_delivery,
    verify_donation,
)
from food_waste_analyzer import analyze_waste_csv  # noqa: E402


class HelpingHandsHandler(SimpleHTTPRequestHandler):
    """HTTP handler combining static web UI serving with JSON API routes."""

    def __init__(
        self,
        *args: Any,
        db_path: Path = DEFAULT_DB_PATH,
        **kwargs: Any,
    ) -> None:
        self.db_path = db_path
        super().__init__(*args, directory=str(DOCS_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json({"status": "ok", "service": "Helping Hands Donation Network"})
            return

        if path == "/api/dashboard":
            self._send_json(fetch_dashboard_snapshot(self.db_path))
            return

        if path == "/api/analytics/field-research":
            csv_file = DATA_DIR / "field_research_sample.csv"
            self._send_json(analyze_waste_csv(csv_file))
            return

        if path == "/api/biogas/simulate":
            qs = parse_qs(parsed.query)
            try:
                waste_kg = float(qs.get("waste_kg", ["25"])[0])
                methane_pct = float(qs.get("methane_pct", ["62"])[0])
                sim = simulate_anaerobic_digestion(waste_kg=waste_kg, methane_pct=methane_pct)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                return
            self._send_json(asdict(sim))
            return

        if path == "/api/export/ngo-report.csv":
            snapshot = fetch_dashboard_snapshot(self.db_path)
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(
                [
                    "Donation ID",
                    "Donor",
                    "Donor Type",
                    "Food Item",
                    "Quantity (kg)",
                    "Servings",
                    "Condition",
                    "Status",
                    "NGO Verified",
                    "Verified By",
                    "Location",
                    "Created At",
                ]
            )
            for item in snapshot["donations"]:
                writer.writerow(
                    [
                        item["id"],
                        item["donor_name"],
                        item["donor_type"],
                        item["food_item"],
                        item["quantity_kg"],
                        item["servings"],
                        item["condition_type"],
                        item["status"],
                        "Yes" if item["ngo_verified"] else "Pending",
                        item["verified_by"],
                        item["location"],
                        item["created_at"],
                    ]
                )
            body = buf.getvalue().encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="ngo_monitoring_report.csv"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        payload = self._read_json_body()
        if payload is None:
            return

        try:
            if path == "/api/donations":
                self._require_fields(payload, ["donor_name", "food_item", "quantity_kg", "location", "condition_type"])
                created = create_donation(payload, db_path=self.db_path)
                self._send_json(created, status=HTTPStatus.CREATED)
                return

            if path == "/api/requests":
                self._require_fields(payload, ["donation_id", "organization_name", "contact_person", "delivery_address"])
                created = create_food_request(payload, db_path=self.db_path)
                self._send_json(created, status=HTTPStatus.CREATED)
                return

            if path == "/api/volunteers":
                self._require_fields(payload, ["name", "phone", "zone"])
                created = register_volunteer(payload, db_path=self.db_path)
                self._send_json(created, status=HTTPStatus.CREATED)
                return

            if path == "/api/support":
                self._require_fields(payload, ["name", "email", "subject", "message"])
                created = create_support_ticket(payload, db_path=self.db_path)
                self._send_json(created, status=HTTPStatus.CREATED)
                return

            if path == "/api/admin/reset":
                init_db(db_path=self.db_path, reset=True)
                self._send_json(fetch_dashboard_snapshot(self.db_path))
                return

        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"error": "Endpoint not found"}, status=HTTPStatus.NOT_FOUND)

    def do_PATCH(self) -> None:
        path = urlparse(self.path).path
        payload = self._read_json_body()
        if payload is None:
            return

        parts = [p for p in path.split("/") if p]
        try:
            # PATCH /api/requests/<id>/delivery
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "requests" and parts[3] == "delivery":
                request_id = int(parts[2])
                self._require_fields(payload, ["delivery_status"])
                volunteer_id = int(payload["volunteer_id"]) if payload.get("volunteer_id") else None
                updated = update_request_delivery(
                    request_id=request_id,
                    delivery_status=payload["delivery_status"],
                    volunteer_id=volunteer_id,
                    db_path=self.db_path,
                )
                self._send_json(updated)
                return

            # PATCH /api/donations/<id>/verify
            if len(parts) == 4 and parts[0] == "api" and parts[1] == "donations" and parts[3] == "verify":
                donation_id = int(parts[2])
                updated = verify_donation(
                    donation_id=donation_id,
                    verified_by=str(payload.get("verified_by", "NGO Monitor")),
                    db_path=self.db_path,
                )
                self._send_json(updated)
                return
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"error": "Endpoint not found"}, status=HTTPStatus.NOT_FOUND)

    def _read_json_body(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object.")
            return data
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": f"Invalid JSON payload: {exc}"}, status=HTTPStatus.BAD_REQUEST)
            return None

    @staticmethod
    def _require_fields(payload: dict[str, Any], required: list[str]) -> None:
        missing = [f for f in required if payload.get(f) in (None, "")]
        if missing:
            raise ValueError(f"Missing required field(s): {', '.join(missing)}")

    def _send_json(self, data: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress noisy static asset logs during automated testing; keep server clean
        pass


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: Path = DEFAULT_DB_PATH,
) -> ThreadingHTTPServer:
    init_db(db_path=db_path, reset=False)
    handler_factory = partial(HelpingHandsHandler, db_path=db_path)
    return ThreadingHTTPServer((host, port), handler_factory)


def _detect_lan_ip() -> str | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return None


def main() -> None:
    env_port = os.environ.get("PORT")
    default_port = int(env_port) if env_port else 8000
    default_host = os.environ.get("HOST") or ("0.0.0.0" if env_port else "127.0.0.1")

    parser = argparse.ArgumentParser(
        description="Run the Helping Hands Donation Network web server."
    )
    parser.add_argument("--host", default=default_host, help="Host interface to bind.")
    parser.add_argument("--port", type=int, default=default_port, help="Port number (default: 8000 or $PORT).")
    parser.add_argument("--lan", action="store_true", help="Bind to 0.0.0.0 so devices on your Wi-Fi/LAN can access it.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="SQLite DB path.")
    args = parser.parse_args()

    bind_host = "0.0.0.0" if args.lan else args.host
    server = create_server(host=bind_host, port=args.port, db_path=args.db)
    print(f"Helping Hands Donation Network running at http://127.0.0.1:{args.port}", flush=True)
    if bind_host == "0.0.0.0":
        lan_ip = _detect_lan_ip()
        if lan_ip:
            print(f"LAN / Wi-Fi access: http://{lan_ip}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    main()

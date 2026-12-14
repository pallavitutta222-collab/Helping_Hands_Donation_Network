"""SQLite database layer for Helping Hands Donation Network.

Stores and manages all entities specified in the SIP report:
- Food donations (donors, food type, quantity, prep/expiry time, location, edible/spoiled)
- NGO / Orphanage / Old-Age Home food requests & delivery tracking
- Volunteer & delivery partner records
- NGO monitoring & verification reports
- Waste management & biogas plant records
- Contact & support tickets
"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Any, Iterator

from biogas_calculator import simulate_anaerobic_digestion

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "helping_hands.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS volunteers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    partner_network TEXT NOT NULL DEFAULT 'Community Volunteer',
    zone TEXT NOT NULL,
    availability TEXT NOT NULL DEFAULT 'Available',
    deliveries_completed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_name TEXT NOT NULL,
    donor_type TEXT NOT NULL,
    food_item TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity_kg REAL NOT NULL,
    servings INTEGER NOT NULL,
    prepared_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    location TEXT NOT NULL,
    condition_type TEXT NOT NULL CHECK(condition_type IN ('edible', 'spoiled')),
    status TEXT NOT NULL DEFAULT 'Available',
    ngo_verified INTEGER NOT NULL DEFAULT 0,
    verified_by TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS food_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER NOT NULL,
    organization_name TEXT NOT NULL,
    organization_type TEXT NOT NULL,
    requested_servings INTEGER NOT NULL,
    contact_person TEXT NOT NULL,
    delivery_address TEXT NOT NULL,
    volunteer_id INTEGER,
    delivery_status TEXT NOT NULL DEFAULT 'Requested',
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (donation_id) REFERENCES donations(id),
    FOREIGN KEY (volunteer_id) REFERENCES volunteers(id)
);

CREATE TABLE IF NOT EXISTS biogas_batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL,
    donation_id INTEGER,
    waste_kg REAL NOT NULL,
    water_liters REAL NOT NULL,
    methane_pct REAL NOT NULL,
    biogas_m3 REAL NOT NULL,
    methane_m3 REAL NOT NULL,
    energy_kwh REAL NOT NULL,
    organic_fertilizer_kg REAL NOT NULL,
    plant_name TEXT NOT NULL,
    stage TEXT NOT NULL DEFAULT 'Gas Formation',
    recorded_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS support_tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    role TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TEXT NOT NULL
);
"""


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


@contextmanager
def get_connection(db_path: str | Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: str | Path = DEFAULT_DB_PATH, reset: bool = False) -> None:
    """Create tables and seed initial realistic records if empty or reset=True."""
    with get_connection(db_path) as conn:
        if reset:
            conn.executescript(
                """
                DROP TABLE IF EXISTS food_requests;
                DROP TABLE IF EXISTS biogas_batches;
                DROP TABLE IF EXISTS donations;
                DROP TABLE IF EXISTS volunteers;
                DROP TABLE IF EXISTS support_tickets;
                """
            )
        conn.executescript(SCHEMA_SQL)
        existing = conn.execute("SELECT COUNT(*) FROM donations").fetchone()[0]
        if existing == 0 or reset:
            _seed_data(conn)
        conn.commit()


def _seed_data(conn: sqlite3.Connection) -> None:
    now = utc_now_iso()

    volunteers = [
        ("Aarav Sharma", "+91-9876543210", "Two-Wheeler", "Community Volunteer", "Kamkole & Sadashivpet", "Available", 14, now),
        ("Kiran Reddy", "+91-9848011223", "Delivery Van", "Zomato Feeding Partner", "Patancheru Corridor", "On Route", 29, now),
        ("Sneha Nair", "+91-9123456780", "Scooter", "Swiggy Rescue Link", "Sangareddy Zone", "Available", 19, now),
        ("Vikram Patel", "+91-9988776655", "Cargo E-Bike", "Community Volunteer", "Woxsen Campus & F3 Hub", "Available", 11, now),
    ]
    conn.executemany(
        """
        INSERT INTO volunteers (name, phone, vehicle_type, partner_network, zone, availability, deliveries_completed, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        volunteers,
    )

    donations = [
        ("F3 Family Restaurant", "Restaurant", "Steamed Rice, Dal Fry & Paneer Curry", "Prepared Meals", 18.5, 42, "14:00", "21:30", "NH-65 Near Kamkole", "edible", "Available", 1, "Hope Children's Orphanage Audit", now),
        ("Suhana Dhaba", "Dhaba", "Tandoori Roti, Veg Handi & Mixed Rice", "Prepared Meals", 14.0, 32, "15:30", "22:00", "Suhana Highway Junction", "edible", "Assigned", 1, "Seva NGO Verification", now),
        ("Kamkole Highway Hotel", "Hotel", "South Indian Breakfast Pack (Idli & Vada)", "Prepared Meals", 11.0, 28, "09:00", "13:30", "Kamkole Main Road", "edible", "Delivered", 1, "Aashray Old-Age Home", now),
        ("Campus Banquet Hall", "Event Organizer", "Veg Biryani & Sweet Pongal Trays", "Event Surplus", 26.0, 60, "13:00", "20:00", "Woxsen University Gate 2", "edible", "Available", 1, "Seva NGO Verification", now),
        ("F3 Family Restaurant", "Restaurant", "Expired Vegetable Peelings & Leftover Gravy", "Organic Kitchen Waste", 15.0, 0, "Yesterday", "Non-Edible", "NH-65 Near Kamkole", "spoiled", "Diverted to Biogas", 1, "EcoEnergy Biogas Unit", now),
        ("Suhana Dhaba", "Dhaba", "Spoiled Dough & Overripe Produce", "Organic Kitchen Waste", 12.5, 0, "Yesterday", "Non-Edible", "Suhana Highway Junction", "spoiled", "Diverted to Biogas", 1, "EcoEnergy Biogas Unit", now),
    ]
    conn.executemany(
        """
        INSERT INTO donations (
            donor_name, donor_type, food_item, category, quantity_kg, servings,
            prepared_at, expires_at, location, condition_type, status,
            ngo_verified, verified_by, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        donations,
    )

    requests_data = [
        (2, "Shanti Niketan Old-Age Home", "Old-Age Home", 32, "Meera Devi", "Sadashivpet Ward 4", 2, "In Transit", "Hot containers ready for dinner", now, now),
        (3, "Hope Children's Orphanage", "Orphanage", 28, "Ramesh Babu", "Sangareddy Town", 1, "Delivered", "Verified and distributed on time", now, now),
    ]
    conn.executemany(
        """
        INSERT INTO food_requests (
            donation_id, organization_name, organization_type, requested_servings,
            contact_person, delivery_address, volunteer_id, delivery_status, notes,
            created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        requests_data,
    )

    for source_name, donation_id, waste_kg, plant_name, stage in [
        ("F3 Family Restaurant", 5, 15.0, "Kamkole Community Biogas Plant", "Gas Formation"),
        ("Suhana Dhaba", 6, 12.5, "Sangareddy Bio-Energy Digester", "Slurry Outlet"),
        ("Green Valley Mess", None, 22.0, "Kamkole Community Biogas Plant", "Digester Decomposition"),
    ]:
        sim = simulate_anaerobic_digestion(waste_kg)
        conn.execute(
            """
            INSERT INTO biogas_batches (
                source_name, donation_id, waste_kg, water_liters, methane_pct,
                biogas_m3, methane_m3, energy_kwh, organic_fertilizer_kg,
                plant_name, stage, recorded_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                source_name,
                donation_id,
                sim.waste_kg,
                sim.water_liters,
                sim.methane_pct,
                sim.biogas_m3,
                sim.methane_m3,
                sim.energy_kwh,
                sim.organic_fertilizer_kg,
                plant_name,
                stage,
                now,
            ),
        )

    conn.execute(
        """
        INSERT INTO support_tickets (name, email, role, subject, message, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Ananya Rao",
            "ananya@sevango.org",
            "NGO Coordinator",
            "Weekend Banquet Pickup Coordination",
            "Requesting two additional volunteers for Saturday evening surplus pickups near Sadashivpet.",
            "Reviewed",
            now,
        ),
    )


def fetch_dashboard_snapshot(db_path: str | Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Return full platform state and computed impact metrics."""
    with get_connection(db_path) as conn:
        donations = [dict(r) for r in conn.execute("SELECT * FROM donations ORDER BY id DESC")]
        requests_list = [
            dict(r)
            for r in conn.execute(
                """
                SELECT fr.*, d.donor_name, d.food_item, d.quantity_kg, d.location,
                       v.name AS volunteer_name, v.partner_network
                FROM food_requests fr
                JOIN donations d ON fr.donation_id = d.id
                LEFT JOIN volunteers v ON fr.volunteer_id = v.id
                ORDER BY fr.id DESC
                """
            )
        ]
        volunteers = [dict(r) for r in conn.execute("SELECT * FROM volunteers ORDER BY id DESC")]
        biogas_batches = [dict(r) for r in conn.execute("SELECT * FROM biogas_batches ORDER BY id DESC")]
        tickets = [dict(r) for r in conn.execute("SELECT * FROM support_tickets ORDER BY id DESC")]

    edible_donations = [d for d in donations if d["condition_type"] == "edible"]
    active_listings = sum(1 for d in edible_donations if d["status"] == "Available")
    delivered_count = sum(1 for d in edible_donations if d["status"] == "Delivered")
    meals_rescued = sum(d["servings"] for d in edible_donations if d["status"] in ("Assigned", "In Transit", "Delivered"))
    edible_kg_total = round(sum(d["quantity_kg"] for d in edible_donations), 2)

    spoiled_kg_total = round(sum(b["waste_kg"] for b in biogas_batches), 2)
    biogas_m3_total = round(sum(b["biogas_m3"] for b in biogas_batches), 3)
    energy_kwh_total = round(sum(b["energy_kwh"] for b in biogas_batches), 2)
    fertilizer_kg_total = round(sum(b["organic_fertilizer_kg"] for b in biogas_batches), 2)

    return {
        "stats": {
            "total_donations": len(donations),
            "active_edible_listings": active_listings,
            "delivered_donations": delivered_count,
            "meals_rescued": meals_rescued,
            "edible_kg_total": edible_kg_total,
            "spoiled_kg_diverted": spoiled_kg_total,
            "biogas_m3_generated": biogas_m3_total,
            "energy_kwh_generated": energy_kwh_total,
            "organic_fertilizer_kg": fertilizer_kg_total,
            "active_volunteers": len(volunteers),
        },
        "donations": donations,
        "requests": requests_list,
        "volunteers": volunteers,
        "biogas_batches": biogas_batches,
        "support_tickets": tickets,
    }


def create_donation(
    payload: dict[str, Any],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Insert a new edible or spoiled food record; route spoiled food to biogas."""
    condition = payload["condition_type"].strip().lower()
    if condition not in ("edible", "spoiled"):
        raise ValueError("condition_type must be 'edible' or 'spoiled'.")

    qty = float(payload["quantity_kg"])
    if qty <= 0:
        raise ValueError("quantity_kg must be greater than 0.")

    servings = int(payload.get("servings") or (round(qty / 0.45) if condition == "edible" else 0))
    status = "Available" if condition == "edible" else "Diverted to Biogas"
    now = utc_now_iso()

    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO donations (
                donor_name, donor_type, food_item, category, quantity_kg, servings,
                prepared_at, expires_at, location, condition_type, status,
                ngo_verified, verified_by, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, '', ?)
            """,
            (
                payload["donor_name"].strip(),
                payload.get("donor_type", "Restaurant").strip(),
                payload["food_item"].strip(),
                payload.get("category", "Prepared Meals").strip(),
                qty,
                servings,
                payload.get("prepared_at", "Just now").strip(),
                payload.get("expires_at", "6 hours").strip() if condition == "edible" else "Non-Edible",
                payload["location"].strip(),
                condition,
                status,
                now,
            ),
        )
        donation_id = cur.lastrowid

        if condition == "spoiled":
            sim = simulate_anaerobic_digestion(qty)
            conn.execute(
                """
                INSERT INTO biogas_batches (
                    source_name, donation_id, waste_kg, water_liters, methane_pct,
                    biogas_m3, methane_m3, energy_kwh, organic_fertilizer_kg,
                    plant_name, stage, recorded_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["donor_name"].strip(),
                    donation_id,
                    sim.waste_kg,
                    sim.water_liters,
                    sim.methane_pct,
                    sim.biogas_m3,
                    sim.methane_m3,
                    sim.energy_kwh,
                    sim.organic_fertilizer_kg,
                    payload.get("plant_name", "Kamkole Community Biogas Plant").strip(),
                    "Input Slurry Formation",
                    now,
                ),
            )
        conn.commit()
        row = conn.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
    return dict(row)


def create_food_request(
    payload: dict[str, Any],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Create a receiver request for an available edible donation."""
    donation_id = int(payload["donation_id"])
    now = utc_now_iso()

    with get_connection(db_path) as conn:
        donation = conn.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
        if donation is None:
            raise ValueError("Donation not found.")
        if donation["condition_type"] != "edible":
            raise ValueError("Only edible donations can be requested by receivers.")
        if donation["status"] not in ("Available", "Requested"):
            raise ValueError(f"Donation is already '{donation['status']}'.")

        cur = conn.execute(
            """
            INSERT INTO food_requests (
                donation_id, organization_name, organization_type, requested_servings,
                contact_person, delivery_address, volunteer_id, delivery_status, notes,
                created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, NULL, 'Requested', ?, ?, ?)
            """,
            (
                donation_id,
                payload["organization_name"].strip(),
                payload.get("organization_type", "NGO").strip(),
                int(payload.get("requested_servings") or donation["servings"]),
                payload["contact_person"].strip(),
                payload["delivery_address"].strip(),
                payload.get("notes", "").strip(),
                now,
                now,
            ),
        )
        conn.execute(
            "UPDATE donations SET status = 'Requested' WHERE id = ?",
            (donation_id,),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM food_requests WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def update_request_delivery(
    request_id: int,
    delivery_status: str,
    volunteer_id: int | None = None,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Assign a volunteer/partner and advance delivery status."""
    allowed = {"Requested", "Assigned", "In Transit", "Delivered"}
    if delivery_status not in allowed:
        raise ValueError(f"delivery_status must be one of {sorted(allowed)}.")
    now = utc_now_iso()

    with get_connection(db_path) as conn:
        req = conn.execute("SELECT * FROM food_requests WHERE id = ?", (request_id,)).fetchone()
        if req is None:
            raise ValueError("Food request not found.")

        chosen_volunteer = volunteer_id if volunteer_id is not None else req["volunteer_id"]
        conn.execute(
            """
            UPDATE food_requests
            SET delivery_status = ?, volunteer_id = ?, updated_at = ?
            WHERE id = ?
            """,
            (delivery_status, chosen_volunteer, now, request_id),
        )
        conn.execute(
            "UPDATE donations SET status = ? WHERE id = ?",
            (delivery_status, req["donation_id"]),
        )
        if delivery_status == "Delivered" and chosen_volunteer is not None:
            conn.execute(
                "UPDATE volunteers SET deliveries_completed = deliveries_completed + 1 WHERE id = ?",
                (chosen_volunteer,),
            )
        conn.commit()
        updated = conn.execute("SELECT * FROM food_requests WHERE id = ?", (request_id,)).fetchone()
    return dict(updated)


def verify_donation(
    donation_id: int,
    verified_by: str,
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Mark a donation as verified by an NGO monitor."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
        if row is None:
            raise ValueError("Donation not found.")
        conn.execute(
            "UPDATE donations SET ngo_verified = 1, verified_by = ? WHERE id = ?",
            (verified_by.strip() or "NGO Monitor", donation_id),
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM donations WHERE id = ?", (donation_id,)).fetchone()
    return dict(updated)


def register_volunteer(
    payload: dict[str, Any],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Register a delivery volunteer or Zomato/Swiggy partner link."""
    now = utc_now_iso()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO volunteers (name, phone, vehicle_type, partner_network, zone, availability, deliveries_completed, created_at)
            VALUES (?, ?, ?, ?, ?, 'Available', 0, ?)
            """,
            (
                payload["name"].strip(),
                payload["phone"].strip(),
                payload.get("vehicle_type", "Two-Wheeler").strip(),
                payload.get("partner_network", "Community Volunteer").strip(),
                payload["zone"].strip(),
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM volunteers WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def create_support_ticket(
    payload: dict[str, Any],
    db_path: str | Path = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Save a contact/support message or complaint."""
    now = utc_now_iso()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO support_tickets (name, email, role, subject, message, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'Open', ?)
            """,
            (
                payload["name"].strip(),
                payload["email"].strip(),
                payload.get("role", "Community Member").strip(),
                payload["subject"].strip(),
                payload["message"].strip(),
                now,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM support_tickets WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)

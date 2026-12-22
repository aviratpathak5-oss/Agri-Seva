import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Any

DB_PATH = os.path.join("data", "plantguard.db")

CROP_ALIASES = {
    "cotton": ["cotton", "kapas", "कपास"],
    "tomato": ["tomato", "tamatar", "टमाटर"],
    "wheat": ["wheat", "gehu", "gehun", "गेहूं", "गेहूँ"],
    "rice": ["rice", "paddy", "dhan", "chawal", "धान", "चावल"],
    "maize": ["maize", "corn", "makka", "मक्का"],
    "soybean": ["soybean", "soya", "सोयाबीन"],
    "chickpea": ["chickpea", "chana", "gram", "चना"],
    "mustard": ["mustard", "sarson", "सरसों"],
    "groundnut": ["groundnut", "peanut", "moongfali", "मूंगफली"],
    "onion": ["onion", "pyaz", "प्याज"],
    "potato": ["potato", "aloo", "आलू"],
    "sugarcane": ["sugarcane", "ganna", "गन्ना"],
    "chili": ["chili", "chilli", "mirch", "mirchi", "मिर्च"],
}


def normalize_crop_key(crop_name: str) -> str:
    c = (crop_name or "").strip().lower()
    for key, aliases in CROP_ALIASES.items():
        if any(a in c for a in aliases):
            return key
    return c


def _get_conn() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = _get_conn()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS marketplace_listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK(role IN ('farmer', 'vendor')),
                party_name TEXT NOT NULL,
                crop_name TEXT NOT NULL,
                crop_key TEXT NOT NULL,
                quantity TEXT NOT NULL,
                price TEXT NOT NULL,
                quality_or_terms TEXT DEFAULT '',
                location TEXT NOT NULL,
                phone TEXT NOT NULL,
                notes TEXT DEFAULT '',
                interest_count INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        cur = conn.execute("SELECT COUNT(*) as cnt FROM marketplace_listings")
        if cur.fetchone()["cnt"] == 0:
            seed_rows = [
                (
                    "farmer",
                    "Ramesh Patel",
                    "Cotton (कपास)",
                    "cotton",
                    "45 Quintals",
                    "₹7,200 / Quintal",
                    "Grade A, Low Moisture",
                    "Nagpur, Maharashtra",
                    "+91 98230 11223",
                    "Freshly harvested BT Cotton, ready for pickup from farm.",
                    3,
                    "2026-12-10 09:30",
                ),
                (
                    "farmer",
                    "Sunita Devi",
                    "Tomato (टमाटर)",
                    "tomato",
                    "18 Quintals",
                    "₹1,850 / Quintal",
                    "Organic / Farm Fresh",
                    "Indore, Madhya Pradesh",
                    "+91 97550 44556",
                    "Hybrid red tomatoes packed in crates; daily harvest available.",
                    5,
                    "2026-12-11 14:15",
                ),
                (
                    "farmer",
                    "Harpreet Singh",
                    "Wheat (गेहूँ)",
                    "wheat",
                    "80 Quintals",
                    "₹2,450 / Quintal",
                    "Sharbati Grade A",
                    "Ludhiana, Punjab",
                    "+91 98140 77889",
                    "Cleaned and bagged wheat stored in dry warehouse.",
                    2,
                    "2026-12-12 11:00",
                ),
                (
                    "vendor",
                    "KisanFresh Agro Mart",
                    "Tomato (टमाटर)",
                    "tomato",
                    "25 Quintals / Week",
                    "₹1,900 – ₹2,200 / Quintal",
                    "Direct Farm Pickup, Same-Day UPI",
                    "Indore / Ujjain Belt, MP",
                    "+91 99811 22334",
                    "Urgent requirement for retail supermarket chain.",
                    4,
                    "2026-12-12 16:40",
                ),
                (
                    "vendor",
                    "Vardhman Cotton Mills",
                    "Cotton (कपास)",
                    "cotton",
                    "100 Quintals",
                    "₹7,100 – ₹7,500 / Quintal",
                    "Moisture < 10%, Weighing at Gate",
                    "Wardha / Nagpur, MH",
                    "+91 94220 99881",
                    "Looking for direct farmer lots; instant bank transfer.",
                    6,
                    "2026-12-13 10:05",
                ),
                (
                    "vendor",
                    "Annapurna Flour & Foods",
                    "Wheat (गेहूँ)",
                    "wheat",
                    "150 Quintals",
                    "₹2,400 – ₹2,600 / Quintal",
                    "Clean Grain, Moisture < 12%",
                    "Karnal / Ludhiana",
                    "+91 98960 55443",
                    "Bulk procurement open for Rabi & stored stocks.",
                    1,
                    "2026-12-13 12:20",
                ),
            ]
            conn.executemany(
                """
                INSERT INTO marketplace_listings
                (role, party_name, crop_name, crop_key, quantity, price, quality_or_terms, location, phone, notes, interest_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seed_rows,
            )
        conn.commit()
    finally:
        conn.close()


def list_marketplace(role: str = "all", query: str = "") -> Dict[str, Any]:
    init_db()
    conn = _get_conn()
    try:
        rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM marketplace_listings ORDER BY id DESC"
            ).fetchall()
        ]
    finally:
        conn.close()

    farmer_keys = {r["crop_key"] for r in rows if r["role"] == "farmer"}
    vendor_keys = {r["crop_key"] for r in rows if r["role"] == "vendor"}
    matched_keys = farmer_keys & vendor_keys

    for r in rows:
        r["has_match"] = r["crop_key"] in matched_keys

    filtered = rows
    if role in ("farmer", "vendor"):
        filtered = [r for r in filtered if r["role"] == role]
    if query:
        q = query.strip().lower()
        filtered = [
            r
            for r in filtered
            if q in r["crop_name"].lower()
            or q in r["party_name"].lower()
            or q in r["location"].lower()
            or q in r["notes"].lower()
            or q in r["crop_key"].lower()
        ]

    return {
        "listings": filtered,
        "summary": {
            "total": len(rows),
            "farmers": sum(1 for r in rows if r["role"] == "farmer"),
            "vendors": sum(1 for r in rows if r["role"] == "vendor"),
            "matched_crops": sorted(list(matched_keys)),
        },
    }


def add_listing(payload: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    role = payload.get("role", "farmer")
    if role not in ("farmer", "vendor"):
        raise ValueError("Role must be 'farmer' or 'vendor'")

    party_name = (payload.get("party_name") or "").strip()
    crop_name = (payload.get("crop_name") or "").strip()
    quantity = (payload.get("quantity") or "").strip()
    price = (payload.get("price") or "").strip()
    location = (payload.get("location") or "").strip()
    phone = (payload.get("phone") or "").strip()
    quality_or_terms = (payload.get("quality_or_terms") or "").strip()
    notes = (payload.get("notes") or "").strip()

    if not all([party_name, crop_name, quantity, price, location, phone]):
        raise ValueError("Please fill all required fields")

    crop_key = normalize_crop_key(crop_name)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = _get_conn()
    try:
        cur = conn.execute(
            """
            INSERT INTO marketplace_listings
            (role, party_name, crop_name, crop_key, quantity, price, quality_or_terms, location, phone, notes, interest_count, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                role,
                party_name,
                crop_name,
                crop_key,
                quantity,
                price,
                quality_or_terms,
                location,
                phone,
                notes,
                created_at,
            ),
        )
        conn.commit()
        new_id = cur.lastrowid
        row = dict(
            conn.execute(
                "SELECT * FROM marketplace_listings WHERE id = ?", (new_id,)
            ).fetchone()
        )
        return row
    finally:
        conn.close()


def increment_interest(listing_id: int) -> int:
    init_db()
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE marketplace_listings SET interest_count = interest_count + 1 WHERE id = ?",
            (listing_id,),
        )
        conn.commit()
        row = conn.execute(
            "SELECT interest_count FROM marketplace_listings WHERE id = ?",
            (listing_id,),
        ).fetchone()
        return int(row["interest_count"]) if row else 0
    finally:
        conn.close()


def delete_listing(listing_id: int) -> bool:
    init_db()
    conn = _get_conn()
    try:
        cur = conn.execute(
            "DELETE FROM marketplace_listings WHERE id = ?", (listing_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()

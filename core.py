import ast
import base64
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import sqlite3
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs

from billing_utils import (
    amount_words,
    build_upi_uri,
    dmy_month_key,
    format_staff_display_name,
    generate_upi_qr_png_bytes,
    normalize_date_dmy,
    normalize_phone,
    resolve_upi_qr_png_bytes,
)
from text_autocorrect import (
    autocorrect_address,
    autocorrect_person_or_company,
    autocorrect_product_name,
    autocorrect_text,
    find_best_inventory_match,
)

DEFAULT_ADMIN_USER = "saiinfotech"
DEFAULT_ADMIN_HASH = "pbkdf2_sha256$200000$sai2026authsalt9f3a$ee93eee119ca4aece1ebea6f23bd862e30a368ede24435adfb93fb6d21f6bdbc"

COMPANY = {
    "business_name": "SAI INFOTECH",
    "name": "SAI INFOTECH",
    "address": "TC 71/2902, Sree Chithra Road, Vivekananda St, Aryasala, Thiruvananthapuram, Kerala - 695036",
    "phone": "9496056605",
    "email": "",
    "gstin": "32GDEPR4446G1ZH",
    "invoice_prefix": "INV-2026-",
    "quotation_prefix": "QTN-2026-",
    "default_gst_rate": 18.0,
    "gst_rate": 18.0,
    "terms_and_conditions": "Goods once sold will not be taken back.\nWarranty as per manufacturer terms.",
    "bank_details_enabled": False,
    "bank_name": "",
    "account_number": "",
    "ifsc_code": "",
    "branch": "",
    "upi_enabled": False,
    "upi_id": "",
    "upi_name": "SAI INFOTECH",
    "upi_qr_base64": "",
    "logo_base64": "",
}

BASE_DIR = Path(__file__).resolve().parent


def _load_dotenv_files():
    """Load .env.local then .env from server/, api/, or parent without overriding real environment variables."""
    for sdir in (BASE_DIR, BASE_DIR / "api", BASE_DIR.parent):
        for fname in (".env.local", ".env"):
            fpath = sdir / fname
            if not fpath.is_file():
                continue
            try:
                for raw_line in fpath.read_text(encoding="utf-8").splitlines():
                    line = raw_line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip()
                    if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                        v = v[1:-1]
                    if k and k not in os.environ:
                        os.environ[k] = v
            except Exception:
                pass


_load_dotenv_files()


def _detect_pg_driver():
    try:
        import psycopg2  # type: ignore  # noqa: F401
        return "psycopg2"
    except ImportError:
        pass
    try:
        import psycopg  # type: ignore  # noqa: F401
        return "psycopg3"
    except ImportError:
        return None


_PG_DRIVER = _detect_pg_driver()


def get_database_url(direct: bool = False) -> str:
    """Return pooled DATABASE_URL for app traffic, or direct DATABASE_URL_UNPOOLED for DDL/migrations."""
    if direct:
        return (os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL") or "").strip()
    return (os.getenv("DATABASE_URL") or os.getenv("DATABASE_URL_UNPOOLED") or "").strip()


def get_api_key() -> str:
    return (os.getenv("API_KEY") or "").strip()


def _token_secret() -> bytes:
    seed = (
        os.getenv("AUTH_SECRET")
        or os.getenv("API_KEY")
        or get_database_url(direct=False)
        or "sai-infotech-local-secret-v14"
    )
    return hashlib.sha256(seed.encode("utf-8")).digest()


def validate_password_policy(password: str) -> str:
    """Validate password strength rules: >=6 chars, no whitespace, letter + digit/symbol."""
    pwd = str(password or "").strip()
    if len(pwd) < 6:
        raise ValueError("Password must be at least 6 characters long.")
    if any(ch.isspace() for ch in pwd):
        raise ValueError("Password cannot contain spaces or whitespace.")
    has_letter = any(ch.isalpha() for ch in pwd)
    has_num_or_sym = any(ch.isdigit() or not ch.isalnum() for ch in pwd)
    if not (has_letter and has_num_or_sym):
        raise ValueError("Password must contain at least one letter and one number or symbol.")
    return pwd


def hash_password(password: str) -> str:
    pwd = str(password or "").strip()
    salt = secrets.token_hex(12)
    dk = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt.encode("utf-8"), 200000).hex()
    return f"pbkdf2_sha256$200000${salt}${dk}"


def verify_password(password: str, stored_hash: str) -> bool:
    s_hash = str(stored_hash or "").strip()
    raw_pwd = str(password or "")
    pwd = raw_pwd.strip()
    if not s_hash or not pwd:
        return False
    if s_hash.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            import bcrypt
            return bcrypt.checkpw(pwd.encode("utf-8"), s_hash.encode("utf-8")) or (
                raw_pwd != pwd and bcrypt.checkpw(raw_pwd.encode("utf-8"), s_hash.encode("utf-8"))
            )
        except Exception:
            return False
    try:
        algo, iters_s, salt, expected = s_hash.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", pwd.encode("utf-8"), salt.encode("utf-8"), int(iters_s)).hex()
        if hmac.compare_digest(dk, expected):
            return True
        if raw_pwd != pwd:
            dk_raw = hashlib.pbkdf2_hmac("sha256", raw_pwd.encode("utf-8"), salt.encode("utf-8"), int(iters_s)).hex()
            return hmac.compare_digest(dk_raw, expected)
        return False
    except Exception:
        return False


def create_auth_token(username: str, role: str = "admin", ttl_seconds: int = 30 * 86400) -> str:
    payload = json.dumps({"u": username, "r": role, "exp": int(time.time()) + ttl_seconds}, separators=(",", ":")).encode("utf-8")
    b64 = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
    sig = hmac.new(_token_secret(), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def verify_auth_token(token: str):
    try:
        b64, sig = str(token or "").strip().split(".", 1)
        expected = hmac.new(_token_secret(), b64.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        pad = "=" * (-len(b64) % 4)
        data = json.loads(base64.urlsafe_b64decode(b64 + pad).decode("utf-8"))
        if int(data.get("exp", 0)) < int(time.time()):
            return None
        return {"username": data.get("u", ""), "role": data.get("r", "admin")}
    except Exception:
        return None


def db_backend() -> str:
    if get_database_url(direct=False) and _PG_DRIVER:
        return "postgres"
    return "sqlite"


def normalize_username(u: str) -> str:
    return re.sub(r"\s+", "", str(u or "")).lower()


def parse_items(raw):
    if isinstance(raw, list):
        return raw
    if not raw:
        return []
    text = str(raw).strip()
    if not text:
        return []
    try:
        val = json.loads(text)
        if isinstance(val, list):
            return val
    except Exception:
        pass
    try:
        val = ast.literal_eval(text)
        if isinstance(val, list):
            return val
    except Exception:
        pass
    return []


def serialize_items(items, is_gst: bool = True) -> str:
    parsed = parse_items(items)
    clean = []
    for it in parsed:
        if not isinstance(it, dict):
            continue
        desc = autocorrect_product_name(str(it.get("description") or it.get("name") or "").strip())
        qty = float(it.get("qty", 0) or 0)
        rate = float(it.get("rate", 0) or 0)
        disc = float(it.get("discount", 0) or 0)
        gst_rate = float(it.get("gst_rate", 18) or 0) if is_gst else 0.0
        line_base = max(0.0, round(qty * rate - disc, 2))
        amount = float(it.get("amount", line_base) or 0)
        clean.append({
            "description": desc,
            "hsn": str(it.get("hsn") or "").strip(),
            "qty": qty,
            "rate": rate,
            "discount": round(disc, 2),
            "gst_rate": round(gst_rate, 2),
            "amount": round(amount if amount > 0 or line_base == 0 else line_base, 2),
        })
    return json.dumps(clean, ensure_ascii=False)


class DBAdapter:
    """Unified lightweight DB wrapper for Neon Postgres (pooled/direct) and SQLite fallback."""

    def __init__(self, direct: bool = False):
        self.kind = db_backend()
        if self.kind == "postgres":
            dsn = get_database_url(direct=direct)
            if dsn.startswith("postgres://"):
                dsn = "postgresql://" + dsn[len("postgres://"):]
            if _PG_DRIVER == "psycopg2":
                import psycopg2  # type: ignore
                self.con = psycopg2.connect(dsn, connect_timeout=15)
            else:
                import psycopg  # type: ignore
                from psycopg.rows import dict_row  # type: ignore
                self.con = psycopg.connect(dsn, row_factory=dict_row, connect_timeout=15)
        else:
            sqlite_path = os.getenv("SQLITE_PATH", str(BASE_DIR / "billing_cloud.db"))
            db_path = Path(sqlite_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            self.con = sqlite3.connect(str(db_path))
            self.con.row_factory = sqlite3.Row

    def _sql(self, query: str) -> str:
        if self.kind == "postgres":
            return query.replace("?", "%s")
        return query

    def execute(self, query: str, params=()):
        q = self._sql(query)
        if self.kind == "postgres":
            if _PG_DRIVER == "psycopg2":
                import psycopg2.extras  # type: ignore
                cur = self.con.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            else:
                cur = self.con.cursor()
            cur.execute(q, params)
            return cur
        return self.con.execute(q, params)

    def fetchall(self, query: str, params=()):
        cur = self.execute(query, params)
        rows = cur.fetchall()
        return [dict(r) for r in rows]

    def fetchone(self, query: str, params=()):
        cur = self.execute(query, params)
        row = cur.fetchone()
        return dict(row) if row else None

    def commit(self):
        self.con.commit()

    def rollback(self):
        self.con.rollback()

    def close(self):
        self.con.close()


_SCHEMA_READY = False


def _ensure_column(db: DBAdapter, table: str, col: str, col_def_pg: str, col_def_sq: str):
    try:
        if db.kind == "postgres":
            db.execute(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {col} {col_def_pg}")
            db.commit()
        else:
            cols = {r["name"] for r in db.fetchall(f"PRAGMA table_info({table})")}
            if col not in cols:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def_sq}")
                db.commit()
    except Exception:
        try:
            db.rollback()
        except Exception:
            pass


def init_db(force: bool = False):
    global _SCHEMA_READY
    if _SCHEMA_READY and not force:
        return
    db = DBAdapter(direct=True)
    try:
        pk = "SERIAL PRIMARY KEY" if db.kind == "postgres" else "INTEGER PRIMARY KEY AUTOINCREMENT"
        ts = "TIMESTAMP DEFAULT CURRENT_TIMESTAMP" if db.kind == "postgres" else "TEXT DEFAULT CURRENT_TIMESTAMP"
        real = "DOUBLE PRECISION" if db.kind == "postgres" else "REAL"
        bool_t = "BOOLEAN DEFAULT FALSE" if db.kind == "postgres" else "INTEGER DEFAULT 0"

        statements = [
            f"""CREATE TABLE IF NOT EXISTS company_settings(
                id INTEGER PRIMARY KEY,
                business_name TEXT DEFAULT 'SAI INFOTECH',
                gstin TEXT DEFAULT '32GDEPR4446G1ZH',
                address TEXT DEFAULT '',
                phone TEXT DEFAULT '9496056605',
                email TEXT DEFAULT '',
                invoice_prefix TEXT DEFAULT 'INV-2026-',
                quotation_prefix TEXT DEFAULT 'QTN-2026-',
                default_gst_rate {real} DEFAULT 18,
                terms_and_conditions TEXT DEFAULT '',
                bank_details_enabled {bool_t},
                bank_name TEXT DEFAULT '',
                account_number TEXT DEFAULT '',
                ifsc_code TEXT DEFAULT '',
                branch TEXT DEFAULT '',
                upi_enabled {bool_t},
                upi_id TEXT DEFAULT '',
                upi_name TEXT DEFAULT 'SAI INFOTECH',
                upi_qr_base64 TEXT DEFAULT '',
                logo_base64 TEXT DEFAULT '',
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS deleted_records(
                entity_type TEXT NOT NULL,
                record_key TEXT NOT NULL,
                deleted_at {ts},
                PRIMARY KEY (entity_type, record_key)
            )""",
            f"""CREATE TABLE IF NOT EXISTS invoices(
                id {pk},
                invoice_no TEXT UNIQUE NOT NULL,
                invoice_date TEXT NOT NULL,
                customer TEXT NOT NULL,
                customer_address TEXT DEFAULT '',
                customer_phone TEXT DEFAULT '',
                customer_gstin TEXT DEFAULT '',
                bill_type TEXT DEFAULT 'GST Invoice',
                payment_mode TEXT DEFAULT 'Cash',
                subtotal {real} DEFAULT 0,
                gst {real} DEFAULT 0,
                total {real} DEFAULT 0,
                notes TEXT DEFAULT '',
                items TEXT DEFAULT '[]',
                tax_rate {real} DEFAULT 18,
                tax_mode TEXT DEFAULT 'Intra-state (CGST + SGST)',
                discount_pct {real} DEFAULT 0,
                discount_amount {real} DEFAULT 0,
                paid_amount {real} DEFAULT 0,
                payment_status TEXT DEFAULT 'PAID',
                status TEXT DEFAULT 'ACTIVE',
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS quotations(
                id {pk},
                quotation_no TEXT UNIQUE NOT NULL,
                quotation_date TEXT NOT NULL,
                validity_date TEXT DEFAULT '',
                customer TEXT NOT NULL,
                customer_address TEXT DEFAULT '',
                customer_phone TEXT DEFAULT '',
                customer_gstin TEXT DEFAULT '',
                tax_mode TEXT DEFAULT 'Intra-state (CGST + SGST)',
                subtotal {real} DEFAULT 0,
                discount_amount {real} DEFAULT 0,
                gst {real} DEFAULT 0,
                total {real} DEFAULT 0,
                status TEXT DEFAULT 'PENDING',
                terms TEXT DEFAULT '',
                items TEXT DEFAULT '[]',
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS products(
                id {pk},
                name TEXT UNIQUE NOT NULL,
                last_rate {real} DEFAULT 0,
                barcode TEXT DEFAULT '',
                hsn_code TEXT DEFAULT '',
                category TEXT DEFAULT 'General',
                unit TEXT DEFAULT 'pcs',
                purchase_price {real} DEFAULT 0,
                gst_rate {real} DEFAULT 18,
                low_stock_threshold {real} DEFAULT 5,
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS customers(
                id {pk},
                phone_key TEXT UNIQUE NOT NULL,
                phone TEXT DEFAULT '',
                name TEXT DEFAULT '',
                address TEXT DEFAULT '',
                gstin TEXT DEFAULT '',
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS inventory(
                id {pk},
                product_name TEXT UNIQUE NOT NULL,
                stock_qty {real} NOT NULL DEFAULT 0,
                reorder_level {real} NOT NULL DEFAULT 5,
                unit TEXT DEFAULT 'pcs',
                unit_cost {real} DEFAULT 0,
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS invoice_payments(
                id {pk},
                invoice_no TEXT NOT NULL,
                payment_date TEXT NOT NULL,
                amount {real} NOT NULL,
                payment_mode TEXT NOT NULL,
                reference TEXT DEFAULT '',
                notes TEXT DEFAULT ''
            )""",
            f"""CREATE TABLE IF NOT EXISTS purchases(
                id {pk},
                purchase_no TEXT UNIQUE NOT NULL,
                purchase_date TEXT NOT NULL,
                supplier_name TEXT NOT NULL,
                supplier_phone TEXT DEFAULT '',
                supplier_gstin TEXT DEFAULT '',
                product_name TEXT NOT NULL,
                quantity {real} NOT NULL,
                unit_cost {real} NOT NULL,
                total {real} NOT NULL,
                payment_mode TEXT DEFAULT 'Cash',
                notes TEXT DEFAULT ''
            )""",
            f"""CREATE TABLE IF NOT EXISTS suppliers(
                id {pk},
                name TEXT UNIQUE NOT NULL,
                phone TEXT DEFAULT '',
                gstin TEXT DEFAULT '',
                address TEXT DEFAULT '',
                notes TEXT DEFAULT ''
            )""",
            f"""CREATE TABLE IF NOT EXISTS supplier_payments(
                id {pk},
                supplier_name TEXT NOT NULL,
                payment_date TEXT NOT NULL,
                amount {real} NOT NULL,
                payment_mode TEXT NOT NULL,
                reference TEXT DEFAULT '',
                notes TEXT DEFAULT ''
            )""",
            f"""CREATE TABLE IF NOT EXISTS expenses(
                id {pk},
                expense_date TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT DEFAULT '',
                amount {real} NOT NULL,
                payment_mode TEXT DEFAULT 'Cash',
                notes TEXT DEFAULT ''
            )""",
            f"""CREATE TABLE IF NOT EXISTS app_users(
                id {pk},
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'admin',
                created_at {ts},
                updated_at {ts}
            )""",
            "CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(invoice_date)",
            "CREATE INDEX IF NOT EXISTS idx_invoice_payments_no ON invoice_payments(invoice_no)",
        ]
        for stmt in statements:
            db.execute(stmt)

        # Safe additive migrations for existing Neon/SQLite tables from v14
        _ensure_column(db, "products", "barcode", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "products", "hsn_code", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "products", "category", "TEXT DEFAULT 'General'", "TEXT DEFAULT 'General'")
        _ensure_column(db, "products", "unit", "TEXT DEFAULT 'pcs'", "TEXT DEFAULT 'pcs'")
        _ensure_column(db, "products", "purchase_price", "DOUBLE PRECISION DEFAULT 0", "REAL DEFAULT 0")
        _ensure_column(db, "products", "gst_rate", "DOUBLE PRECISION DEFAULT 18", "REAL DEFAULT 18")
        _ensure_column(db, "products", "low_stock_threshold", "DOUBLE PRECISION DEFAULT 5", "REAL DEFAULT 5")
        _ensure_column(db, "invoices", "paid_amount", "DOUBLE PRECISION DEFAULT 0", "REAL DEFAULT 0")
        _ensure_column(db, "invoices", "payment_status", "TEXT DEFAULT 'PAID'", "TEXT DEFAULT 'PAID'")
        _ensure_column(db, "invoices", "status", "TEXT DEFAULT 'ACTIVE'", "TEXT DEFAULT 'ACTIVE'")
        _ensure_column(db, "invoices", "created_by_username", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "invoices", "created_by_name", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "invoice_payments", "reference", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "company_settings", "logo_base64", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "app_users", "full_name", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "app_users", "is_active", "BOOLEAN DEFAULT TRUE", "INTEGER DEFAULT 1")
        _ensure_column(db, "app_users", "last_login_at", "TEXT DEFAULT ''", "TEXT DEFAULT ''")
        _ensure_column(db, "app_users", "status", "TEXT DEFAULT 'approved'", "TEXT DEFAULT 'approved'")

        # Seed default company settings row (id=1)
        db.execute(
            """INSERT INTO company_settings(
                id, business_name, gstin, address, phone, email, invoice_prefix, quotation_prefix,
                default_gst_rate, terms_and_conditions, bank_details_enabled, bank_name, account_number,
                ifsc_code, branch, upi_enabled, upi_id, upi_name, upi_qr_base64, logo_base64
            ) VALUES(1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO NOTHING""",
            (
                COMPANY["business_name"], COMPANY["gstin"], COMPANY["address"], COMPANY["phone"],
                COMPANY["email"], COMPANY["invoice_prefix"], COMPANY["quotation_prefix"],
                COMPANY["default_gst_rate"], COMPANY["terms_and_conditions"],
                False if db.kind == "postgres" else 0, "", "", "", "",
                False if db.kind == "postgres" else 0, "", "SAI INFOTECH", "", "",
            ),
        )

        # Seed default admin & staff accounts if not already present
        act_true = True if db.kind == "postgres" else 1
        db.execute(
            "INSERT INTO app_users(username, password_hash, role, full_name, status, is_active) VALUES(?, ?, ?, ?, 'approved', ?) ON CONFLICT(username) DO NOTHING",
            (DEFAULT_ADMIN_USER, DEFAULT_ADMIN_HASH, "admin", "SAI INFOTECH", act_true),
        )
        for s_uname, s_name, s_pw in (
            ("sai_akhil", "Akhil", "sai_akhil"),
            ("sai_roshan", "Roshan", "sai_roshan"),
        ):
            ex_s = db.fetchone("SELECT id FROM app_users WHERE LOWER(username) = LOWER(?)", (s_uname,))
            if not ex_s:
                db.execute(
                    "INSERT INTO app_users(username, password_hash, role, full_name, status, is_active) VALUES(?, ?, 'staff', ?, 'approved', ?) ON CONFLICT(username) DO NOTHING",
                    (s_uname, hash_password(s_pw), s_name, act_true),
                )
        db.commit()
        _SCHEMA_READY = True
    finally:
        db.close()


def _clear_tombstone(db: DBAdapter, entity_type: str, record_key: str):
    rk = str(record_key or "").strip().lower()
    if not rk:
        return
    db.execute("DELETE FROM deleted_records WHERE entity_type = ? AND record_key = ?", (entity_type, rk))


def _record_tombstone(db: DBAdapter, entity_type: str, record_key: str):
    rk = str(record_key or "").strip().lower()
    if not rk:
        return
    db.execute(
        """INSERT INTO deleted_records(entity_type, record_key, deleted_at)
           VALUES(?, ?, CURRENT_TIMESTAMP)
           ON CONFLICT(entity_type, record_key) DO UPDATE SET deleted_at = CURRENT_TIMESTAMP""",
        (entity_type, rk),
    )


def _expense_fingerprint(edate: str, cat: str, desc: str, amt: float) -> str:
    return f"{normalize_date_dmy(edate)}|{str(cat or '').strip().lower()}|{str(desc or '').strip().lower()}|{round(float(amt or 0), 2):.2f}"


def get_company_settings(db: DBAdapter) -> dict:
    row = db.fetchone("SELECT * FROM company_settings WHERE id = 1")
    out = dict(COMPANY)
    if row:
        out.update({
            "business_name": row.get("business_name") or COMPANY["business_name"],
            "name": row.get("business_name") or COMPANY["business_name"],
            "gstin": row.get("gstin") if row.get("gstin") is not None else COMPANY["gstin"],
            "address": row.get("address") if row.get("address") is not None else COMPANY["address"],
            "phone": row.get("phone") if row.get("phone") is not None else COMPANY["phone"],
            "email": row.get("email") or "",
            "invoice_prefix": row.get("invoice_prefix") or "INV-2026-",
            "quotation_prefix": row.get("quotation_prefix") or "QTN-2026-",
            "default_gst_rate": float(row.get("default_gst_rate") if row.get("default_gst_rate") is not None else 18.0),
            "gst_rate": float(row.get("default_gst_rate") if row.get("default_gst_rate") is not None else 18.0),
            "terms_and_conditions": row.get("terms_and_conditions") or COMPANY["terms_and_conditions"],
            "bank_details_enabled": bool(row.get("bank_details_enabled")),
            "bank_name": row.get("bank_name") or "",
            "account_number": row.get("account_number") or "",
            "ifsc_code": row.get("ifsc_code") or "",
            "branch": row.get("branch") or "",
            "upi_enabled": bool(row.get("upi_enabled")),
            "upi_id": row.get("upi_id") or "",
            "upi_name": row.get("upi_name") or (row.get("business_name") or "SAI INFOTECH"),
            "upi_qr_base64": row.get("upi_qr_base64") or "",
            "logo_base64": row.get("logo_base64") or "",
        })
    return out


def _upsert_customer(db: DBAdapter, phone: str, name: str, address: str = "", gstin: str = ""):
    key = normalize_phone(phone)
    if not key:
        return None
    clean_name = autocorrect_person_or_company(name)
    clean_addr = autocorrect_address(address)
    clean_gstin = str(gstin or "").strip().upper()
    _clear_tombstone(db, "customer", key)
    db.execute(
        """INSERT INTO customers(phone_key, phone, name, address, gstin, updated_at)
           VALUES(?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
           ON CONFLICT(phone_key) DO UPDATE SET
               phone = excluded.phone,
               name = CASE WHEN excluded.name <> '' THEN excluded.name ELSE customers.name END,
               address = CASE WHEN excluded.address <> '' THEN excluded.address ELSE customers.address END,
               gstin = CASE WHEN excluded.gstin <> '' THEN excluded.gstin ELSE customers.gstin END,
               updated_at = CURRENT_TIMESTAMP""",
        (key, str(phone or "").strip(), clean_name, clean_addr, clean_gstin),
    )
    return key


def _resolve_or_create_product(
    db: DBAdapter,
    name: str,
    last_rate: float = 0.0,
    barcode: str = "",
    hsn_code: str = "",
    category: str = "General",
    unit: str = "pcs",
    purchase_price: float = 0.0,
    gst_rate: float = 18.0,
    low_stock_threshold: float = 5.0,
    initial_stock: float = 0.0,
):
    corrected = autocorrect_product_name(name)
    if not corrected:
        return None
    existing_all = [r["name"] for r in db.fetchall("SELECT name FROM products")]
    matched_name = find_best_inventory_match(corrected, existing_all) or corrected

    _clear_tombstone(db, "product", matched_name)
    existing = db.fetchone("SELECT * FROM products WHERE LOWER(name) = LOWER(?)", (matched_name,))
    if existing:
        db.execute(
            """UPDATE products SET
               last_rate = CASE WHEN ? > 0 THEN ? ELSE last_rate END,
               barcode = CASE WHEN ? <> '' THEN ? ELSE barcode END,
               hsn_code = CASE WHEN ? <> '' THEN ? ELSE hsn_code END,
               gst_rate = CASE WHEN ? >= 0 THEN ? ELSE gst_rate END,
               updated_at = CURRENT_TIMESTAMP
               WHERE id = ?""",
            (
                float(last_rate or 0), float(last_rate or 0),
                barcode, barcode, hsn_code, hsn_code,
                float(gst_rate if gst_rate is not None else -1), float(gst_rate or 18),
                existing["id"],
            ),
        )
    else:
        db.execute(
            """INSERT INTO products(name, last_rate, barcode, hsn_code, category, unit, purchase_price, gst_rate, low_stock_threshold, updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
            (
                matched_name, float(last_rate or 0), str(barcode or "").strip(), str(hsn_code or "").strip(),
                autocorrect_text(category or "General") or "General", str(unit or "pcs").strip() or "pcs",
                float(purchase_price or 0), float(gst_rate if gst_rate is not None else 18),
                float(low_stock_threshold if low_stock_threshold is not None else 5),
            ),
        )

    inv_row = db.fetchone("SELECT id FROM inventory WHERE LOWER(product_name) = LOWER(?)", (matched_name,))
    if not inv_row:
        db.execute(
            """INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at)
               VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)""",
            (
                matched_name, float(initial_stock or 0),
                float(low_stock_threshold if low_stock_threshold is not None else 5),
                str(unit or "pcs").strip() or "pcs", float(purchase_price or 0),
            ),
        )
    return matched_name


def _next_doc_no(db: DBAdapter, table: str, col: str, default_prefix: str) -> str:
    year = date.today().strftime("%Y")
    rows = db.fetchall(f"SELECT {col} AS doc_no FROM {table}")
    max_seq = 0
    for r in rows:
        doc = str(r.get("doc_no") or "")
        m = re.search(r"(\d+)$", doc)
        if m and doc.startswith(default_prefix):
            try:
                max_seq = max(max_seq, int(m.group(1)))
            except Exception:
                pass
    if max_seq == 0 and table == "invoices":
        # Check legacy SAI-YY-XXXX too so we keep incrementing neatly if used
        legacy_prefix = f"SAI-{date.today().strftime('%y')}-"
        for r in rows:
            doc = str(r.get("doc_no") or "")
            if doc.startswith(legacy_prefix):
                try:
                    max_seq = max(max_seq, int(doc.split("-")[-1]))
                except Exception:
                    pass
    return f"{default_prefix}{max_seq + 1:04d}"


def _format_invoice_row(row: dict) -> dict:
    out = dict(row)
    out["items"] = parse_items(row.get("items"))
    for k in ("subtotal", "gst", "total", "tax_rate", "discount_pct", "discount_amount", "paid_amount"):
        if k in out and out[k] is not None:
            out[k] = round(float(out[k]), 2)
    notes = str(out.get("notes") or "")
    status = str(out.get("status") or "ACTIVE").upper()
    if "[CANCELLED]" in notes.upper():
        status = "CANCELLED"
    out["status"] = status
    if status == "CANCELLED":
        out["payment_status"] = "CANCELLED"
    elif not out.get("payment_status"):
        total = float(out.get("total") or 0)
        paid = float(out.get("paid_amount") or 0)
        if paid >= total - 0.01 and total > 0:
            out["payment_status"] = "PAID"
        elif paid > 0.01:
            out["payment_status"] = "PARTIAL"
        else:
            out["payment_status"] = "UNPAID"
    cbu = str(out.get("created_by_username") or "").strip()
    cbn = str(out.get("created_by_name") or "").strip()
    if cbu or cbn:
        out["created_by_name"] = format_staff_display_name(cbn, cbu)
    if "updated_at" in out and out["updated_at"] is not None:
        out["updated_at"] = str(out["updated_at"])
    return out


def _format_quotation_row(row: dict) -> dict:
    out = dict(row)
    out["items"] = parse_items(row.get("items"))
    for k in ("subtotal", "discount_amount", "gst", "total"):
        if k in out and out[k] is not None:
            out[k] = round(float(out[k]), 2)
    cbu = str(out.get("created_by_username") or "").strip()
    cbn = str(out.get("created_by_name") or "").strip()
    if cbu or cbn:
        out["created_by_name"] = format_staff_display_name(cbn, cbu)
    if "updated_at" in out and out["updated_at"] is not None:
        out["updated_at"] = str(out["updated_at"])
    return out


def _save_invoice_record(db: DBAdapter, payload: dict, from_sync: bool = False, auth_identity: dict = None) -> dict:
    settings = get_company_settings(db)
    inv_no = str(payload.get("invoice_no") or "").strip() or _next_doc_no(
        db, "invoices", "invoice_no", settings.get("invoice_prefix") or "INV-2026-"
    )
    inv_date = normalize_date_dmy(payload.get("invoice_date") or "")
    customer = autocorrect_person_or_company(payload.get("customer") or "")
    if not customer:
        raise ValueError("Customer name is required.")

    raw_items = parse_items(payload.get("items"))
    if not raw_items and not from_sync:
        raise ValueError("At least one invoice item is required.")

    bill_type = str(payload.get("bill_type") or "GST Invoice").strip()
    is_gst = not ("non" in bill_type.lower())
    payment_mode = str(payload.get("payment_mode") or "Cash").strip()
    tax_mode = str(payload.get("tax_mode") or "Intra-state (CGST + SGST)").strip()
    tax_rate = float(payload.get("tax_rate", settings.get("default_gst_rate", 18.0)) or 0) if is_gst else 0.0
    discount_pct = float(payload.get("discount_pct", 0) or 0)

    resolved_items = []
    for it in raw_items:
        if not isinstance(it, dict):
            continue
        pname_raw = str(it.get("description") or it.get("name") or "").strip()
        if not pname_raw:
            continue
        qty = float(it.get("qty", 0) or 0)
        rate = float(it.get("rate", 0) or 0)
        disc = float(it.get("discount", 0) or 0)
        igst_r = float(it.get("gst_rate", tax_rate) or 0) if is_gst else 0.0
        matched = _resolve_or_create_product(
            db, pname_raw, last_rate=rate, hsn_code=str(it.get("hsn") or ""), gst_rate=igst_r
        )
        amt = round(max(0.0, qty * rate - disc), 2)
        resolved_items.append({
            "description": matched or autocorrect_product_name(pname_raw),
            "hsn": str(it.get("hsn") or "").strip(),
            "qty": qty,
            "rate": rate,
            "discount": round(disc, 2),
            "gst_rate": round(igst_r, 2),
            "amount": amt,
        })

    if payload.get("total") is not None and from_sync:
        subtotal = round(float(payload.get("subtotal", 0) or 0), 2)
        discount_amount = round(float(payload.get("discount_amount", 0) or 0), 2)
        gst = round(float(payload.get("gst", 0) or 0), 2)
        total = round(float(payload.get("total", 0) or 0), 2)
    else:
        subtotal = round(sum(it["amount"] for it in resolved_items), 2)
        bill_disc_amt = float(payload.get("discount_amount", 0) or 0)
        if discount_pct > 0 and bill_disc_amt == 0:
            bill_disc_amt = round(subtotal * discount_pct / 100.0, 2)
        discount_amount = round(bill_disc_amt, 2)
        taxable = max(0.0, round(subtotal - discount_amount, 2))
        if is_gst:
            # Support per-item GST rates or bill-level GST rate
            item_gst = sum(max(0.0, it["amount"]) * (it["gst_rate"] / 100.0) for it in resolved_items)
            if subtotal > 0 and discount_amount > 0:
                item_gst = item_gst * (taxable / subtotal)
            gst = round(item_gst if item_gst > 0 else (taxable * tax_rate / 100.0), 2)
        else:
            gst = 0.0
        total = round(taxable + gst, 2)

    existing = db.fetchone("SELECT id FROM invoices WHERE invoice_no = ?", (inv_no,))
    if existing and not from_sync:
        raise ValueError(f"Invoice {inv_no} already exists.")

    _clear_tombstone(db, "invoice", inv_no)
    items_json = serialize_items(resolved_items, is_gst=is_gst)
    cust_addr = autocorrect_address(payload.get("customer_address") or "")
    cust_phone = str(payload.get("customer_phone") or "").strip()
    cust_gstin = str(payload.get("customer_gstin") or "").strip().upper()
    notes = str(payload.get("notes") or "").strip()

    if payload.get("paid_amount") is not None:
        paid_amount = round(max(0.0, float(payload.get("paid_amount") or 0)), 2)
    elif payment_mode.lower() == "credit":
        paid_amount = 0.0
    else:
        paid_amount = total

    if "[CANCELLED]" in notes.upper():
        pay_status = "CANCELLED"
        inv_status = "CANCELLED"
    elif paid_amount >= total - 0.01:
        pay_status = "PAID"
        inv_status = "ACTIVE"
    elif paid_amount > 0.01:
        pay_status = "PARTIAL"
        inv_status = "ACTIVE"
    else:
        pay_status = "UNPAID"
        inv_status = "ACTIVE"

    if not from_sync:
        # Deduct stock safely with max(0, stock - qty) per blueprint
        for it in resolved_items:
            pname = it["description"]
            qty = float(it["qty"] or 0)
            if pname and qty > 0:
                stock = db.fetchone("SELECT id, stock_qty FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
                if stock:
                    new_qty = max(0.0, round(float(stock["stock_qty"] or 0) - qty, 3))
                    db.execute(
                        "UPDATE inventory SET stock_qty = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                        (new_qty, stock["id"]),
                    )

    created_by_user = str(payload.get("created_by_username") or "").strip()
    created_by_name = str(payload.get("created_by_name") or "").strip()
    if not created_by_user and auth_identity and not from_sync:
        sess_u = str(auth_identity.get("username") or "").strip()
        if sess_u and sess_u != "api_key":
            created_by_user = sess_u
            u_row = db.fetchone("SELECT username, full_name FROM app_users WHERE LOWER(username) = LOWER(?)", (sess_u,))
            if u_row:
                created_by_user = str(u_row.get("username") or sess_u)
                created_by_name = str(u_row.get("full_name") or "").strip()
    if created_by_user or created_by_name:
        created_by_name = format_staff_display_name(created_by_name, created_by_user)

    if existing:
        db.execute(
            """UPDATE invoices SET
                invoice_date=?, customer=?, customer_address=?, customer_phone=?, customer_gstin=?,
                bill_type=?, payment_mode=?, subtotal=?, gst=?, total=?, notes=?, items=?,
                tax_rate=?, tax_mode=?, discount_pct=?, discount_amount=?,
                paid_amount=?, payment_status=?, status=?,
                created_by_username=CASE WHEN ?<>'' THEN ? ELSE created_by_username END,
                created_by_name=CASE WHEN ?<>'' THEN ? ELSE created_by_name END,
                updated_at=CURRENT_TIMESTAMP
               WHERE invoice_no=?""",
            (
                inv_date, customer, cust_addr, cust_phone, cust_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items_json,
                tax_rate, tax_mode, discount_pct, discount_amount,
                paid_amount, pay_status, inv_status,
                created_by_user, created_by_user, created_by_name, created_by_name,
                inv_no,
            ),
        )
    else:
        db.execute(
            """INSERT INTO invoices(
                invoice_no, invoice_date, customer, customer_address, customer_phone, customer_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items,
                tax_rate, tax_mode, discount_pct, discount_amount, paid_amount, payment_status, status,
                created_by_username, created_by_name, updated_at
            ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
            (
                inv_no, inv_date, customer, cust_addr, cust_phone, cust_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items_json,
                tax_rate, tax_mode, discount_pct, discount_amount, paid_amount, pay_status, inv_status,
                created_by_user, created_by_name,
            ),
        )
        if not from_sync and paid_amount > 0:
            db.execute(
                "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, reference, notes) VALUES(?,?,?,?,?,?)",
                (inv_no, inv_date, paid_amount, payment_mode, "", "Invoice payment"),
            )

    if cust_phone:
        _upsert_customer(db, cust_phone, customer, cust_addr, cust_gstin)

    saved = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
    return _format_invoice_row(saved)


def _save_quotation_record(db: DBAdapter, payload: dict, from_sync: bool = False) -> dict:
    settings = get_company_settings(db)
    q_no = str(payload.get("quotation_no") or "").strip() or _next_doc_no(
        db, "quotations", "quotation_no", settings.get("quotation_prefix") or "QTN-2026-"
    )
    q_date = normalize_date_dmy(payload.get("quotation_date") or "")
    val_days = int(payload.get("validity_days", 15) or 15)
    val_date = str(payload.get("validity_date") or "").strip()
    if not val_date:
        val_date = (date.today() + timedelta(days=val_days)).strftime("%d-%m-%Y")
    customer = autocorrect_person_or_company(payload.get("customer") or "")
    if not customer:
        raise ValueError("Customer name is required.")

    raw_items = parse_items(payload.get("items"))
    if not raw_items and not from_sync:
        raise ValueError("At least one quotation item is required.")

    bill_type = str(payload.get("bill_type") or "GST Invoice").strip()
    is_gst = not ("non" in bill_type.lower())
    tax_mode = str(payload.get("tax_mode") or "Intra-state (CGST + SGST)").strip()
    if not is_gst:
        tax_mode = "Non-GST"
    tax_rate = float(payload.get("tax_rate", settings.get("default_gst_rate", 18.0)) or 0) if is_gst else 0.0

    resolved_items = []
    for it in raw_items:
        if not isinstance(it, dict):
            continue
        pname_raw = str(it.get("description") or it.get("name") or "").strip()
        if not pname_raw:
            continue
        qty = float(it.get("qty", 0) or 0)
        rate = float(it.get("rate", 0) or 0)
        disc = float(it.get("discount", 0) or 0)
        igst_r = float(it.get("gst_rate", tax_rate) or 0) if is_gst else 0.0
        matched = _resolve_or_create_product(db, pname_raw, last_rate=rate, hsn_code=str(it.get("hsn") or ""), gst_rate=igst_r)
        amt = round(max(0.0, qty * rate - disc), 2)
        resolved_items.append({
            "description": matched or autocorrect_product_name(pname_raw),
            "hsn": str(it.get("hsn") or "").strip(),
            "qty": qty,
            "rate": rate,
            "discount": round(disc, 2),
            "gst_rate": round(igst_r, 2),
            "amount": amt,
        })

    if payload.get("total") is not None and from_sync:
        subtotal = round(float(payload.get("subtotal", 0) or 0), 2)
        discount_amount = round(float(payload.get("discount_amount", 0) or 0), 2)
        gst = round(float(payload.get("gst", 0) or 0), 2)
        total = round(float(payload.get("total", 0) or 0), 2)
    else:
        subtotal = round(sum(it["amount"] for it in resolved_items), 2)
        discount_amount = round(float(payload.get("discount_amount", 0) or 0), 2)
        taxable = max(0.0, round(subtotal - discount_amount, 2))
        if is_gst:
            item_gst = sum(max(0.0, it["amount"]) * (it["gst_rate"] / 100.0) for it in resolved_items)
            if subtotal > 0 and discount_amount > 0:
                item_gst = item_gst * (taxable / subtotal)
            gst = round(item_gst if item_gst > 0 else (taxable * tax_rate / 100.0), 2)
        else:
            gst = 0.0
        total = round(taxable + gst, 2)

    _clear_tombstone(db, "quotation", q_no)
    items_json = serialize_items(resolved_items, is_gst=is_gst)
    cust_addr = autocorrect_address(payload.get("customer_address") or "")
    cust_phone = str(payload.get("customer_phone") or "").strip()
    cust_gstin = str(payload.get("customer_gstin") or "").strip().upper()
    status = str(payload.get("status") or "PENDING").strip().upper()
    terms = str(payload.get("terms") or settings.get("terms_and_conditions") or "").strip()

    existing = db.fetchone("SELECT id FROM quotations WHERE quotation_no = ?", (q_no,))
    if existing:
        db.execute(
            """UPDATE quotations SET
               quotation_date=?, validity_date=?, customer=?, customer_address=?, customer_phone=?, customer_gstin=?,
               tax_mode=?, subtotal=?, discount_amount=?, gst=?, total=?, status=?, terms=?, items=?, updated_at=CURRENT_TIMESTAMP
               WHERE quotation_no=?""",
            (q_date, val_date, customer, cust_addr, cust_phone, cust_gstin, tax_mode, subtotal, discount_amount, gst, total, status, terms, items_json, q_no),
        )
    else:
        db.execute(
            """INSERT INTO quotations(
                quotation_no, quotation_date, validity_date, customer, customer_address, customer_phone, customer_gstin,
                tax_mode, subtotal, discount_amount, gst, total, status, terms, items, updated_at
            ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
            (q_no, q_date, val_date, customer, cust_addr, cust_phone, cust_gstin, tax_mode, subtotal, discount_amount, gst, total, status, terms, items_json),
        )

    if cust_phone:
        _upsert_customer(db, cust_phone, customer, cust_addr, cust_gstin)

    saved = db.fetchone("SELECT * FROM quotations WHERE quotation_no = ?", (q_no,))
    return _format_quotation_row(saved)


def _auth_identity(headers: dict, query: dict):
    auth_hdr = headers.get("authorization", "").strip()
    if auth_hdr.lower().startswith("bearer "):
        tok = auth_hdr[7:].strip()
        info = verify_auth_token(tok)
        if info:
            return info
    tok_q = query.get("token", [""])[0] if query.get("token") else ""
    if tok_q:
        info = verify_auth_token(tok_q)
        if info:
            return info
    api_key = get_api_key()
    if api_key:
        given = (
            headers.get("x-api-key")
            or (auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else "")
            or (query.get("api_key", [""])[0] if query.get("api_key") else "")
        )
        if given and hmac.compare_digest(given, api_key):
            return {"username": "api_key", "role": "admin"}
    return None


def _check_auth(headers: dict, query: dict) -> bool:
    return _auth_identity(headers, query) is not None


def _format_user_row(row: dict) -> dict:
    active = row.get("is_active")
    is_act = True if active is None else bool(active)
    status = str(row.get("status") or ("approved" if is_act else "pending")).strip().lower()
    return {
        "id": int(row["id"]),
        "username": str(row.get("username") or ""),
        "full_name": str(row.get("full_name") or ""),
        "role": str(row.get("role") or "staff").lower(),
        "status": status,
        "is_active": is_act,
        "created_at": str(row.get("created_at") or ""),
        "updated_at": str(row.get("updated_at") or ""),
        "last_login_at": str(row.get("last_login_at") or ""),
    }


def _dmy_sort_key(dstr: str) -> str:
    parts = normalize_date_dmy(dstr or "").split("-")
    if len(parts) == 3:
        return f"{parts[2]}-{parts[1]}-{parts[0]}"
    return ""


def _compute_staff_billing_summary(db: DBAdapter) -> list:
    users = db.fetchall("SELECT id, username, full_name, role, status, is_active FROM app_users ORDER BY id ASC")
    by_user = {}
    for u in users:
        uname = str(u.get("username") or "").strip()
        if not uname:
            continue
        key = uname.lower()
        st = str(u.get("status") or ("approved" if u.get("is_active") else "pending")).strip().lower()
        if st != "approved":
            continue
        disp = format_staff_display_name(u.get("full_name") or "", uname)
        by_user[key] = {
            "username": uname,
            "full_name": disp,
            "role": str(u.get("role") or "staff").lower(),
            "total_bills": 0,
            "total_amount": 0.0,
            "latest_invoice_date": "",
            "latest_invoice_no": "",
            "_latest_sort": "",
            "_latest_id": 0,
        }

    invs = db.fetchall("SELECT id, invoice_no, invoice_date, total, status, notes, created_by_username, created_by_name FROM invoices ORDER BY id ASC")
    for inv in invs:
        notes_up = str(inv.get("notes") or "").upper()
        st_up = str(inv.get("status") or "ACTIVE").upper()
        if st_up == "CANCELLED" or "[CANCELLED]" in notes_up:
            continue
        cu = str(inv.get("created_by_username") or "").strip() or DEFAULT_ADMIN_USER
        cn = format_staff_display_name(inv.get("created_by_name") or "", cu)
        key = cu.lower()
        if key not in by_user:
            by_user[key] = {
                "username": cu,
                "full_name": cn,
                "role": "admin" if normalize_username(cu) == DEFAULT_ADMIN_USER else "staff",
                "total_bills": 0,
                "total_amount": 0.0,
                "latest_invoice_date": "",
                "latest_invoice_no": "",
                "_latest_sort": "",
                "_latest_id": 0,
            }
        entry = by_user[key]
        entry["total_bills"] += 1
        entry["total_amount"] = round(entry["total_amount"] + float(inv.get("total") or 0), 2)
        dmy = normalize_date_dmy(inv.get("invoice_date") or "")
        skey = _dmy_sort_key(dmy)
        iid = int(inv.get("id") or 0)
        if (skey, iid) >= (entry["_latest_sort"], entry["_latest_id"]):
            entry["_latest_sort"] = skey
            entry["_latest_id"] = iid
            entry["latest_invoice_date"] = dmy
            entry["latest_invoice_no"] = str(inv.get("invoice_no") or "")

    out = []
    for v in by_user.values():
        v.pop("_latest_sort", None)
        v.pop("_latest_id", None)
        out.append(v)
    out.sort(key=lambda x: (-x["total_bills"], x["full_name"].lower()))
    return out


def handle_api_request(method: str, path: str, query_string: str = "", body_bytes: bytes = b"", headers: dict = None):
    """Framework-agnostic router returning (status_code, content_type, body_bytes)."""
    init_db()
    headers_lc = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    query = parse_qs(query_string or "")

    def json_resp(data, status=200):
        return status, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")

    if method == "OPTIONS":
        return 204, "text/plain", b""

    # Logo static asset
    if path == "/assets/logo.png" and method == "GET":
        for p in (
            BASE_DIR / "assets" / "sai_infotech_logo.png",
            BASE_DIR / "SAI_INFOTECH_Billing" / "assets" / "sai_infotech_logo.png",
        ):
            if p.is_file():
                return 200, "image/png", p.read_bytes()
        return 404, "text/plain", b"Logo not found"

    # Public web UI
    if path in ("/", "/index.html", "/app") and method == "GET":
        db_ui = DBAdapter()
        try:
            comp = get_company_settings(db_ui)
        finally:
            db_ui.close()
        from web_ui import render_web_ui
        html = render_web_ui(comp, auth_required=True)
        return 200, "text/html; charset=utf-8", html.encode("utf-8")

    # Health check (always public)
    if path == "/api/health" and method == "GET":
        return json_resp({
            "ok": True,
            "app": "SAI INFOTECH Billing Cloud Server",
            "version": "15.0",
            "database": db_backend(),
            "auth_required": True,
            "server_time": datetime.now().isoformat(timespec="seconds"),
        })

    # Public Self-Registration (Create User / Staff Request -> pending admin approval)
    if path in ("/api/auth/register", "/api/register") and method == "POST":
        try:
            body_json = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
        except Exception:
            return json_resp({"ok": False, "error": "Invalid JSON body."}, status=400)
        full_name = format_staff_display_name(body_json.get("full_name") or "")
        raw_user = str(body_json.get("username") or "").strip()
        uname = raw_user.lower().replace(" ", "")
        password = str(body_json.get("password") or "").strip()
        if not full_name:
            return json_resp({"ok": False, "error": "Full Name is required."}, status=400)
        if not re.match(r"^sai_[a-z0-9_]{2,}$", uname):
            return json_resp({"ok": False, "error": "Username must follow sai_<name> format (e.g. sai_akhil)."}, status=400)
        try:
            password = validate_password_policy(password)
        except ValueError as ve:
            return json_resp({"ok": False, "error": str(ve)}, status=400)
        db_reg = DBAdapter(direct=False)
        try:
            existing_users = db_reg.fetchall("SELECT id, username FROM app_users")
            if any(normalize_username(u["username"]) == normalize_username(uname) for u in existing_users):
                return json_resp({"ok": False, "error": f"Username '{uname}' already exists."}, status=409)
            pw_hash = hash_password(password)
            inact_val = False if db_reg.kind == "postgres" else 0
            db_reg.execute(
                "INSERT INTO app_users(username, password_hash, role, full_name, status, is_active) VALUES(?, ?, 'staff', ?, 'pending', ?)",
                (uname, pw_hash, full_name, inact_val),
            )
            db_reg.commit()
            created = db_reg.fetchone("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users WHERE username = ?", (uname,))
            return json_resp({
                "ok": True,
                "message": "Request submitted! Account pending Admin approval from SAI INFOTECH",
                "user": _format_user_row(created),
            }, status=201)
        finally:
            db_reg.close()

    # Login endpoint (public) — supports pbkdf2_sha256 & bcrypt, both 'SAI INFOTECH' and 'saiinfotech', and blocks status != 'approved'
    if path in ("/api/auth/login", "/api/login") and method == "POST":
        try:
            body_json = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
        except Exception:
            return json_resp({"ok": False, "error": "Invalid JSON body."}, status=400)
        raw_user_in = str(body_json.get("username") or "").strip()
        username = normalize_username(raw_user_in)
        password = str(body_json.get("password") or "").strip()
        if not username or not password:
            return json_resp({"ok": False, "error": "Username and password are required."}, status=400)
        db_auth = DBAdapter(direct=False)
        user = None
        try:
            users = db_auth.fetchall("SELECT id, username, password_hash, role, full_name, is_active, status FROM app_users ORDER BY id ASC")
            exact = [u for u in users if str(u.get("username") or "").strip().lower() == raw_user_in.lower()]
            normed = [u for u in users if normalize_username(u.get("username") or "") == username and u not in exact]
            candidates = exact + normed
            user = next((u for u in candidates if verify_password(password, u.get("password_hash") or "")), None)
            if user:
                st = str(user.get("status") or ("approved" if user.get("is_active", True) else "pending")).strip().lower()
                if st != "approved":
                    return json_resp({"ok": False, "error": "Account pending Admin approval. Please contact SAI INFOTECH."}, status=403)
                active = user.get("is_active")
                if active is not None and not bool(active):
                    return json_resp({"ok": False, "error": "Account pending Admin approval. Please contact SAI INFOTECH."}, status=403)
                try:
                    db_auth.execute(
                        "UPDATE app_users SET last_login_at = ? WHERE id = ?",
                        (datetime.now().isoformat(timespec="seconds"), user["id"]),
                    )
                    db_auth.commit()
                except Exception:
                    pass
        finally:
            db_auth.close()
        if not user:
            return json_resp({"ok": False, "error": "Invalid username or password."}, status=401)
        role = str(user.get("role") or "staff").lower()
        full_name = str(user.get("full_name") or "").strip() or ("SAI INFOTECH" if role == "admin" else user["username"])
        token = create_auth_token(user["username"], role)
        return json_resp({
            "ok": True,
            "token": token,
            "username": user["username"],
            "role": role,
            "full_name": full_name,
        })

    if path == "/api/auth/me" and method == "GET":
        info = _auth_identity(headers_lc, query)
        if not info:
            return json_resp({"ok": False, "error": "Not signed in."}, status=401)
        db_me = DBAdapter(direct=False)
        try:
            u_row = db_me.fetchone("SELECT username, full_name, role, status, is_active FROM app_users WHERE LOWER(username) = LOWER(?)", (info["username"],))
            if u_row:
                st = str(u_row.get("status") or ("approved" if u_row.get("is_active", True) else "pending")).lower()
                if st != "approved" or (u_row.get("is_active") is not None and not bool(u_row.get("is_active"))):
                    return json_resp({"ok": False, "error": "Account pending Admin approval. Please contact SAI INFOTECH."}, status=403)
                info = {
                    "username": str(u_row.get("username") or info["username"]),
                    "role": str(u_row.get("role") or info["role"]).lower(),
                    "full_name": str(u_row.get("full_name") or "").strip(),
                }
        finally:
            db_me.close()
        return json_resp({"ok": True, **info})

    # Generic QR PNG generator for product barcode/QR labels
    if path == "/api/qr.png" and method == "GET":
        if not _check_auth(headers_lc, query):
            return json_resp({"ok": False, "error": "Unauthorized."}, status=401)
        txt = str((query.get("text", [""])[0] or "")).strip()
        if not txt:
            return 400, "text/plain", b"Missing text parameter"
        png_bytes = generate_upi_qr_png_bytes(txt)
        if not png_bytes:
            return 500, "text/plain", b"QR generator unavailable"
        return 200, "image/png", png_bytes

    # Dynamic UPI QR PNG endpoint (supports ?amount=...&doc_no=... or token)
    if path == "/api/upi-qr.png" and method == "GET":
        if not _check_auth(headers_lc, query):
            return json_resp({"ok": False, "error": "Unauthorized."}, status=401)
        db_qr = DBAdapter()
        try:
            settings = get_company_settings(db_qr)
        finally:
            db_qr.close()
        amt = float((query.get("amount", ["0"])[0]) or 0)
        doc_no = str(query.get("doc_no", [""])[0] or "")
        q_uid = str(query.get("upi_id", [""])[0] or "").strip()
        if q_uid:
            q_uname = str(query.get("upi_name", [""])[0] or "").strip() or settings.get("upi_name") or settings.get("business_name") or "SAI INFOTECH"
            png_bytes = generate_upi_qr_png_bytes(build_upi_uri(q_uid, q_uname, amt, doc_no))
        else:
            png_bytes = resolve_upi_qr_png_bytes(settings, amount=amt, doc_no=doc_no)
        if not png_bytes:
            return 404, "text/plain", b"UPI QR unavailable"
        return 200, "image/png", png_bytes

    # All other /api/* endpoints require Login Token or API Key
    auth_identity = _auth_identity(headers_lc, query) if path.startswith("/api/") else None
    if path.startswith("/api/") and not auth_identity:
        return json_resp({"ok": False, "error": "Unauthorized. Please sign in."}, status=401)

    payload = {}
    if body_bytes:
        try:
            payload = json.loads(body_bytes.decode("utf-8"))
        except Exception:
            return json_resp({"ok": False, "error": "Invalid JSON body."}, status=400)

    db = DBAdapter()
    try:
        # ---------- USER MANAGEMENT ----------
        if path == "/api/users" and method == "GET":
            rows = db.fetchall("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users ORDER BY id ASC")
            is_admin = str((auth_identity or {}).get("role") or "").lower() == "admin"
            cur_u = str((auth_identity or {}).get("username") or "")
            cur_low = normalize_username(cur_u)
            if is_admin:
                formatted_users = [_format_user_row(r) for r in rows]
                # Sort pending requests first, then approved, then rejected
                formatted_users.sort(
                    key=lambda u: (
                        0 if u.get("status") == "pending" else (1 if u.get("status") == "approved" else 2),
                        int(u.get("id") or 0),
                    )
                )
                pending_count = sum(1 for u in formatted_users if u.get("status") == "pending")
                staff_summary = _compute_staff_billing_summary(db)
            else:
                # Non-admin staff ONLY see their own user record — never other staff/admin users
                formatted_users = [_format_user_row(r) for r in rows if normalize_username(r.get("username") or "") == cur_low]
                pending_count = 0
                staff_summary = []
            return json_resp({
                "ok": True,
                "users": formatted_users,
                "pending_count": pending_count,
                "staff_billing": staff_summary,
                "current_user": cur_u,
                "current_role": str((auth_identity or {}).get("role") or "staff").lower(),
                "can_manage": is_admin,
            })

        if path == "/api/users" and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required to add users."}, status=403)
            raw_user = str(payload.get("username") or "").strip()
            uname = raw_user.lower().replace(" ", "")
            password = str(payload.get("password") or "").strip()
            full_name = str(payload.get("full_name") or "").strip() or format_staff_display_name("", uname)
            role = str(payload.get("role") or "staff").strip().lower()
            if role not in ("admin", "staff"):
                role = "staff"
            if len(uname) < 3 or not re.match(r"^[a-z0-9._-]+$", uname):
                raise ValueError("Username must be at least 3 characters (letters, numbers, ., _, - only; e.g. sai_kiran).")
            password = validate_password_policy(password)
            existing_users = db.fetchall("SELECT id, username FROM app_users")
            if any(normalize_username(u["username"]) == normalize_username(uname) for u in existing_users):
                raise ValueError(f"Username '{uname}' already exists.")
            status_val = str(payload.get("status") or "approved").strip().lower()
            if status_val not in ("approved", "pending", "rejected"):
                status_val = "approved"
            is_act = payload.get("is_active", status_val == "approved") if "is_active" in payload else (status_val == "approved")
            act_val = bool(is_act) if db.kind == "postgres" else (1 if bool(is_act) else 0)
            pw_hash = hash_password(password)
            db.execute(
                "INSERT INTO app_users(username, password_hash, role, full_name, status, is_active) VALUES(?,?,?,?,?,?)",
                (uname, pw_hash, role, full_name, status_val, act_val),
            )
            db.commit()
            created = db.fetchone("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users WHERE username = ?", (uname,))
            return json_resp({"ok": True, "user": _format_user_row(created)}, status=201)

        def _lookup_target_user(ident_val: str):
            raw_id = str(ident_val or "").strip()
            if not raw_id:
                return None
            if raw_id.isdigit() and int(raw_id) > 0:
                row = db.fetchone("SELECT id, username, password_hash, role FROM app_users WHERE id = ?", (int(raw_id),))
                if row:
                    return row
            all_u = db.fetchall("SELECT id, username, password_hash, role FROM app_users ORDER BY id ASC")
            found = next((u for u in all_u if str(u.get("username") or "").strip().lower() == raw_id.lower()), None)
            if not found:
                found = next((u for u in all_u if normalize_username(u.get("username") or "") == normalize_username(raw_id)), None)
            return found

        def _apply_user_password_update(target_row: dict, raw_new_pw: str):
            clean_pw = validate_password_policy(raw_new_pw)
            pw_hash = hash_password(clean_pw)
            t_norm = normalize_username(target_row.get("username") or "")
            if t_norm == DEFAULT_ADMIN_USER:
                for adm in db.fetchall("SELECT id, username FROM app_users ORDER BY id ASC"):
                    if normalize_username(adm.get("username") or "") == DEFAULT_ADMIN_USER:
                        db.execute(
                            "UPDATE app_users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                            (pw_hash, adm["id"]),
                        )
            else:
                db.execute(
                    "UPDATE app_users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (pw_hash, target_row["id"]),
                )
            db.commit()

        if path == "/api/users/reset-password" and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Forbidden: Only Admin (SAI INFOTECH) can reset passwords."}, status=403)
            ident = payload.get("user_id") if (payload.get("user_id") not in (None, "", 0, "0")) else (payload.get("id") if (payload.get("id") not in (None, "", 0, "0")) else payload.get("username"))
            target = _lookup_target_user(str(ident or ""))
            if not target:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            _apply_user_password_update(target, str(payload.get("new_password") or payload.get("password") or ""))
            return json_resp({"ok": True, "username": target["username"]})

        if path == "/api/auth/change-password" and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Forbidden: Only Admin (SAI INFOTECH) can reset passwords."}, status=403)
            sess_u = str((auth_identity or {}).get("username") or "").strip()
            req_target = str(payload.get("username") or sess_u).strip()
            target = _lookup_target_user(req_target)
            if not target:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            _apply_user_password_update(target, str(payload.get("new_password") or payload.get("password") or ""))
            return json_resp({"ok": True, "username": target["username"]})

        if path.startswith("/api/users/") and path.endswith("/approve") and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required."}, status=403)
            uid_s = path[len("/api/users/"):-len("/approve")].strip("/")
            if not uid_s.isdigit():
                return json_resp({"ok": False, "error": "Invalid user id."}, status=400)
            act_val = True if db.kind == "postgres" else 1
            db.execute(
                "UPDATE app_users SET status='approved', is_active=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (act_val, int(uid_s)),
            )
            db.commit()
            updated = db.fetchone("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users WHERE id = ?", (int(uid_s),))
            if not updated:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            return json_resp({"ok": True, "user": _format_user_row(updated)})

        if path.startswith("/api/users/") and path.endswith("/reject") and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required."}, status=403)
            uid_s = path[len("/api/users/"):-len("/reject")].strip("/")
            if not uid_s.isdigit():
                return json_resp({"ok": False, "error": "Invalid user id."}, status=400)
            inact_val = False if db.kind == "postgres" else 0
            db.execute(
                "UPDATE app_users SET status='rejected', is_active=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (inact_val, int(uid_s)),
            )
            db.commit()
            updated = db.fetchone("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users WHERE id = ?", (int(uid_s),))
            if not updated:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            return json_resp({"ok": True, "user": _format_user_row(updated)})

        if path.startswith("/api/users/") and path.endswith("/password") and method == "POST":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Forbidden: Only Admin (SAI INFOTECH) can reset passwords."}, status=403)
            ident = path[len("/api/users/"):-len("/password")].strip("/")
            target = _lookup_target_user(ident)
            if not target:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            _apply_user_password_update(target, str(payload.get("new_password") or payload.get("password") or ""))
            return json_resp({"ok": True, "username": target["username"]})

        if path.startswith("/api/users/") and method in ("PUT", "POST"):
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required to update users."}, status=403)
            uid_s = path[len("/api/users/"):].strip("/")
            if not uid_s.isdigit():
                return json_resp({"ok": False, "error": "Invalid user id."}, status=400)
            target = db.fetchone("SELECT id, username, full_name, role, status, is_active FROM app_users WHERE id = ?", (int(uid_s),))
            if not target:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            t_norm = normalize_username(target["username"])
            cur_norm = normalize_username((auth_identity or {}).get("username") or "")
            role = str(payload.get("role") or target.get("role") or "staff").strip().lower()
            if role not in ("admin", "staff"):
                role = "staff"
            full_name = str(payload.get("full_name") if "full_name" in payload else (target.get("full_name") or "")).strip()
            status_val = str(payload.get("status") if "status" in payload else (target.get("status") or "approved")).strip().lower()
            if status_val not in ("approved", "pending", "rejected"):
                status_val = "approved"
            is_act_bool = bool(payload.get("is_active")) if "is_active" in payload else (status_val == "approved" if "status" in payload else (True if target.get("is_active") is None else bool(target.get("is_active"))))
            if t_norm == DEFAULT_ADMIN_USER:
                role = "admin"
                status_val = "approved"
                is_act_bool = True
            if t_norm == cur_norm and (not is_act_bool or role != "admin" or status_val != "approved"):
                raise ValueError("You cannot disable or demote your own currently signed-in account.")
            act_val = is_act_bool if db.kind == "postgres" else (1 if is_act_bool else 0)
            new_pw = str(payload.get("password") or "").strip()
            if new_pw:
                clean_pw = validate_password_policy(new_pw)
                db.execute(
                    "UPDATE app_users SET full_name=?, role=?, status=?, is_active=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (full_name, role, status_val, act_val, target["id"]),
                )
                _apply_user_password_update(target, clean_pw)
            else:
                db.execute(
                    "UPDATE app_users SET full_name=?, role=?, status=?, is_active=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (full_name, role, status_val, act_val, target["id"]),
                )
                db.commit()
            updated = db.fetchone("SELECT id, username, full_name, role, status, is_active, created_at, updated_at, last_login_at FROM app_users WHERE id = ?", (target["id"],))
            return json_resp({"ok": True, "user": _format_user_row(updated)})

        if path.startswith("/api/users/") and method == "DELETE":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required to delete users."}, status=403)
            uid_s = path[len("/api/users/"):].strip("/")
            if not uid_s.isdigit():
                return json_resp({"ok": False, "error": "Invalid user id."}, status=400)
            target = db.fetchone("SELECT id, username FROM app_users WHERE id = ?", (int(uid_s),))
            if not target:
                return json_resp({"ok": False, "error": "User not found."}, status=404)
            t_norm = normalize_username(target["username"])
            cur_norm = normalize_username((auth_identity or {}).get("username") or "")
            if t_norm == DEFAULT_ADMIN_USER:
                raise ValueError("Primary administrator account cannot be deleted.")
            if t_norm == cur_norm:
                raise ValueError("You cannot delete your own currently signed-in account.")
            db.execute("DELETE FROM app_users WHERE id = ?", (target["id"],))
            db.commit()
            return json_resp({"ok": True})

        # ---------- SETTINGS & UPI QR ----------
        if path == "/api/settings" and method == "GET":
            return json_resp({"ok": True, "settings": get_company_settings(db), "database": db_backend()})

        if path == "/api/settings" and method == "POST":
            cur = get_company_settings(db)
            bname = autocorrect_person_or_company(payload.get("business_name") or cur["business_name"]) or "SAI INFOTECH"
            gstin = str(payload.get("gstin") if payload.get("gstin") is not None else cur["gstin"]).strip().upper()
            addr = str(payload.get("address") if payload.get("address") is not None else cur["address"]).strip()
            phone = str(payload.get("phone") if payload.get("phone") is not None else cur["phone"]).strip()
            email = str(payload.get("email") if payload.get("email") is not None else cur["email"]).strip()
            inv_pre = str(payload.get("invoice_prefix") if payload.get("invoice_prefix") is not None else cur["invoice_prefix"]).strip() or "INV-2026-"
            qtn_pre = str(payload.get("quotation_prefix") if payload.get("quotation_prefix") is not None else cur["quotation_prefix"]).strip() or "QTN-2026-"
            def_gst = float(payload.get("default_gst_rate") if payload.get("default_gst_rate") is not None else cur["default_gst_rate"])
            terms = str(payload.get("terms_and_conditions") if payload.get("terms_and_conditions") is not None else cur["terms_and_conditions"]).strip()

            bank_en = bool(payload.get("bank_details_enabled") if "bank_details_enabled" in payload else cur["bank_details_enabled"])
            bank_name = str(payload.get("bank_name") if payload.get("bank_name") is not None else cur["bank_name"]).strip()
            acc_no = str(payload.get("account_number") if payload.get("account_number") is not None else cur["account_number"]).strip()
            ifsc = str(payload.get("ifsc_code") if payload.get("ifsc_code") is not None else cur["ifsc_code"]).strip().upper()
            branch = str(payload.get("branch") if payload.get("branch") is not None else cur["branch"]).strip()

            upi_en = bool(payload.get("upi_enabled") if "upi_enabled" in payload else cur["upi_enabled"])
            upi_id = str(payload.get("upi_id") if payload.get("upi_id") is not None else cur["upi_id"]).strip()
            upi_name = str(payload.get("upi_name") if payload.get("upi_name") is not None else cur["upi_name"]).strip() or bname
            upi_qr = str(payload.get("upi_qr_base64") if "upi_qr_base64" in payload else cur["upi_qr_base64"]).strip()
            logo_b64 = str(payload.get("logo_base64") if "logo_base64" in payload else cur["logo_base64"]).strip()

            db.execute(
                """UPDATE company_settings SET
                   business_name=?, gstin=?, address=?, phone=?, email=?, invoice_prefix=?, quotation_prefix=?,
                   default_gst_rate=?, terms_and_conditions=?, bank_details_enabled=?, bank_name=?, account_number=?,
                   ifsc_code=?, branch=?, upi_enabled=?, upi_id=?, upi_name=?, upi_qr_base64=?, logo_base64=?, updated_at=CURRENT_TIMESTAMP
                   WHERE id = 1""",
                (
                    bname, gstin, addr, phone, email, inv_pre, qtn_pre, def_gst, terms,
                    bank_en if db.kind == "postgres" else (1 if bank_en else 0),
                    bank_name, acc_no, ifsc, branch,
                    upi_en if db.kind == "postgres" else (1 if upi_en else 0),
                    upi_id, upi_name, upi_qr, logo_b64,
                ),
            )
            db.commit()
            return json_resp({"ok": True, "settings": get_company_settings(db)})

        # ---------- BACKUP JSON EXPORT ----------
        if path == "/api/backup" and method == "GET":
            snap = {
                "exported_at": datetime.now().isoformat(timespec="seconds"),
                "company_settings": get_company_settings(db),
                "customers": db.fetchall("SELECT * FROM customers"),
                "suppliers": db.fetchall("SELECT * FROM suppliers"),
                "products": db.fetchall("SELECT * FROM products"),
                "inventory": db.fetchall("SELECT * FROM inventory"),
                "invoices": [_format_invoice_row(r) for r in db.fetchall("SELECT * FROM invoices ORDER BY id ASC")],
                "quotations": [_format_quotation_row(r) for r in db.fetchall("SELECT * FROM quotations ORDER BY id ASC")],
                "expenses": db.fetchall("SELECT * FROM expenses"),
                "purchases": db.fetchall("SELECT * FROM purchases"),
                "invoice_payments": db.fetchall("SELECT * FROM invoice_payments"),
                "supplier_payments": db.fetchall("SELECT * FROM supplier_payments"),
            }
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("sai_infotech_backup.json", json.dumps(snap, ensure_ascii=False, indent=2, default=str))
            return 200, "application/zip", buf.getvalue()

        # ---------- SUMMARY / DASHBOARD ----------
        if path == "/api/sync/summary" and method == "GET":
            today_str = date.today().strftime("%d-%m-%Y")
            month_str = date.today().strftime("%m-%Y")
            invoices = [_format_invoice_row(r) for r in db.fetchall("SELECT * FROM invoices")]
            payments = db.fetchall("SELECT invoice_no, amount FROM invoice_payments")
            paid_by_inv = {}
            for p in payments:
                paid_by_inv[p["invoice_no"]] = paid_by_inv.get(p["invoice_no"], 0.0) + float(p["amount"] or 0)

            today_sales = 0.0
            today_count = 0
            month_sales = 0.0
            month_count = 0
            all_sales = 0.0
            to_receive = 0.0
            for inv in invoices:
                if inv.get("status") == "CANCELLED":
                    continue
                amt = float(inv["total"] or 0)
                all_sales += amt
                dstr = normalize_date_dmy(inv.get("invoice_date") or "")
                if dstr == today_str:
                    today_sales += amt
                    today_count += 1
                if dmy_month_key(dstr) == month_str:
                    month_sales += amt
                    month_count += 1
                paid = max(float(inv.get("paid_amount") or 0), paid_by_inv.get(inv["invoice_no"], 0.0))
                due = max(0.0, amt - paid)
                to_receive += due

            purchases = db.fetchall("SELECT purchase_date, total, supplier_name FROM purchases")
            sup_pays = db.fetchall("SELECT supplier_name, amount FROM supplier_payments")
            month_purchases = sum(float(p["total"] or 0) for p in purchases if dmy_month_key(p.get("purchase_date") or "") == month_str)
            total_purchases = sum(float(p["total"] or 0) for p in purchases)
            total_sup_paid = sum(float(p["amount"] or 0) for p in sup_pays)
            to_pay = max(0.0, total_purchases - total_sup_paid)

            exps = db.fetchall("SELECT expense_date, amount FROM expenses")
            month_expenses = sum(float(e["amount"] or 0) for e in exps if dmy_month_key(e.get("expense_date") or "") == month_str)
            total_expenses = sum(float(e["amount"] or 0) for e in exps)
            net_profit_month = month_sales - month_purchases - month_expenses

            cust_count = db.fetchone("SELECT COUNT(*) AS c FROM customers")["c"]
            prod_count = db.fetchone("SELECT COUNT(*) AS c FROM products")["c"]
            low_stock = db.fetchone("SELECT COUNT(*) AS c FROM inventory WHERE stock_qty <= reorder_level")["c"]

            is_admin = str((auth_identity or {}).get("role") or "").lower() == "admin"
            pending_users_cnt = 0
            staff_billing = []
            if is_admin:
                try:
                    pending_users_cnt = sum(
                        1 for r in db.fetchall("SELECT status, is_active FROM app_users")
                        if str(r.get("status") or ("approved" if r.get("is_active") else "pending")).strip().lower() == "pending"
                    )
                    staff_billing = _compute_staff_billing_summary(db)
                except Exception:
                    pass

            return json_resp({
                "ok": True,
                "company": get_company_settings(db),
                "database": db_backend(),
                "today": today_str,
                "today_sales": round(today_sales, 2),
                "today_count": today_count,
                "month_sales": round(month_sales, 2),
                "month_count": month_count,
                "month_purchases": round(month_purchases, 2),
                "month_expenses": round(month_expenses, 2),
                "net_profit_month": round(net_profit_month, 2),
                "all_sales": round(all_sales, 2),
                "total_invoices": len(invoices),
                "total_customers": int(cust_count),
                "total_products": int(prod_count),
                "outstanding": round(to_receive, 2),
                "to_receive": round(to_receive, 2),
                "to_pay": round(to_pay, 2),
                "low_stock_count": int(low_stock),
                "total_expenses": round(float(total_expenses or 0), 2),
                "pending_users_count": pending_users_cnt,
                "staff_billing": staff_billing,
            })

        if path == "/api/reports/staff-billing" and method == "GET":
            if str((auth_identity or {}).get("role") or "").lower() != "admin":
                return json_resp({"ok": False, "error": "Admin privileges required for Staff Billing Summary."}, status=403)
            return json_resp({"ok": True, "staff_billing": _compute_staff_billing_summary(db)})

        # ---------- CUSTOMERS ----------
        if path == "/api/customers" and method == "GET":
            q = (query.get("q", [""])[0] or "").strip().lower()
            digits_q = "".join(ch for ch in q if ch.isdigit())
            rows = db.fetchall("SELECT * FROM customers ORDER BY updated_at DESC, id DESC")
            if q:
                rows = [
                    r for r in rows
                    if q in str(r.get("name", "")).lower()
                    or q in str(r.get("phone", "")).lower()
                    or (digits_q and digits_q in str(r.get("phone_key", "")))
                    or q in str(r.get("gstin", "")).lower()
                ]
            return json_resp({"ok": True, "customers": rows})

        if path.startswith("/api/customers/phone/") and method == "GET":
            raw_phone = path[len("/api/customers/phone/"):]
            key = normalize_phone(raw_phone)
            row = db.fetchone("SELECT * FROM customers WHERE phone_key = ?", (key,)) if key else None
            suggestions = []
            digits = "".join(ch for ch in raw_phone if ch.isdigit())
            if len(digits) >= 3:
                all_c = db.fetchall("SELECT * FROM customers ORDER BY updated_at DESC")
                suggestions = [c for c in all_c if digits in "".join(ch for ch in str(c.get("phone") or c.get("phone_key") or "") if ch.isdigit())][:6]
            return json_resp({"ok": True, "found": bool(row), "customer": row, "suggestions": suggestions})

        if path == "/api/customers" and method == "POST":
            phone = str(payload.get("phone") or "").strip()
            name = str(payload.get("name") or "").strip()
            if not phone or not name:
                return json_resp({"ok": False, "error": "Customer phone and name are required."}, status=400)
            key = _upsert_customer(db, phone, name, payload.get("address", ""), payload.get("gstin", ""))
            db.commit()
            saved = db.fetchone("SELECT * FROM customers WHERE phone_key = ?", (key,))
            return json_resp({"ok": True, "customer": saved}, status=201)

        if path.startswith("/api/customers/") and method == "DELETE":
            ident = path[len("/api/customers/"):]
            row = None
            if ident.isdigit():
                row = db.fetchone("SELECT * FROM customers WHERE id = ?", (int(ident),))
            if not row:
                row = db.fetchone("SELECT * FROM customers WHERE phone_key = ?", (normalize_phone(ident),))
            if row:
                _record_tombstone(db, "customer", row["phone_key"])
                db.execute("DELETE FROM customers WHERE id = ?", (row["id"],))
                db.commit()
            return json_resp({"ok": True})

        # ---------- SUPPLIERS ----------
        if path == "/api/suppliers" and method == "GET":
            rows = db.fetchall("SELECT * FROM suppliers ORDER BY name ASC")
            purchases = db.fetchall("SELECT supplier_name, total FROM purchases")
            pays = db.fetchall("SELECT supplier_name, amount FROM supplier_payments")
            pur_map = {}
            pay_map = {}
            for p in purchases:
                k = str(p["supplier_name"] or "").strip().lower()
                pur_map[k] = pur_map.get(k, 0.0) + float(p["total"] or 0)
            for p in pays:
                k = str(p["supplier_name"] or "").strip().lower()
                pay_map[k] = pay_map.get(k, 0.0) + float(p["amount"] or 0)
            for s in rows:
                k = str(s["name"] or "").strip().lower()
                s["total_purchases"] = round(pur_map.get(k, 0.0), 2)
                s["total_paid"] = round(pay_map.get(k, 0.0), 2)
                s["balance"] = round(max(0.0, s["total_purchases"] - s["total_paid"]), 2)
            return json_resp({"ok": True, "suppliers": rows})

        if path == "/api/suppliers" and method == "POST":
            name = autocorrect_person_or_company(payload.get("name") or "")
            if not name:
                return json_resp({"ok": False, "error": "Supplier name is required."}, status=400)
            _clear_tombstone(db, "supplier", name)
            phone = str(payload.get("phone") or "").strip()
            gstin = str(payload.get("gstin") or "").strip().upper()
            addr = autocorrect_address(payload.get("address") or "")
            notes = str(payload.get("notes") or "").strip()
            existing = db.fetchone("SELECT id FROM suppliers WHERE LOWER(name) = LOWER(?)", (name,))
            if existing:
                db.execute(
                    "UPDATE suppliers SET phone=?, gstin=?, address=?, notes=? WHERE id=?",
                    (phone, gstin, addr, notes, existing["id"]),
                )
            else:
                db.execute(
                    "INSERT INTO suppliers(name, phone, gstin, address, notes) VALUES(?,?,?,?,?)",
                    (name, phone, gstin, addr, notes),
                )
            db.commit()
            return json_resp({"ok": True}, status=201)

        if path.startswith("/api/suppliers/") and method == "DELETE":
            ident = path[len("/api/suppliers/"):]
            row = db.fetchone("SELECT * FROM suppliers WHERE id = ?", (int(ident),)) if ident.isdigit() else db.fetchone("SELECT * FROM suppliers WHERE LOWER(name) = LOWER(?)", (ident,))
            if row:
                _record_tombstone(db, "supplier", row["name"])
                db.execute("DELETE FROM suppliers WHERE id = ?", (row["id"],))
                db.commit()
            return json_resp({"ok": True})

        if path == "/api/supplier-payments" and method == "POST":
            sname = autocorrect_person_or_company(payload.get("supplier_name") or "")
            amt = float(payload.get("amount", 0) or 0)
            if not sname or amt <= 0:
                return json_resp({"ok": False, "error": "Supplier name and positive amount are required."}, status=400)
            pdate = normalize_date_dmy(payload.get("payment_date") or "")
            pmode = str(payload.get("payment_mode") or "Cash").strip()
            ref = str(payload.get("reference") or "").strip()
            notes = str(payload.get("notes") or "").strip()
            db.execute(
                "INSERT INTO supplier_payments(supplier_name, payment_date, amount, payment_mode, reference, notes) VALUES(?,?,?,?,?,?)",
                (sname, pdate, amt, pmode, ref, notes),
            )
            db.commit()
            return json_resp({"ok": True}, status=201)

        # ---------- PRODUCTS & INVENTORY ----------
        if path == "/api/products/lookup" and method == "GET":
            raw_code = str((query.get("code", [""])[0] or "")).strip()
            if not raw_code:
                return json_resp({"ok": False, "error": "Provide ?code= parameter."}, status=400)
            prods = db.fetchall("SELECT * FROM products ORDER BY name ASC")
            invs = {str(r["product_name"] or "").lower(): r for r in db.fetchall("SELECT * FROM inventory")}
            for p in prods:
                iv = invs.get(str(p["name"] or "").lower())
                p["stock_qty"] = float(iv["stock_qty"]) if iv else 0.0
                p["reorder_level"] = float(iv["reorder_level"]) if iv else float(p.get("low_stock_threshold") or 5)
            cands = [raw_code]
            if raw_code.startswith("{") and raw_code.endswith("}"):
                try:
                    obj = json.loads(raw_code)
                    if isinstance(obj, dict):
                        for k in ("barcode", "code", "sku", "id", "product_id", "name", "product_name"):
                            v = str(obj.get(k) or "").strip()
                            if v and v not in cands:
                                cands.append(v)
                except Exception:
                    pass
            if "=" in raw_code:
                for m_q in re.findall(r"(?:barcode|code|sku|id|name)=([^&\s]+)", raw_code, re.I):
                    if m_q and m_q not in cands:
                        cands.append(m_q)
            mp = re.match(r"^(?:prod|product|sku|bc)[:/#-]\s*(.+)$", raw_code, re.I)
            if mp and mp.group(1).strip() not in cands:
                cands.append(mp.group(1).strip())
            matched = None
            for cand in cands:
                cl = cand.lower()
                matched = next((p for p in prods if str(p.get("barcode") or "").strip().lower() == cl), None)
                if matched:
                    break
            if not matched:
                for cand in cands:
                    if cand.isdigit():
                        matched = next((p for p in prods if int(p["id"]) == int(cand)), None)
                        if matched:
                            break
            if not matched:
                for cand in cands:
                    cl = cand.lower()
                    matched = next((p for p in prods if str(p.get("name") or "").strip().lower() == cl), None)
                    if matched:
                        break
            if not matched:
                fixed = autocorrect_product_name(cands[0])
                best_nm = find_best_inventory_match(fixed, [p["name"] for p in prods])
                if best_nm:
                    matched = next((p for p in prods if p["name"] == best_nm), None)
            if not matched:
                ql = cands[0].lower()
                subs = [p for p in prods if ql in str(p.get("name") or "").lower() or ql in str(p.get("barcode") or "").lower()]
                if len(subs) == 1:
                    matched = subs[0]
            if not matched:
                return json_resp({"ok": False, "error": f"No product found for code: {raw_code}"}, status=404)
            return json_resp({"ok": True, "product": matched})

        if path == "/api/products" and method == "GET":
            prods = db.fetchall("SELECT * FROM products ORDER BY name ASC")
            invs = {str(r["product_name"] or "").lower(): r for r in db.fetchall("SELECT * FROM inventory")}
            for p in prods:
                iv = invs.get(str(p["name"] or "").lower())
                p["stock_qty"] = float(iv["stock_qty"]) if iv else 0.0
                p["reorder_level"] = float(iv["reorder_level"]) if iv else float(p.get("low_stock_threshold") or 5)
                p["unit_cost"] = float(iv["unit_cost"]) if iv else float(p.get("purchase_price") or 0)
            return json_resp({"ok": True, "products": prods})

        if path == "/api/products" and method == "POST":
            raw_name = str(payload.get("name") or "").strip()
            if not raw_name:
                return json_resp({"ok": False, "error": "Product name is required."}, status=400)
            corrected = autocorrect_product_name(raw_name)
            rate = float(payload.get("last_rate", 0) or 0)
            barcode = str(payload.get("barcode") or "").strip()
            hsn = str(payload.get("hsn_code") or "").strip()
            cat = autocorrect_text(payload.get("category") or "General") or "General"
            unit = str(payload.get("unit") or "pcs").strip() or "pcs"
            pprice = float(payload.get("purchase_price", 0) or 0)
            gst_r = float(payload.get("gst_rate", 18) or 18)
            low_t = float(payload.get("low_stock_threshold", 5) or 5)
            stock_q = payload.get("stock_qty")

            _clear_tombstone(db, "product", corrected)
            pid = payload.get("id")
            existing = db.fetchone("SELECT id FROM products WHERE id = ?", (int(pid),)) if pid else db.fetchone("SELECT id FROM products WHERE LOWER(name) = LOWER(?)", (corrected,))
            if existing:
                db.execute(
                    """UPDATE products SET name=?, last_rate=?, barcode=?, hsn_code=?, category=?, unit=?,
                       purchase_price=?, gst_rate=?, low_stock_threshold=?, updated_at=CURRENT_TIMESTAMP WHERE id=?""",
                    (corrected, rate, barcode, hsn, cat, unit, pprice, gst_r, low_t, existing["id"]),
                )
            else:
                db.execute(
                    """INSERT INTO products(name, last_rate, barcode, hsn_code, category, unit, purchase_price, gst_rate, low_stock_threshold, updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
                    (corrected, rate, barcode, hsn, cat, unit, pprice, gst_r, low_t),
                )

            inv_ex = db.fetchone("SELECT id, stock_qty FROM inventory WHERE LOWER(product_name) = LOWER(?)", (corrected,))
            if inv_ex:
                new_q = float(stock_q) if stock_q is not None else float(inv_ex["stock_qty"] or 0)
                db.execute(
                    "UPDATE inventory SET stock_qty=?, reorder_level=?, unit=?, unit_cost=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (new_q, low_t, unit, pprice, inv_ex["id"]),
                )
            else:
                db.execute(
                    "INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                    (corrected, float(stock_q or 0), low_t, unit, pprice),
                )
            db.commit()
            saved = db.fetchone("SELECT * FROM products WHERE LOWER(name) = LOWER(?)", (corrected,))
            return json_resp({"ok": True, "product": saved}, status=201)

        if path.startswith("/api/products/") and method == "DELETE":
            ident = path[len("/api/products/"):]
            row = db.fetchone("SELECT * FROM products WHERE id = ?", (int(ident),)) if ident.isdigit() else db.fetchone("SELECT * FROM products WHERE LOWER(name) = LOWER(?)", (ident,))
            if row:
                _record_tombstone(db, "product", row["name"])
                db.execute("DELETE FROM inventory WHERE LOWER(product_name) = LOWER(?)", (row["name"],))
                db.execute("DELETE FROM products WHERE id = ?", (row["id"],))
                db.commit()
            return json_resp({"ok": True})

        if path == "/api/inventory" and method == "GET":
            rows = db.fetchall("SELECT * FROM inventory ORDER BY product_name ASC")
            return json_resp({"ok": True, "inventory": rows})

        if path == "/api/inventory" and method == "POST":
            raw_pname = str(payload.get("product_name") or "").strip()
            if not raw_pname:
                return json_resp({"ok": False, "error": "Product name is required."}, status=400)
            pname = _resolve_or_create_product(db, raw_pname)
            mode = str(payload.get("mode") or "SET_EXACT").upper()
            delta = float(payload.get("stock_qty", 0) or 0)
            reorder = float(payload.get("reorder_level", 5) or 5)
            unit = str(payload.get("unit") or "pcs").strip() or "pcs"
            unit_cost = float(payload.get("unit_cost", 0) or 0)

            existing = db.fetchone("SELECT id, stock_qty FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
            if existing:
                cur_q = float(existing["stock_qty"] or 0)
                if mode == "ADD":
                    qty = cur_q + delta
                elif mode == "DEDUCT":
                    qty = max(0.0, cur_q - delta)
                else:
                    qty = max(0.0, delta)
                db.execute(
                    "UPDATE inventory SET stock_qty=?, reorder_level=?, unit=?, unit_cost=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (qty, reorder, unit, unit_cost, existing["id"]),
                )
            else:
                qty = max(0.0, delta)
                db.execute(
                    "INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                    (pname, qty, reorder, unit, unit_cost),
                )
            db.commit()
            return json_resp({"ok": True})

        # ---------- PURCHASES ----------
        if path == "/api/purchases" and method == "GET":
            rows = db.fetchall("SELECT * FROM purchases ORDER BY id DESC")
            return json_resp({"ok": True, "purchases": rows})

        if path == "/api/purchases" and method == "POST":
            sname = autocorrect_person_or_company(payload.get("supplier_name") or "")
            pname_raw = str(payload.get("product_name") or "").strip()
            qty = float(payload.get("quantity", 0) or 0)
            ucost = float(payload.get("unit_cost", 0) or 0)
            if not sname or not pname_raw or qty <= 0:
                return json_resp({"ok": False, "error": "Supplier, product, and positive quantity are required."}, status=400)
            pname = _resolve_or_create_product(db, pname_raw, purchase_price=ucost, initial_stock=0)
            pno = str(payload.get("purchase_no") or "").strip() or _next_doc_no(db, "purchases", "purchase_no", "PUR-2026-")
            pdate = normalize_date_dmy(payload.get("purchase_date") or "")
            tot = round(qty * ucost, 2)
            db.execute(
                """INSERT INTO purchases(purchase_no, purchase_date, supplier_name, supplier_phone, supplier_gstin,
                   product_name, quantity, unit_cost, total, payment_mode, notes) VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    pno, pdate, sname, str(payload.get("supplier_phone") or ""), str(payload.get("supplier_gstin") or "").upper(),
                    pname, qty, ucost, tot, str(payload.get("payment_mode") or "Cash"), str(payload.get("notes") or ""),
                ),
            )
            db.execute(
                "UPDATE inventory SET stock_qty = stock_qty + ?, unit_cost = CASE WHEN ? > 0 THEN ? ELSE unit_cost END, updated_at = CURRENT_TIMESTAMP WHERE LOWER(product_name) = LOWER(?)",
                (qty, ucost, ucost, pname),
            )
            db.commit()
            return json_resp({"ok": True, "purchase_no": pno}, status=201)

        # ---------- INVOICES ----------
        if path == "/api/invoices/next-number" and method == "GET":
            settings = get_company_settings(db)
            return json_resp({"ok": True, "invoice_no": _next_doc_no(db, "invoices", "invoice_no", settings.get("invoice_prefix") or "INV-2026-")})

        if path == "/api/invoices" and method == "GET":
            q = (query.get("q", [""])[0] or "").strip().lower()
            rows = db.fetchall("SELECT * FROM invoices ORDER BY id DESC")
            formatted = [_format_invoice_row(r) for r in rows]
            if q:
                formatted = [
                    r for r in formatted
                    if q in str(r.get("invoice_no", "")).lower()
                    or q in str(r.get("customer", "")).lower()
                    or q in str(r.get("customer_phone", "")).lower()
                    or q in str(r.get("invoice_date", "")).lower()
                ]
            return json_resp({"ok": True, "invoices": formatted})

        if path == "/api/invoices" and method == "POST":
            saved = _save_invoice_record(db, payload, from_sync=False, auth_identity=auth_identity)
            db.commit()
            return json_resp({"ok": True, "invoice": saved}, status=201)

        if path.startswith("/api/invoices/") and path.endswith("/cancel") and method == "POST":
            inv_no = path[len("/api/invoices/"):-len("/cancel")]
            row = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
            if not row:
                return json_resp({"ok": False, "error": "Invoice not found."}, status=404)
            formatted = _format_invoice_row(row)
            if formatted.get("status") != "CANCELLED":
                for it in formatted.get("items", []):
                    pname = str(it.get("description") or "").strip()
                    qty = float(it.get("qty") or 0)
                    if pname and qty > 0:
                        db.execute(
                            "UPDATE inventory SET stock_qty = stock_qty + ?, updated_at = CURRENT_TIMESTAMP WHERE LOWER(product_name) = LOWER(?)",
                            (qty, pname),
                        )
                notes = str(row.get("notes") or "").strip()
                if "[CANCELLED]" not in notes.upper():
                    notes = ("[CANCELLED] " + notes).strip()
                db.execute(
                    "UPDATE invoices SET status='CANCELLED', payment_status='CANCELLED', notes=?, updated_at=CURRENT_TIMESTAMP WHERE invoice_no=?",
                    (notes, inv_no),
                )
                db.commit()
            saved = _format_invoice_row(db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,)))
            return json_resp({"ok": True, "invoice": saved})

        if path.startswith("/api/invoices/") and method == "GET":
            inv_no = path[len("/api/invoices/"):]
            row = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
            if not row:
                return json_resp({"ok": False, "error": "Invoice not found."}, status=404)
            return json_resp({"ok": True, "invoice": _format_invoice_row(row)})

        if path.startswith("/api/invoices/") and method == "DELETE":
            inv_no = path[len("/api/invoices/"):]
            row = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
            if row:
                _record_tombstone(db, "invoice", inv_no)
                db.execute("DELETE FROM invoice_payments WHERE invoice_no = ?", (inv_no,))
                db.execute("DELETE FROM invoices WHERE invoice_no = ?", (inv_no,))
                db.commit()
            return json_resp({"ok": True})

        # ---------- QUOTATIONS ----------
        if path == "/api/quotations/next-number" and method == "GET":
            settings = get_company_settings(db)
            return json_resp({"ok": True, "quotation_no": _next_doc_no(db, "quotations", "quotation_no", settings.get("quotation_prefix") or "QTN-2026-")})

        if path == "/api/quotations" and method == "GET":
            q = (query.get("q", [""])[0] or "").strip().lower()
            rows = db.fetchall("SELECT * FROM quotations ORDER BY id DESC")
            formatted = [_format_quotation_row(r) for r in rows]
            if q:
                formatted = [
                    r for r in formatted
                    if q in str(r.get("quotation_no", "")).lower()
                    or q in str(r.get("customer", "")).lower()
                    or q in str(r.get("customer_phone", "")).lower()
                ]
            return json_resp({"ok": True, "quotations": formatted})

        if path == "/api/quotations" and method == "POST":
            saved = _save_quotation_record(db, payload, from_sync=False)
            db.commit()
            return json_resp({"ok": True, "quotation": saved}, status=201)

        if path.startswith("/api/quotations/") and path.endswith("/status") and method == "POST":
            q_no = path[len("/api/quotations/"):-len("/status")]
            st = str(payload.get("status") or "PENDING").strip().upper()
            db.execute("UPDATE quotations SET status=?, updated_at=CURRENT_TIMESTAMP WHERE quotation_no=?", (st, q_no))
            db.commit()
            return json_resp({"ok": True})

        if path.startswith("/api/quotations/") and path.endswith("/convert") and method == "POST":
            q_no = path[len("/api/quotations/"):-len("/convert")]
            row = db.fetchone("SELECT * FROM quotations WHERE quotation_no = ?", (q_no,))
            if not row:
                return json_resp({"ok": False, "error": "Quotation not found."}, status=404)
            q = _format_quotation_row(row)
            is_gst = "non" not in str(q.get("tax_mode") or "").lower() and float(q.get("gst") or 0) > 0
            inv_payload = {
                "customer": q["customer"],
                "customer_address": q.get("customer_address") or "",
                "customer_phone": q.get("customer_phone") or "",
                "customer_gstin": q.get("customer_gstin") or "",
                "bill_type": "GST Invoice" if is_gst else "Non-GST Bill",
                "tax_mode": q.get("tax_mode") if is_gst else "Intra-state (CGST + SGST)",
                "payment_mode": payload.get("payment_mode") or "Cash",
                "discount_amount": q.get("discount_amount") or 0,
                "items": q.get("items") or [],
                "notes": f"Converted from {q_no}",
            }
            saved_inv = _save_invoice_record(db, inv_payload, from_sync=False, auth_identity=auth_identity)
            db.execute("UPDATE quotations SET status='CONVERTED', updated_at=CURRENT_TIMESTAMP WHERE quotation_no=?", (q_no,))
            db.commit()
            return json_resp({"ok": True, "invoice": saved_inv}, status=201)

        if path.startswith("/api/quotations/") and method == "DELETE":
            q_no = path[len("/api/quotations/"):]
            row = db.fetchone("SELECT * FROM quotations WHERE quotation_no = ?", (q_no,))
            if row:
                _record_tombstone(db, "quotation", q_no)
                db.execute("DELETE FROM quotations WHERE quotation_no = ?", (q_no,))
                db.commit()
            return json_resp({"ok": True})

        # ---------- OUTSTANDING & PAYMENTS ----------
        if path == "/api/outstanding" and method == "GET":
            invoices = [_format_invoice_row(r) for r in db.fetchall("SELECT * FROM invoices ORDER BY id DESC")]
            payments = db.fetchall("SELECT invoice_no, amount FROM invoice_payments")
            paid_map = {}
            for p in payments:
                paid_map[p["invoice_no"]] = paid_map.get(p["invoice_no"], 0.0) + float(p["amount"] or 0)
            items = []
            for inv in invoices:
                if inv.get("status") == "CANCELLED":
                    continue
                total = float(inv["total"] or 0)
                paid = round(max(float(inv.get("paid_amount") or 0), paid_map.get(inv["invoice_no"], 0.0)), 2)
                balance = round(max(0.0, total - paid), 2)
                if balance > 0.009 or str(inv.get("payment_mode", "")).lower() == "credit":
                    items.append({**inv, "paid": paid, "balance": balance})
            return json_resp({"ok": True, "outstanding": items})

        if path == "/api/payments" and method == "POST":
            inv_no = str(payload.get("invoice_no") or "").strip()
            amount = float(payload.get("amount", 0) or 0)
            if not inv_no or amount <= 0:
                return json_resp({"ok": False, "error": "Valid invoice_no and positive amount are required."}, status=400)
            pdate = normalize_date_dmy(payload.get("payment_date") or "")
            pmode = str(payload.get("payment_mode") or "Cash").strip()
            ref = str(payload.get("reference") or "").strip()
            notes = str(payload.get("notes") or "").strip()
            db.execute(
                "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, reference, notes) VALUES(?,?,?,?,?,?)",
                (inv_no, pdate, amount, pmode, ref, notes),
            )
            inv = db.fetchone("SELECT total, paid_amount FROM invoices WHERE invoice_no = ?", (inv_no,))
            if inv:
                new_paid = round(float(inv.get("paid_amount") or 0) + amount, 2)
                tot = float(inv.get("total") or 0)
                st = "PAID" if new_paid >= tot - 0.01 else "PARTIAL"
                db.execute("UPDATE invoices SET paid_amount=?, payment_status=?, updated_at=CURRENT_TIMESTAMP WHERE invoice_no=?", (new_paid, st, inv_no))
            db.commit()
            return json_resp({"ok": True}, status=201)

        # ---------- EXPENSES ----------
        if path == "/api/expenses" and method == "GET":
            rows = db.fetchall("SELECT * FROM expenses ORDER BY id DESC")
            return json_resp({"ok": True, "expenses": rows})

        if path == "/api/expenses" and method == "POST":
            cat = autocorrect_text(payload.get("category") or "General") or "General"
            amt = float(payload.get("amount", 0) or 0)
            if amt <= 0:
                return json_resp({"ok": False, "error": "Expense amount must be positive."}, status=400)
            edate = normalize_date_dmy(payload.get("expense_date") or "")
            desc = autocorrect_text(payload.get("description") or "")
            pmode = str(payload.get("payment_mode") or "Cash").strip()
            notes = autocorrect_text(payload.get("notes") or "")
            _clear_tombstone(db, "expense", _expense_fingerprint(edate, cat, desc, amt))
            db.execute(
                "INSERT INTO expenses(expense_date, category, description, amount, payment_mode, notes) VALUES(?,?,?,?,?,?)",
                (edate, cat, desc, amt, pmode, notes),
            )
            db.commit()
            return json_resp({"ok": True}, status=201)

        if path.startswith("/api/expenses/") and method == "DELETE":
            eid = path[len("/api/expenses/"):]
            if eid.isdigit():
                row = db.fetchone("SELECT * FROM expenses WHERE id = ?", (int(eid),))
                if row:
                    _record_tombstone(db, "expense", _expense_fingerprint(row["expense_date"], row["category"], row["description"], row["amount"]))
                    db.execute("DELETE FROM expenses WHERE id = ?", (row["id"],))
                    db.commit()
            return json_resp({"ok": True})

        # ---------- BIDIRECTIONAL SYNC (PC <-> CLOUD <-> MOBILE) ----------
        if path == "/api/sync/pull" and method == "GET":
            return json_resp({
                "ok": True,
                "server_time": datetime.now().isoformat(timespec="seconds"),
                "company_settings": get_company_settings(db),
                "deleted_records": db.fetchall("SELECT entity_type, record_key, deleted_at FROM deleted_records"),
                "customers": db.fetchall("SELECT phone_key, phone, name, address, gstin, updated_at FROM customers"),
                "products": db.fetchall("SELECT name, last_rate, barcode, hsn_code, category, unit, purchase_price, gst_rate, low_stock_threshold, updated_at FROM products"),
                "invoices": [_format_invoice_row(r) for r in db.fetchall("SELECT * FROM invoices ORDER BY id ASC")],
                "quotations": [_format_quotation_row(r) for r in db.fetchall("SELECT * FROM quotations ORDER BY id ASC")],
                "inventory": db.fetchall("SELECT product_name, stock_qty, reorder_level, unit, unit_cost, updated_at FROM inventory"),
                "invoice_payments": db.fetchall("SELECT invoice_no, payment_date, amount, payment_mode, reference, notes FROM invoice_payments"),
                "purchases": db.fetchall("SELECT purchase_no, purchase_date, supplier_name, supplier_phone, supplier_gstin, product_name, quantity, unit_cost, total, payment_mode, notes FROM purchases"),
                "suppliers": db.fetchall("SELECT name, phone, gstin, address, notes FROM suppliers"),
                "supplier_payments": db.fetchall("SELECT supplier_name, payment_date, amount, payment_mode, reference, notes FROM supplier_payments"),
                "expenses": db.fetchall("SELECT id, expense_date, category, description, amount, payment_mode, notes FROM expenses"),
            })

        if path == "/api/sync/push" and method == "POST":
            counts = {"customers": 0, "products": 0, "invoices": 0, "quotations": 0, "inventory": 0, "invoice_payments": 0, "purchases": 0, "suppliers": 0, "expenses": 0, "deletes": 0}

            for d in payload.get("deleted_records", []) or []:
                et = str(d.get("entity_type") or "").strip().lower()
                rk = str(d.get("record_key") or "").strip().lower()
                if not et or not rk:
                    continue
                _record_tombstone(db, et, rk)
                if et == "customer":
                    db.execute("DELETE FROM customers WHERE phone_key = ?", (rk,))
                elif et == "product":
                    db.execute("DELETE FROM products WHERE LOWER(name) = LOWER(?)", (rk,))
                    db.execute("DELETE FROM inventory WHERE LOWER(product_name) = LOWER(?)", (rk,))
                elif et == "supplier":
                    db.execute("DELETE FROM suppliers WHERE LOWER(name) = LOWER(?)", (rk,))
                elif et == "invoice":
                    db.execute("DELETE FROM invoices WHERE LOWER(invoice_no) = LOWER(?)", (rk,))
                    db.execute("DELETE FROM invoice_payments WHERE LOWER(invoice_no) = LOWER(?)", (rk,))
                elif et == "quotation":
                    db.execute("DELETE FROM quotations WHERE LOWER(quotation_no) = LOWER(?)", (rk,))
                counts["deletes"] += 1

            for c in payload.get("customers", []) or []:
                if _upsert_customer(db, c.get("phone") or c.get("phone_key", ""), c.get("name", ""), c.get("address", ""), c.get("gstin", "")):
                    counts["customers"] += 1

            for p in payload.get("products", []) or []:
                if str(p.get("name", "")).strip():
                    _resolve_or_create_product(
                        db, p["name"], last_rate=float(p.get("last_rate", 0) or 0),
                        barcode=str(p.get("barcode") or ""), hsn_code=str(p.get("hsn_code") or ""),
                        category=str(p.get("category") or "General"), unit=str(p.get("unit") or "pcs"),
                        purchase_price=float(p.get("purchase_price", 0) or 0),
                        gst_rate=float(p.get("gst_rate", 18) or 18),
                        low_stock_threshold=float(p.get("low_stock_threshold", 5) or 5),
                    )
                    counts["products"] += 1

            for inv in payload.get("invoices", []) or []:
                if str(inv.get("invoice_no", "")).strip() and str(inv.get("customer", "")).strip():
                    _save_invoice_record(db, inv, from_sync=True)
                    counts["invoices"] += 1

            for qtn in payload.get("quotations", []) or []:
                if str(qtn.get("quotation_no", "")).strip() and str(qtn.get("customer", "")).strip():
                    _save_quotation_record(db, qtn, from_sync=True)
                    counts["quotations"] += 1

            for it in payload.get("inventory", []) or []:
                pname = str(it.get("product_name", "")).strip()
                if not pname:
                    continue
                existing = db.fetchone("SELECT id FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
                if existing:
                    db.execute(
                        "UPDATE inventory SET stock_qty=?, reorder_level=?, unit=?, unit_cost=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                        (float(it.get("stock_qty", 0) or 0), float(it.get("reorder_level", 5) or 5), it.get("unit") or "pcs", float(it.get("unit_cost", 0) or 0), existing["id"]),
                    )
                else:
                    db.execute(
                        "INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                        (pname, float(it.get("stock_qty", 0) or 0), float(it.get("reorder_level", 5) or 5), it.get("unit") or "pcs", float(it.get("unit_cost", 0) or 0)),
                    )
                counts["inventory"] += 1

            for pay in payload.get("invoice_payments", []) or []:
                inv_no = str(pay.get("invoice_no", "")).strip()
                pdate = str(pay.get("payment_date", "")).strip()
                amt = float(pay.get("amount", 0) or 0)
                pmode = str(pay.get("payment_mode", "")).strip()
                ref = str(pay.get("reference", "")).strip()
                notes = str(pay.get("notes", "")).strip()
                if not inv_no or amt <= 0:
                    continue
                dup = db.fetchone(
                    "SELECT id FROM invoice_payments WHERE invoice_no=? AND payment_date=? AND ABS(amount - ?) < 0.01 AND payment_mode=? AND notes=?",
                    (inv_no, pdate, amt, pmode, notes),
                )
                if not dup:
                    db.execute(
                        "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, reference, notes) VALUES(?,?,?,?,?,?)",
                        (inv_no, pdate, amt, pmode, ref, notes),
                    )
                    counts["invoice_payments"] += 1

            for s in payload.get("suppliers", []) or []:
                sname = autocorrect_person_or_company(s.get("name", ""))
                if not sname:
                    continue
                _clear_tombstone(db, "supplier", sname)
                existing = db.fetchone("SELECT id FROM suppliers WHERE LOWER(name) = LOWER(?)", (sname,))
                if existing:
                    db.execute(
                        "UPDATE suppliers SET phone=?, gstin=?, address=?, notes=? WHERE id=?",
                        (s.get("phone", ""), s.get("gstin", ""), s.get("address", ""), s.get("notes", ""), existing["id"]),
                    )
                else:
                    db.execute(
                        "INSERT INTO suppliers(name, phone, gstin, address, notes) VALUES(?,?,?,?,?)",
                        (sname, s.get("phone", ""), s.get("gstin", ""), s.get("address", ""), s.get("notes", "")),
                    )
                counts["suppliers"] += 1

            for pur in payload.get("purchases", []) or []:
                pno = str(pur.get("purchase_no", "")).strip()
                if not pno:
                    continue
                existing = db.fetchone("SELECT id FROM purchases WHERE purchase_no = ?", (pno,))
                if not existing:
                    db.execute(
                        """INSERT INTO purchases(purchase_no, purchase_date, supplier_name, supplier_phone, supplier_gstin,
                           product_name, quantity, unit_cost, total, payment_mode, notes)
                           VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                        (
                            pno, pur.get("purchase_date", ""), pur.get("supplier_name", ""),
                            pur.get("supplier_phone", ""), pur.get("supplier_gstin", ""),
                            pur.get("product_name", ""), float(pur.get("quantity", 0) or 0),
                            float(pur.get("unit_cost", 0) or 0), float(pur.get("total", 0) or 0),
                            pur.get("payment_mode", "Cash"), pur.get("notes", ""),
                        ),
                    )
                    counts["purchases"] += 1

            for ex in payload.get("expenses", []) or []:
                edate = str(ex.get("expense_date", "")).strip()
                cat = str(ex.get("category", "")).strip()
                desc = str(ex.get("description", "")).strip()
                amt = float(ex.get("amount", 0) or 0)
                pmode = str(ex.get("payment_mode", "Cash")).strip()
                notes = str(ex.get("notes", "")).strip()
                if not edate or amt <= 0:
                    continue
                dup = db.fetchone(
                    "SELECT id FROM expenses WHERE expense_date=? AND category=? AND description=? AND ABS(amount - ?) < 0.01 AND payment_mode=?",
                    (edate, cat, desc, amt, pmode),
                )
                if not dup:
                    db.execute(
                        "INSERT INTO expenses(expense_date, category, description, amount, payment_mode, notes) VALUES(?,?,?,?,?,?)",
                        (edate, cat, desc, amt, pmode, notes),
                    )
                    counts["expenses"] += 1

            db.commit()
            return json_resp({"ok": True, "synced": counts})

        return json_resp({"ok": False, "error": f"Not found: {method} {path}"}, status=404)
    except ValueError as ve:
        db.rollback()
        return json_resp({"ok": False, "error": str(ve)}, status=400)
    except Exception as exc:
        db.rollback()
        return json_resp({"ok": False, "error": str(exc)}, status=500)
    finally:
        db.close()

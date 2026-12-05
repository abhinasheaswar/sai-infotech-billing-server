import ast
import base64
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qs

DEFAULT_ADMIN_USER = "saiinfotech"
DEFAULT_ADMIN_HASH = "pbkdf2_sha256$200000$sai2026authsalt9f3a$ee93eee119ca4aece1ebea6f23bd862e30a368ede24435adfb93fb6d21f6bdbc"

COMPANY = {
    "name": "SAI INFOTECH",
    "address": "TC 71/2902, Sree Chithra Road, Vivekananda St, Aryasala, Thiruvananthapuram, Kerala - 695036",
    "phone": "9496056605",
    "gstin": "32GDEPR4446G1ZH",
    "gst_rate": 18.0,
}

BASE_DIR = Path(__file__).resolve().parent


def _load_dotenv_files():
    """Load .env.local then .env from server/ without overriding real environment variables."""
    for fname in (".env.local", ".env"):
        fpath = BASE_DIR / fname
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


def hash_password(password: str) -> str:
    salt = secrets.token_hex(12)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200000).hex()
    return f"pbkdf2_sha256$200000${salt}${dk}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algo, iters_s, salt, expected = str(stored_hash).split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", str(password).encode("utf-8"), salt.encode("utf-8"), int(iters_s)).hex()
        return hmac.compare_digest(dk, expected)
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


def normalize_phone(value) -> str:
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    return digits[-10:] if len(digits) >= 10 else digits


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


def serialize_items(items) -> str:
    parsed = parse_items(items)
    clean = []
    for it in parsed:
        if not isinstance(it, dict):
            continue
        desc = str(it.get("description", "")).strip()
        qty = float(it.get("qty", 0) or 0)
        rate = float(it.get("rate", 0) or 0)
        amount = float(it.get("amount", round(qty * rate, 2)) or 0)
        clean.append({
            "description": desc,
            "qty": qty,
            "rate": rate,
            "amount": round(amount, 2),
        })
    return json.dumps(clean, ensure_ascii=False)


class DBAdapter:
    """Unified lightweight DB wrapper for Neon Lakebase Postgres (pooled/direct) and SQLite fallback."""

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


def init_db(force: bool = False):
    global _SCHEMA_READY
    if _SCHEMA_READY and not force:
        return
    # Per neon-postgres best practices, use the direct (unpooled) connection for schema/DDL setup.
    db = DBAdapter(direct=True)
    try:
        pk = "SERIAL PRIMARY KEY" if db.kind == "postgres" else "INTEGER PRIMARY KEY AUTOINCREMENT"
        ts = "TIMESTAMP DEFAULT CURRENT_TIMESTAMP" if db.kind == "postgres" else "TEXT DEFAULT CURRENT_TIMESTAMP"
        real = "DOUBLE PRECISION" if db.kind == "postgres" else "REAL"

        statements = [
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
                updated_at {ts}
            )""",
            f"""CREATE TABLE IF NOT EXISTS products(
                id {pk},
                name TEXT UNIQUE NOT NULL,
                last_rate {real} DEFAULT 0,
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
                reorder_level {real} NOT NULL DEFAULT 0,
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
        # Seed default admin user if not already present (preserves any later password change)
        db.execute(
            "INSERT INTO app_users(username, password_hash, role) VALUES(?, ?, ?) ON CONFLICT(username) DO NOTHING",
            (DEFAULT_ADMIN_USER, DEFAULT_ADMIN_HASH, "admin"),
        )
        db.commit()
        _SCHEMA_READY = True
    finally:
        db.close()


def _upsert_customer(db: DBAdapter, phone: str, name: str, address: str = "", gstin: str = ""):
    key = normalize_phone(phone)
    if not key:
        return None
    db.execute(
        """INSERT INTO customers(phone_key, phone, name, address, gstin, updated_at)
           VALUES(?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
           ON CONFLICT(phone_key) DO UPDATE SET
               phone = excluded.phone,
               name = CASE WHEN excluded.name <> '' THEN excluded.name ELSE customers.name END,
               address = CASE WHEN excluded.address <> '' THEN excluded.address ELSE customers.address END,
               gstin = CASE WHEN excluded.gstin <> '' THEN excluded.gstin ELSE customers.gstin END,
               updated_at = CURRENT_TIMESTAMP""",
        (key, str(phone or "").strip(), str(name or "").strip(), str(address or "").strip(), str(gstin or "").strip()),
    )
    return key


def _upsert_product(db: DBAdapter, name: str, last_rate: float):
    clean = str(name or "").strip()
    if not clean:
        return
    # Case-insensitive check so "Mouse" and "mouse" don't duplicate
    existing = db.fetchone("SELECT id, name FROM products WHERE LOWER(name) = LOWER(?)", (clean,))
    if existing:
        db.execute(
            "UPDATE products SET last_rate = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (float(last_rate or 0), existing["id"]),
        )
    else:
        db.execute(
            "INSERT INTO products(name, last_rate, updated_at) VALUES(?, ?, CURRENT_TIMESTAMP)",
            (clean, float(last_rate or 0)),
        )


def _next_invoice_no(db: DBAdapter) -> str:
    year = date.today().strftime("%y")
    prefix = f"SAI-{year}-"
    rows = db.fetchall("SELECT invoice_no FROM invoices WHERE invoice_no LIKE ?", (f"{prefix}%",))
    max_seq = 0
    for r in rows:
        try:
            seq = int(str(r["invoice_no"]).split("-")[-1])
            if seq > max_seq:
                max_seq = seq
        except Exception:
            continue
    return f"{prefix}{max_seq + 1:04d}"


def _format_invoice_row(row: dict) -> dict:
    out = dict(row)
    out["items"] = parse_items(row.get("items"))
    for k in ("subtotal", "gst", "total", "tax_rate", "discount_pct", "discount_amount"):
        if k in out and out[k] is not None:
            out[k] = round(float(out[k]), 2)
    if "updated_at" in out and out["updated_at"] is not None:
        out["updated_at"] = str(out["updated_at"])
    return out


def _save_invoice_record(db: DBAdapter, payload: dict, from_sync: bool = False) -> dict:
    inv_no = str(payload.get("invoice_no") or "").strip() or _next_invoice_no(db)
    inv_date = str(payload.get("invoice_date") or date.today().strftime("%d-%m-%Y")).strip()
    customer = str(payload.get("customer") or "").strip()
    if not customer:
        raise ValueError("Customer name is required.")

    items = parse_items(payload.get("items"))
    if not items and not from_sync:
        raise ValueError("At least one invoice item is required.")

    bill_type = str(payload.get("bill_type") or "GST Invoice").strip()
    payment_mode = str(payload.get("payment_mode") or "Cash").strip()
    tax_mode = str(payload.get("tax_mode") or "Intra-state (CGST + SGST)").strip()
    tax_rate = float(payload.get("tax_rate", COMPANY["gst_rate"]) or 0)
    discount_pct = float(payload.get("discount_pct", 0) or 0)

    # Calculate totals if not already provided
    if payload.get("total") is not None and from_sync:
        subtotal = round(float(payload.get("subtotal", 0) or 0), 2)
        discount_amount = round(float(payload.get("discount_amount", 0) or 0), 2)
        gst = round(float(payload.get("gst", 0) or 0), 2)
        total = round(float(payload.get("total", 0) or 0), 2)
    else:
        subtotal = round(sum(float(it.get("qty", 0) or 0) * float(it.get("rate", 0) or 0) for it in items), 2)
        discount_amount = round(subtotal * discount_pct / 100.0, 2)
        taxable = max(0.0, round(subtotal - discount_amount, 2))
        gst = round(taxable * tax_rate / 100.0, 2) if bill_type.lower().startswith("gst") else 0.0
        total = round(taxable + gst, 2)

    existing = db.fetchone("SELECT id FROM invoices WHERE invoice_no = ?", (inv_no,))
    if existing and not from_sync:
        raise ValueError(f"Invoice {inv_no} already exists.")

    items_json = serialize_items(items)
    cust_addr = str(payload.get("customer_address") or "").strip()
    cust_phone = str(payload.get("customer_phone") or "").strip()
    cust_gstin = str(payload.get("customer_gstin") or "").strip()
    notes = str(payload.get("notes") or "").strip()

    if not from_sync:
        # Deduct tracked inventory if present
        requested = {}
        for it in items:
            pname = str(it.get("description", "")).strip()
            if pname:
                requested[pname] = requested.get(pname, 0.0) + float(it.get("qty", 0) or 0)
        for pname, needed in requested.items():
            stock = db.fetchone("SELECT id, stock_qty, unit FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
            if stock and float(stock["stock_qty"]) < needed:
                raise ValueError(
                    f"Insufficient stock for {pname}. Available: {stock['stock_qty']} {stock['unit']}, required: {needed}."
                )
        for pname, needed in requested.items():
            db.execute(
                "UPDATE inventory SET stock_qty = stock_qty - ?, updated_at = CURRENT_TIMESTAMP WHERE LOWER(product_name) = LOWER(?)",
                (needed, pname),
            )

    if existing:
        db.execute(
            """UPDATE invoices SET
                invoice_date=?, customer=?, customer_address=?, customer_phone=?, customer_gstin=?,
                bill_type=?, payment_mode=?, subtotal=?, gst=?, total=?, notes=?, items=?,
                tax_rate=?, tax_mode=?, discount_pct=?, discount_amount=?, updated_at=CURRENT_TIMESTAMP
               WHERE invoice_no=?""",
            (
                inv_date, customer, cust_addr, cust_phone, cust_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items_json,
                tax_rate, tax_mode, discount_pct, discount_amount, inv_no,
            ),
        )
    else:
        db.execute(
            """INSERT INTO invoices(
                invoice_no, invoice_date, customer, customer_address, customer_phone, customer_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items,
                tax_rate, tax_mode, discount_pct, discount_amount, updated_at
            ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
            (
                inv_no, inv_date, customer, cust_addr, cust_phone, cust_gstin,
                bill_type, payment_mode, subtotal, gst, total, notes, items_json,
                tax_rate, tax_mode, discount_pct, discount_amount,
            ),
        )
        if not from_sync and payment_mode.lower() != "credit":
            db.execute(
                "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, notes) VALUES(?,?,?,?,?)",
                (inv_no, inv_date, total, payment_mode, "Invoice payment"),
            )

    for it in items:
        _upsert_product(db, it.get("description", ""), float(it.get("rate", 0) or 0))
    if cust_phone:
        _upsert_customer(db, cust_phone, customer, cust_addr, cust_gstin)

    saved = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
    return _format_invoice_row(saved)


def _check_auth(headers: dict, query: dict) -> bool:
    # 1. Accept valid Bearer login token (from POST /api/auth/login)
    auth_hdr = headers.get("authorization", "").strip()
    if auth_hdr.lower().startswith("bearer "):
        tok = auth_hdr[7:].strip()
        if verify_auth_token(tok):
            return True
    tok_q = query.get("token", [""])[0] if query.get("token") else ""
    if tok_q and verify_auth_token(tok_q):
        return True
    # 2. Accept valid API key if configured
    api_key = get_api_key()
    if api_key:
        given = (
            headers.get("x-api-key")
            or (auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else "")
            or (query.get("api_key", [""])[0] if query.get("api_key") else "")
        )
        if given and hmac.compare_digest(given, api_key):
            return True
    # Require login token (or API key) on all protected API endpoints
    return False


def handle_api_request(method: str, path: str, query_string: str = "", body_bytes: bytes = b"", headers: dict = None):
    """Framework-agnostic router returning (status_code, content_type, body_bytes)."""
    init_db()
    headers_lc = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    query = parse_qs(query_string or "")

    def json_resp(data, status=200):
        return status, "application/json; charset=utf-8", json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")

    if method == "OPTIONS":
        return 204, "text/plain", b""

    # Public web UI
    if path in ("/", "/index.html", "/app") and method == "GET":
        from web_ui import render_web_ui
        html = render_web_ui(COMPANY, auth_required=True)
        return 200, "text/html; charset=utf-8", html.encode("utf-8")

    # Health check (always public)
    if path == "/api/health" and method == "GET":
        return json_resp({
            "ok": True,
            "app": "SAI INFOTECH Billing Cloud Server",
            "version": "14.2",
            "database": db_backend(),
            "auth_required": True,
            "server_time": datetime.now().isoformat(timespec="seconds"),
        })

    # Login endpoint (public)
    if path == "/api/auth/login" and method == "POST":
        try:
            body_json = json.loads(body_bytes.decode("utf-8")) if body_bytes else {}
        except Exception:
            return json_resp({"ok": False, "error": "Invalid JSON body."}, status=400)
        username = str(body_json.get("username") or "").strip().lower()
        password = str(body_json.get("password") or "")
        if not username or not password:
            return json_resp({"ok": False, "error": "Username and password are required."}, status=400)
        db_auth = DBAdapter(direct=False)
        try:
            user = db_auth.fetchone("SELECT username, password_hash, role FROM app_users WHERE LOWER(username) = LOWER(?)", (username,))
        finally:
            db_auth.close()
        if not user or not verify_password(password, user["password_hash"]):
            return json_resp({"ok": False, "error": "Invalid username or password."}, status=401)
        token = create_auth_token(user["username"], user.get("role") or "admin")
        return json_resp({"ok": True, "token": token, "username": user["username"], "role": user.get("role") or "admin"})

    if path == "/api/auth/me" and method == "GET":
        auth_hdr = headers_lc.get("authorization", "").strip()
        tok = auth_hdr[7:].strip() if auth_hdr.lower().startswith("bearer ") else ""
        info = verify_auth_token(tok)
        if not info:
            return json_resp({"ok": False, "error": "Not signed in."}, status=401)
        return json_resp({"ok": True, **info})

    # All other /api/* endpoints require Login Token or API Key
    if path.startswith("/api/") and not _check_auth(headers_lc, query):
        return json_resp({"ok": False, "error": "Unauthorized. Please sign in."}, status=401)

    payload = {}
    if body_bytes:
        try:
            payload = json.loads(body_bytes.decode("utf-8"))
        except Exception:
            return json_resp({"ok": False, "error": "Invalid JSON body."}, status=400)

    db = DBAdapter()
    try:
        # ---------- SUMMARY / DASHBOARD ----------
        if path == "/api/sync/summary" and method == "GET":
            today_str = date.today().strftime("%d-%m-%Y")
            month_str = date.today().strftime("%m-%Y")
            invoices = db.fetchall("SELECT invoice_no, invoice_date, total, gst, payment_mode FROM invoices")
            payments = db.fetchall("SELECT invoice_no, amount FROM invoice_payments")
            paid_by_inv = {}
            for p in payments:
                paid_by_inv[p["invoice_no"]] = paid_by_inv.get(p["invoice_no"], 0.0) + float(p["amount"] or 0)

            today_sales = 0.0
            today_count = 0
            month_sales = 0.0
            month_count = 0
            all_sales = 0.0
            outstanding = 0.0
            for inv in invoices:
                amt = float(inv["total"] or 0)
                all_sales += amt
                dstr = str(inv["invoice_date"] or "")
                if dstr == today_str:
                    today_sales += amt
                    today_count += 1
                if len(dstr) >= 10 and dstr[3:10] == month_str:
                    month_sales += amt
                    month_count += 1
                due = max(0.0, amt - paid_by_inv.get(inv["invoice_no"], 0.0))
                outstanding += due

            cust_count = db.fetchone("SELECT COUNT(*) AS c FROM customers")["c"]
            prod_count = db.fetchone("SELECT COUNT(*) AS c FROM products")["c"]
            low_stock = db.fetchone("SELECT COUNT(*) AS c FROM inventory WHERE stock_qty <= reorder_level")["c"]
            exp_total = db.fetchone("SELECT COALESCE(SUM(amount), 0) AS s FROM expenses")["s"]

            return json_resp({
                "ok": True,
                "company": COMPANY,
                "database": db_backend(),
                "today": today_str,
                "today_sales": round(today_sales, 2),
                "today_count": today_count,
                "month_sales": round(month_sales, 2),
                "month_count": month_count,
                "all_sales": round(all_sales, 2),
                "total_invoices": len(invoices),
                "total_customers": int(cust_count),
                "total_products": int(prod_count),
                "outstanding": round(outstanding, 2),
                "low_stock_count": int(low_stock),
                "total_expenses": round(float(exp_total or 0), 2),
            })

        # ---------- CUSTOMERS ----------
        if path == "/api/customers" and method == "GET":
            q = (query.get("q", [""])[0] or "").strip().lower()
            rows = db.fetchall("SELECT * FROM customers ORDER BY updated_at DESC, id DESC")
            if q:
                rows = [
                    r for r in rows
                    if q in str(r.get("name", "")).lower()
                    or q in str(r.get("phone", "")).lower()
                    or q in str(r.get("phone_key", "")).lower()
                    or q in str(r.get("gstin", "")).lower()
                ]
            return json_resp({"ok": True, "customers": rows})

        if path.startswith("/api/customers/phone/") and method == "GET":
            raw_phone = path[len("/api/customers/phone/"):]
            key = normalize_phone(raw_phone)
            row = db.fetchone("SELECT * FROM customers WHERE phone_key = ?", (key,)) if key else None
            return json_resp({"ok": True, "found": bool(row), "customer": row})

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
            cid = path[len("/api/customers/"):]
            db.execute("DELETE FROM customers WHERE id = ?", (int(cid),))
            db.commit()
            return json_resp({"ok": True})

        # ---------- PRODUCTS ----------
        if path == "/api/products" and method == "GET":
            rows = db.fetchall("SELECT * FROM products ORDER BY name ASC")
            return json_resp({"ok": True, "products": rows})

        if path == "/api/products" and method == "POST":
            name = str(payload.get("name") or "").strip()
            if not name:
                return json_resp({"ok": False, "error": "Product name is required."}, status=400)
            _upsert_product(db, name, float(payload.get("last_rate", 0) or 0))
            db.commit()
            return json_resp({"ok": True})

        # ---------- INVOICES ----------
        if path == "/api/invoices/next-number" and method == "GET":
            return json_resp({"ok": True, "invoice_no": _next_invoice_no(db)})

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
            saved = _save_invoice_record(db, payload, from_sync=False)
            db.commit()
            return json_resp({"ok": True, "invoice": saved}, status=201)

        if path.startswith("/api/invoices/") and method == "GET":
            inv_no = path[len("/api/invoices/"):]
            row = db.fetchone("SELECT * FROM invoices WHERE invoice_no = ?", (inv_no,))
            if not row:
                return json_resp({"ok": False, "error": "Invoice not found."}, status=404)
            return json_resp({"ok": True, "invoice": _format_invoice_row(row)})

        # ---------- INVENTORY / STOCK ----------
        if path == "/api/inventory" and method == "GET":
            rows = db.fetchall("SELECT * FROM inventory ORDER BY product_name ASC")
            return json_resp({"ok": True, "inventory": rows})

        if path == "/api/inventory" and method == "POST":
            pname = str(payload.get("product_name") or "").strip()
            if not pname:
                return json_resp({"ok": False, "error": "Product name is required."}, status=400)
            qty = float(payload.get("stock_qty", 0) or 0)
            reorder = float(payload.get("reorder_level", 0) or 0)
            unit = str(payload.get("unit") or "pcs").strip() or "pcs"
            unit_cost = float(payload.get("unit_cost", 0) or 0)
            existing = db.fetchone("SELECT id FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
            if existing:
                db.execute(
                    "UPDATE inventory SET stock_qty=?, reorder_level=?, unit=?, unit_cost=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (qty, reorder, unit, unit_cost, existing["id"]),
                )
            else:
                db.execute(
                    "INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                    (pname, qty, reorder, unit, unit_cost),
                )
            db.commit()
            return json_resp({"ok": True})

        # ---------- OUTSTANDING & PAYMENTS ----------
        if path == "/api/outstanding" and method == "GET":
            invoices = db.fetchall("SELECT invoice_no, invoice_date, customer, customer_phone, payment_mode, total FROM invoices ORDER BY id DESC")
            payments = db.fetchall("SELECT invoice_no, amount FROM invoice_payments")
            paid_map = {}
            for p in payments:
                paid_map[p["invoice_no"]] = paid_map.get(p["invoice_no"], 0.0) + float(p["amount"] or 0)
            items = []
            for inv in invoices:
                total = float(inv["total"] or 0)
                paid = round(paid_map.get(inv["invoice_no"], 0.0), 2)
                balance = round(max(0.0, total - paid), 2)
                if balance > 0.009 or str(inv.get("payment_mode", "")).lower() == "credit":
                    items.append({
                        **inv,
                        "paid": paid,
                        "balance": balance,
                    })
            return json_resp({"ok": True, "outstanding": items})

        if path == "/api/payments" and method == "POST":
            inv_no = str(payload.get("invoice_no") or "").strip()
            amount = float(payload.get("amount", 0) or 0)
            if not inv_no or amount <= 0:
                return json_resp({"ok": False, "error": "Valid invoice_no and positive amount are required."}, status=400)
            pdate = str(payload.get("payment_date") or date.today().strftime("%d-%m-%Y")).strip()
            pmode = str(payload.get("payment_mode") or "Cash").strip()
            notes = str(payload.get("notes") or "").strip()
            db.execute(
                "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, notes) VALUES(?,?,?,?,?)",
                (inv_no, pdate, amount, pmode, notes),
            )
            db.commit()
            return json_resp({"ok": True}, status=201)

        # ---------- EXPENSES ----------
        if path == "/api/expenses" and method == "GET":
            rows = db.fetchall("SELECT * FROM expenses ORDER BY id DESC")
            return json_resp({"ok": True, "expenses": rows})

        if path == "/api/expenses" and method == "POST":
            cat = str(payload.get("category") or "General").strip()
            amt = float(payload.get("amount", 0) or 0)
            if amt <= 0:
                return json_resp({"ok": False, "error": "Expense amount must be positive."}, status=400)
            edate = str(payload.get("expense_date") or date.today().strftime("%d-%m-%Y")).strip()
            desc = str(payload.get("description") or "").strip()
            pmode = str(payload.get("payment_mode") or "Cash").strip()
            notes = str(payload.get("notes") or "").strip()
            db.execute(
                "INSERT INTO expenses(expense_date, category, description, amount, payment_mode, notes) VALUES(?,?,?,?,?,?)",
                (edate, cat, desc, amt, pmode, notes),
            )
            db.commit()
            return json_resp({"ok": True}, status=201)

        # ---------- BIDIRECTIONAL SYNC (PC <-> CLOUD <-> MOBILE) ----------
        if path == "/api/sync/pull" and method == "GET":
            return json_resp({
                "ok": True,
                "server_time": datetime.now().isoformat(timespec="seconds"),
                "customers": db.fetchall("SELECT phone_key, phone, name, address, gstin, updated_at FROM customers"),
                "products": db.fetchall("SELECT name, last_rate FROM products"),
                "invoices": [_format_invoice_row(r) for r in db.fetchall("SELECT * FROM invoices ORDER BY id ASC")],
                "inventory": db.fetchall("SELECT product_name, stock_qty, reorder_level, unit, unit_cost FROM inventory"),
                "invoice_payments": db.fetchall("SELECT invoice_no, payment_date, amount, payment_mode, notes FROM invoice_payments"),
                "purchases": db.fetchall("SELECT purchase_no, purchase_date, supplier_name, supplier_phone, supplier_gstin, product_name, quantity, unit_cost, total, payment_mode, notes FROM purchases"),
                "suppliers": db.fetchall("SELECT name, phone, gstin, address, notes FROM suppliers"),
                "supplier_payments": db.fetchall("SELECT supplier_name, payment_date, amount, payment_mode, reference, notes FROM supplier_payments"),
                "expenses": db.fetchall("SELECT expense_date, category, description, amount, payment_mode, notes FROM expenses"),
            })

        if path == "/api/sync/push" and method == "POST":
            counts = {"customers": 0, "products": 0, "invoices": 0, "inventory": 0, "invoice_payments": 0, "purchases": 0, "suppliers": 0, "expenses": 0}

            for c in payload.get("customers", []) or []:
                if _upsert_customer(db, c.get("phone") or c.get("phone_key", ""), c.get("name", ""), c.get("address", ""), c.get("gstin", "")):
                    counts["customers"] += 1

            for p in payload.get("products", []) or []:
                if str(p.get("name", "")).strip():
                    _upsert_product(db, p["name"], float(p.get("last_rate", 0) or 0))
                    counts["products"] += 1

            for inv in payload.get("invoices", []) or []:
                if str(inv.get("invoice_no", "")).strip() and str(inv.get("customer", "")).strip():
                    _save_invoice_record(db, inv, from_sync=True)
                    counts["invoices"] += 1

            for it in payload.get("inventory", []) or []:
                pname = str(it.get("product_name", "")).strip()
                if not pname:
                    continue
                existing = db.fetchone("SELECT id FROM inventory WHERE LOWER(product_name) = LOWER(?)", (pname,))
                if existing:
                    db.execute(
                        "UPDATE inventory SET stock_qty=?, reorder_level=?, unit=?, unit_cost=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                        (float(it.get("stock_qty", 0) or 0), float(it.get("reorder_level", 0) or 0), it.get("unit") or "pcs", float(it.get("unit_cost", 0) or 0), existing["id"]),
                    )
                else:
                    db.execute(
                        "INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost, updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)",
                        (pname, float(it.get("stock_qty", 0) or 0), float(it.get("reorder_level", 0) or 0), it.get("unit") or "pcs", float(it.get("unit_cost", 0) or 0)),
                    )
                counts["inventory"] += 1

            for pay in payload.get("invoice_payments", []) or []:
                inv_no = str(pay.get("invoice_no", "")).strip()
                pdate = str(pay.get("payment_date", "")).strip()
                amt = float(pay.get("amount", 0) or 0)
                pmode = str(pay.get("payment_mode", "")).strip()
                notes = str(pay.get("notes", "")).strip()
                if not inv_no or amt <= 0:
                    continue
                dup = db.fetchone(
                    "SELECT id FROM invoice_payments WHERE invoice_no=? AND payment_date=? AND ABS(amount - ?) < 0.01 AND payment_mode=? AND notes=?",
                    (inv_no, pdate, amt, pmode, notes),
                )
                if not dup:
                    db.execute(
                        "INSERT INTO invoice_payments(invoice_no, payment_date, amount, payment_mode, notes) VALUES(?,?,?,?,?)",
                        (inv_no, pdate, amt, pmode, notes),
                    )
                    counts["invoice_payments"] += 1

            for s in payload.get("suppliers", []) or []:
                sname = str(s.get("name", "")).strip()
                if not sname:
                    continue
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


import os, sys, sqlite3, subprocess, platform, json, hashlib, hmac, threading, urllib.request, urllib.error, urllib.parse
from pathlib import Path
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_DIR = Path(os.getenv("APPDATA", Path.home())) / "SAI_INFOTECH_Billing"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "billing.db"
BASE_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
ASSET_DIR = BASE_DIR / "assets"
LOGO_PATH = ASSET_DIR / "sai_infotech_logo.webp"
ICON_PATH = ASSET_DIR / "sai_infotech_logo.ico"
CONFIG_PATH = APP_DIR / "settings.txt"

DEFAULT_ADMIN_USER = "saiinfotech"
DEFAULT_ADMIN_HASH = "pbkdf2_sha256$200000$sai2026authsalt9f3a$ee93eee119ca4aece1ebea6f23bd862e30a368ede24435adfb93fb6d21f6bdbc"

def _load_neon_env_files():
    """Load .env.local from user AppData, app folder, sibling server/, or bundled EXE without overwriting OS env."""
    exe_dir = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
    candidates = [
        APP_DIR / ".env.local",
        exe_dir / ".env.local",
        exe_dir.parent / "server" / ".env.local",
        Path(__file__).resolve().parent.parent / "server" / ".env.local",
        BASE_DIR / ".env.local",
    ]
    for fpath in candidates:
        if not fpath.is_file():
            continue
        try:
            for raw_line in fpath.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in ("'", '"'):
                    v = v[1:-1]
                if k and k not in os.environ:
                    os.environ[k] = v
        except Exception:
            pass

_load_neon_env_files()

def get_neon_url(direct=False):
    if direct:
        return (os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL") or "").strip()
    return (os.getenv("DATABASE_URL") or os.getenv("DATABASE_URL_UNPOOLED") or "").strip()

def verify_password_hash(password, stored_hash):
    try:
        algo, iters_s, salt, expected = str(stored_hash).split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", str(password).encode("utf-8"), salt.encode("utf-8"), int(iters_s)).hex()
        return hmac.compare_digest(dk, expected)
    except Exception:
        return False

def _pg_connect(direct=False, timeout=10):
    dsn = get_neon_url(direct=direct)
    if not dsn:
        raise RuntimeError("Neon DATABASE_URL is not configured.")
    if dsn.startswith("postgres://"):
        dsn = "postgresql://" + dsn[len("postgres://"):]
    import psycopg  # type: ignore
    from psycopg.rows import dict_row  # type: ignore
    return psycopg.connect(dsn, row_factory=dict_row, connect_timeout=timeout)

COMPANY = {
    "name": "SAI INFOTECH",
    "address": "TC 71/2902, Sree Chithra Road, Vivekananda St, Aryasala, Thiruvananthapuram, Kerala - 695036",
    "phone": "9496056605",
    "gstin": "32GDEPR4446G1ZH",
    "gst_rate": 18.0,
}
BLUE = "#123B75"
ORANGE = "#F28C00"
BG = "#F3F6FB"

def amount_words(n):
    ones = ["Zero","One","Two","Three","Four","Five","Six","Seven","Eight","Nine","Ten","Eleven","Twelve","Thirteen","Fourteen","Fifteen","Sixteen","Seventeen","Eighteen","Nineteen"]
    tens = ["","","Twenty","Thirty","Forty","Fifty","Sixty","Seventy","Eighty","Ninety"]
    def under1000(x):
        out = ""
        if x >= 100:
            out += ones[x//100] + " Hundred"
            x %= 100
            if x: out += " "
        if x >= 20:
            out += tens[x//10]
            if x%10: out += " " + ones[x%10]
        elif x:
            out += ones[x]
        return out
    rupees = int(round(float(n or 0)*100)) // 100
    paise = int(round(float(n or 0)*100)) % 100
    if rupees == 0: words = "Zero"
    else:
        parts = []
        for value, label in [(10000000,"Crore"),(100000,"Lakh"),(1000,"Thousand"),(1,"")]:
            q, rupees = divmod(rupees, value)
            if q:
                parts.append(under1000(q) + ((" " + label) if label else ""))
        words = " ".join(parts)
    result = "Rupees " + words
    if paise: result += " and " + under1000(paise) + " Paise"
    return result + " Only"

def normalize_phone(value):
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    # Treat +91XXXXXXXXXX, 0XXXXXXXXXX and XXXXXXXXXX as the same mobile.
    return digits[-10:] if len(digits) >= 10 else digits

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS invoices(
        id INTEGER PRIMARY KEY AUTOINCREMENT, invoice_no TEXT UNIQUE, invoice_date TEXT,
        customer TEXT, customer_address TEXT, customer_phone TEXT, customer_gstin TEXT,
        bill_type TEXT, payment_mode TEXT, subtotal REAL, gst REAL, total REAL,
        notes TEXT, items TEXT, tax_rate REAL DEFAULT 18, tax_mode TEXT DEFAULT 'Intra-state (CGST + SGST)',
        discount_pct REAL DEFAULT 0, discount_amount REAL DEFAULT 0)""")
    con.execute("""CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE COLLATE NOCASE,
        last_rate REAL DEFAULT 0)""")
    con.execute("""CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        phone_key TEXT UNIQUE, phone TEXT, name TEXT, address TEXT, gstin TEXT,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS inventory(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_name TEXT UNIQUE COLLATE NOCASE,
        stock_qty REAL NOT NULL DEFAULT 0,
        reorder_level REAL NOT NULL DEFAULT 0,
        unit TEXT DEFAULT 'pcs',
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    con.execute("""CREATE TABLE IF NOT EXISTS invoice_payments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_no TEXT NOT NULL,
        payment_date TEXT NOT NULL,
        amount REAL NOT NULL,
        payment_mode TEXT NOT NULL,
        notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS purchases(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        purchase_no TEXT UNIQUE,
        purchase_date TEXT NOT NULL,
        supplier_name TEXT NOT NULL,
        supplier_phone TEXT DEFAULT '',
        supplier_gstin TEXT DEFAULT '',
        product_name TEXT NOT NULL,
        quantity REAL NOT NULL,
        unit_cost REAL NOT NULL,
        total REAL NOT NULL,
        payment_mode TEXT DEFAULT 'Cash',
        notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS suppliers(
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL COLLATE NOCASE UNIQUE,
        phone TEXT DEFAULT '', gstin TEXT DEFAULT '', address TEXT DEFAULT '', notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS supplier_payments(
        id INTEGER PRIMARY KEY AUTOINCREMENT, supplier_name TEXT NOT NULL COLLATE NOCASE,
        payment_date TEXT NOT NULL, amount REAL NOT NULL, payment_mode TEXT NOT NULL,
        reference TEXT DEFAULT '', notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT, expense_date TEXT NOT NULL,
        category TEXT NOT NULL, description TEXT DEFAULT '', amount REAL NOT NULL,
        payment_mode TEXT DEFAULT 'Cash', notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS app_users(
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL COLLATE NOCASE,
        password_hash TEXT NOT NULL, role TEXT DEFAULT 'admin',
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    con.execute(
        "INSERT OR IGNORE INTO app_users(username, password_hash, role) VALUES(?,?,?)",
        (DEFAULT_ADMIN_USER, DEFAULT_ADMIN_HASH, "admin"),
    )
    # Import suppliers already present in purchase history.
    for name, phone, gstin in con.execute("SELECT DISTINCT supplier_name,supplier_phone,supplier_gstin FROM purchases").fetchall():
        if name and name.strip():
            con.execute("INSERT OR IGNORE INTO suppliers(name,phone,gstin) VALUES(?,?,?)",(name.strip(),phone or '',gstin or ''))
    inv_cols={r[1] for r in con.execute("PRAGMA table_info(inventory)")}
    if "unit_cost" not in inv_cols:
        con.execute("ALTER TABLE inventory ADD COLUMN unit_cost REAL DEFAULT 0")
    # Existing non-credit invoices are treated as settled; credit invoices remain outstanding.
    con.execute("""INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes)
        SELECT i.invoice_no, i.invoice_date, i.total, i.payment_mode, 'Opening migration: assumed paid'
        FROM invoices i
        WHERE LOWER(COALESCE(i.payment_mode,'')) <> 'credit'
          AND NOT EXISTS (SELECT 1 FROM invoice_payments p WHERE p.invoice_no=i.invoice_no)""")
    # Import existing customer details from old invoices, newest invoice first.
    for phone, name, address, gstin in con.execute(
        "SELECT customer_phone, customer, customer_address, customer_gstin "
        "FROM invoices WHERE customer_phone IS NOT NULL AND TRIM(customer_phone)<>'' ORDER BY id DESC"
    ).fetchall():
        key = normalize_phone(phone)
        if key:
            con.execute(
                "INSERT OR IGNORE INTO customers(phone_key,phone,name,address,gstin) VALUES(?,?,?,?,?)",
                (key, phone, name or "", address or "", gstin or "")
            )
    # Upgrade databases created by earlier versions.
    cols = {r[1] for r in con.execute("PRAGMA table_info(invoices)")}
    if "discount_pct" not in cols:
        con.execute("ALTER TABLE invoices ADD COLUMN discount_pct REAL DEFAULT 0")
    if "discount_amount" not in cols:
        con.execute("ALTER TABLE invoices ADD COLUMN discount_amount REAL DEFAULT 0")
    # Bring product names forward from invoices created in earlier versions.
    import ast
    for (saved_items,) in con.execute("SELECT items FROM invoices WHERE items IS NOT NULL"):
        try:
            for item in ast.literal_eval(saved_items):
                pname = str(item.get("description", "")).strip()
                if pname:
                    con.execute("INSERT OR IGNORE INTO products(name,last_rate) VALUES(?,?)",
                                (pname, float(item.get("rate", 0) or 0)))
        except Exception:
            continue
    con.commit()
    return con

def next_invoice():
    con = db()
    year = date.today().strftime("%y")
    row = con.execute("SELECT invoice_no FROM invoices WHERE invoice_no LIKE ? ORDER BY id DESC LIMIT 1", (f"SAI-{year}-%",)).fetchone()
    seq = int(row[0].split("-")[-1]) + 1 if row else 1
    con.close()
    return f"SAI-{year}-{seq:04d}"

def money(v):
    return f"₹ {float(v or 0):,.2f}"

def authenticate_user(username, password):
    """Verify username/password against Neon Lakebase Postgres when online, with local SQLite offline fallback."""
    uname = str(username or "").strip().lower()
    pwd = str(password or "")
    if not uname or not pwd:
        return False, "Enter both username and password."
    # 1. Try Neon Postgres directly if DATABASE_URL is available
    if get_neon_url(direct=False):
        try:
            with _pg_connect(direct=False, timeout=6) as pg:
                with pg.cursor() as cur:
                    cur.execute("SELECT username, password_hash, role FROM app_users WHERE LOWER(username)=LOWER(%s)", (uname,))
                    row = cur.fetchone()
            if row and verify_password_hash(pwd, row["password_hash"]):
                # Cache verified user hash locally for offline login
                con = db()
                try:
                    con.execute(
                        """INSERT INTO app_users(username, password_hash, role, updated_at) VALUES(?,?,?,CURRENT_TIMESTAMP)
                           ON CONFLICT(username) DO UPDATE SET password_hash=excluded.password_hash, role=excluded.role, updated_at=CURRENT_TIMESTAMP""",
                        (row["username"], row["password_hash"], row.get("role") or "admin"),
                    )
                    con.commit()
                finally:
                    con.close()
                return True, f"Signed in via Neon ({row['username']})"
            if row:
                return False, "Invalid username or password."
        except Exception:
            pass
    # 2. Offline / local SQLite fallback
    con = db()
    try:
        row = con.execute("SELECT username, password_hash FROM app_users WHERE LOWER(username)=LOWER(?)", (uname,)).fetchone()
    finally:
        con.close()
    if row and verify_password_hash(pwd, row[1]):
        return True, f"Signed in offline ({row[0]})"
    return False, "Invalid username or password."

def sync_with_neon_direct():
    """Bidirectional sync directly between local SQLite and Neon Lakebase Postgres (using .env.local)."""
    import ast
    if not get_neon_url(direct=False):
        raise RuntimeError("Neon DATABASE_URL is not configured.")
    con = db()
    pushed = {"invoices": 0, "customers": 0}
    pulled = {"invoices": 0, "customers": 0}
    try:
        # Ensure schema exists via direct (unpooled) connection per neon-postgres guidelines
        with _pg_connect(direct=True, timeout=12) as pg_ddl:
            with pg_ddl.cursor() as cur:
                for stmt in [
                    """CREATE TABLE IF NOT EXISTS invoices(id SERIAL PRIMARY KEY, invoice_no TEXT UNIQUE NOT NULL, invoice_date TEXT NOT NULL, customer TEXT NOT NULL, customer_address TEXT DEFAULT '', customer_phone TEXT DEFAULT '', customer_gstin TEXT DEFAULT '', bill_type TEXT DEFAULT 'GST Invoice', payment_mode TEXT DEFAULT 'Cash', subtotal DOUBLE PRECISION DEFAULT 0, gst DOUBLE PRECISION DEFAULT 0, total DOUBLE PRECISION DEFAULT 0, notes TEXT DEFAULT '', items TEXT DEFAULT '[]', tax_rate DOUBLE PRECISION DEFAULT 18, tax_mode TEXT DEFAULT 'Intra-state (CGST + SGST)', discount_pct DOUBLE PRECISION DEFAULT 0, discount_amount DOUBLE PRECISION DEFAULT 0, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
                    """CREATE TABLE IF NOT EXISTS products(id SERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL, last_rate DOUBLE PRECISION DEFAULT 0, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
                    """CREATE TABLE IF NOT EXISTS customers(id SERIAL PRIMARY KEY, phone_key TEXT UNIQUE NOT NULL, phone TEXT DEFAULT '', name TEXT DEFAULT '', address TEXT DEFAULT '', gstin TEXT DEFAULT '', updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
                    """CREATE TABLE IF NOT EXISTS inventory(id SERIAL PRIMARY KEY, product_name TEXT UNIQUE NOT NULL, stock_qty DOUBLE PRECISION NOT NULL DEFAULT 0, reorder_level DOUBLE PRECISION NOT NULL DEFAULT 0, unit TEXT DEFAULT 'pcs', unit_cost DOUBLE PRECISION DEFAULT 0, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
                    """CREATE TABLE IF NOT EXISTS invoice_payments(id SERIAL PRIMARY KEY, invoice_no TEXT NOT NULL, payment_date TEXT NOT NULL, amount DOUBLE PRECISION NOT NULL, payment_mode TEXT NOT NULL, notes TEXT DEFAULT '')""",
                    """CREATE TABLE IF NOT EXISTS purchases(id SERIAL PRIMARY KEY, purchase_no TEXT UNIQUE NOT NULL, purchase_date TEXT NOT NULL, supplier_name TEXT NOT NULL, supplier_phone TEXT DEFAULT '', supplier_gstin TEXT DEFAULT '', product_name TEXT NOT NULL, quantity DOUBLE PRECISION NOT NULL, unit_cost DOUBLE PRECISION NOT NULL, total DOUBLE PRECISION NOT NULL, payment_mode TEXT DEFAULT 'Cash', notes TEXT DEFAULT '')""",
                    """CREATE TABLE IF NOT EXISTS suppliers(id SERIAL PRIMARY KEY, name TEXT UNIQUE NOT NULL, phone TEXT DEFAULT '', gstin TEXT DEFAULT '', address TEXT DEFAULT '', notes TEXT DEFAULT '')""",
                    """CREATE TABLE IF NOT EXISTS supplier_payments(id SERIAL PRIMARY KEY, supplier_name TEXT NOT NULL, payment_date TEXT NOT NULL, amount DOUBLE PRECISION NOT NULL, payment_mode TEXT NOT NULL, reference TEXT DEFAULT '', notes TEXT DEFAULT '')""",
                    """CREATE TABLE IF NOT EXISTS expenses(id SERIAL PRIMARY KEY, expense_date TEXT NOT NULL, category TEXT NOT NULL, description TEXT DEFAULT '', amount DOUBLE PRECISION NOT NULL, payment_mode TEXT DEFAULT 'Cash', notes TEXT DEFAULT '')""",
                    """CREATE TABLE IF NOT EXISTS app_users(id SERIAL PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, role TEXT DEFAULT 'admin', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
                ]:
                    cur.execute(stmt)
                cur.execute("INSERT INTO app_users(username, password_hash, role) VALUES(%s,%s,%s) ON CONFLICT(username) DO NOTHING", (DEFAULT_ADMIN_USER, DEFAULT_ADMIN_HASH, "admin"))
            pg_ddl.commit()

        # Runtime sync over pooled DATABASE_URL
        with _pg_connect(direct=False, timeout=15) as pg:
            with pg.cursor() as cur:
                # 1. Push local customers -> Neon
                for phone_key, phone, name, address, gstin in con.execute("SELECT phone_key, phone, name, address, gstin FROM customers").fetchall():
                    if not phone_key:
                        continue
                    cur.execute(
                        """INSERT INTO customers(phone_key, phone, name, address, gstin, updated_at)
                           VALUES(%s,%s,%s,%s,%s,CURRENT_TIMESTAMP)
                           ON CONFLICT(phone_key) DO UPDATE SET
                           phone=CASE WHEN EXCLUDED.phone<>'' THEN EXCLUDED.phone ELSE customers.phone END,
                           name=CASE WHEN EXCLUDED.name<>'' THEN EXCLUDED.name ELSE customers.name END,
                           address=CASE WHEN EXCLUDED.address<>'' THEN EXCLUDED.address ELSE customers.address END,
                           gstin=CASE WHEN EXCLUDED.gstin<>'' THEN EXCLUDED.gstin ELSE customers.gstin END,
                           updated_at=CURRENT_TIMESTAMP""",
                        (phone_key, phone or "", name or "", address or "", gstin or ""),
                    )
                    pushed["customers"] += 1

                # 2. Push local products -> Neon
                for pname, rate in con.execute("SELECT name, last_rate FROM products").fetchall():
                    if not pname:
                        continue
                    cur.execute("SELECT id FROM products WHERE LOWER(name)=LOWER(%s)", (pname,))
                    ex = cur.fetchone()
                    if ex:
                        cur.execute("UPDATE products SET last_rate=%s, updated_at=CURRENT_TIMESTAMP WHERE id=%s", (float(rate or 0), ex["id"]))
                    else:
                        cur.execute("INSERT INTO products(name, last_rate) VALUES(%s,%s)", (pname, float(rate or 0)))

                # 3. Push local invoices -> Neon
                for r in con.execute("""SELECT invoice_no, invoice_date, customer, customer_address, customer_phone,
                                        customer_gstin, bill_type, payment_mode, subtotal, gst, total, notes, items,
                                        tax_rate, tax_mode, discount_pct, discount_amount FROM invoices""").fetchall():
                    try:
                        parsed_items = json.loads(r[12]) if str(r[12] or "").strip().startswith("[") and '"' in str(r[12] or "") else ast.literal_eval(r[12] or "[]")
                    except Exception:
                        parsed_items = []
                    items_json = json.dumps(parsed_items, ensure_ascii=False)
                    cur.execute(
                        """INSERT INTO invoices(invoice_no,invoice_date,customer,customer_address,customer_phone,
                           customer_gstin,bill_type,payment_mode,subtotal,gst,total,notes,items,tax_rate,tax_mode,
                           discount_pct,discount_amount,updated_at)
                           VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,CURRENT_TIMESTAMP)
                           ON CONFLICT(invoice_no) DO NOTHING""",
                        (r[0], r[1], r[2], r[3] or "", r[4] or "", r[5] or "", r[6] or "GST Invoice", r[7] or "Cash",
                         float(r[8] or 0), float(r[9] or 0), float(r[10] or 0), r[11] or "", items_json,
                         float(r[13] if r[13] is not None else 18), r[14] or "Intra-state (CGST + SGST)",
                         float(r[15] or 0), float(r[16] or 0)),
                    )
                    pushed["invoices"] += 1

                # 4. Push local inventory, payments, suppliers, purchases, expenses -> Neon
                for pname, qty, reord, unit, cost in con.execute("SELECT product_name, stock_qty, reorder_level, unit, unit_cost FROM inventory").fetchall():
                    cur.execute("SELECT id FROM inventory WHERE LOWER(product_name)=LOWER(%s)", (pname,))
                    ex = cur.fetchone()
                    if ex:
                        cur.execute("UPDATE inventory SET stock_qty=%s, reorder_level=%s, unit=%s, unit_cost=%s, updated_at=CURRENT_TIMESTAMP WHERE id=%s", (float(qty or 0), float(reord or 0), unit or "pcs", float(cost or 0), ex["id"]))
                    else:
                        cur.execute("INSERT INTO inventory(product_name, stock_qty, reorder_level, unit, unit_cost) VALUES(%s,%s,%s,%s,%s)", (pname, float(qty or 0), float(reord or 0), unit or "pcs", float(cost or 0)))

                for inv_no, pdate, amt, pmode, notes in con.execute("SELECT invoice_no, payment_date, amount, payment_mode, notes FROM invoice_payments").fetchall():
                    cur.execute("SELECT id FROM invoice_payments WHERE invoice_no=%s AND payment_date=%s AND ABS(amount-%s)<0.01 AND payment_mode=%s", (inv_no, pdate, float(amt or 0), pmode))
                    if not cur.fetchone():
                        cur.execute("INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes) VALUES(%s,%s,%s,%s,%s)", (inv_no, pdate, float(amt or 0), pmode, notes or ""))

                for edate, cat, desc, amt, pmode, notes in con.execute("SELECT expense_date, category, description, amount, payment_mode, notes FROM expenses").fetchall():
                    cur.execute("SELECT id FROM expenses WHERE expense_date=%s AND category=%s AND description=%s AND ABS(amount-%s)<0.01", (edate, cat, desc or "", float(amt or 0)))
                    if not cur.fetchone():
                        cur.execute("INSERT INTO expenses(expense_date,category,description,amount,payment_mode,notes) VALUES(%s,%s,%s,%s,%s,%s)", (edate, cat, desc or "", float(amt or 0), pmode or "Cash", notes or ""))

                pg.commit()

                # 5. Pull Neon records -> local SQLite
                cur.execute("SELECT phone_key, phone, name, address, gstin FROM customers")
                for c in cur.fetchall():
                    key = normalize_phone(c["phone_key"] or c["phone"])
                    if key:
                        con.execute(
                            """INSERT INTO customers(phone_key,phone,name,address,gstin,updated_at) VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
                               ON CONFLICT(phone_key) DO UPDATE SET
                               phone=CASE WHEN excluded.phone<>'' THEN excluded.phone ELSE customers.phone END,
                               name=CASE WHEN excluded.name<>'' THEN excluded.name ELSE customers.name END,
                               address=CASE WHEN excluded.address<>'' THEN excluded.address ELSE customers.address END,
                               gstin=CASE WHEN excluded.gstin<>'' THEN excluded.gstin ELSE customers.gstin END,
                               updated_at=CURRENT_TIMESTAMP""",
                            (key, c["phone"] or "", c["name"] or "", c["address"] or "", c["gstin"] or ""),
                        )
                        pulled["customers"] += 1

                cur.execute("SELECT name, last_rate FROM products")
                for p in cur.fetchall():
                    con.execute("INSERT INTO products(name,last_rate) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET last_rate=excluded.last_rate", (p["name"], float(p["last_rate"] or 0)))

                cur.execute("SELECT * FROM invoices ORDER BY id ASC")
                for inv in cur.fetchall():
                    if not con.execute("SELECT 1 FROM invoices WHERE invoice_no=?", (inv["invoice_no"],)).fetchone():
                        try:
                            its = json.loads(inv["items"]) if isinstance(inv["items"], str) else (inv["items"] or [])
                        except Exception:
                            its = []
                        con.execute(
                            """INSERT INTO invoices(invoice_no,invoice_date,customer,customer_address,customer_phone,
                               customer_gstin,bill_type,payment_mode,subtotal,gst,total,notes,items,tax_rate,tax_mode,
                               discount_pct,discount_amount) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (inv["invoice_no"], inv["invoice_date"], inv["customer"], inv["customer_address"] or "",
                             inv["customer_phone"] or "", inv["customer_gstin"] or "", inv["bill_type"] or "GST Invoice",
                             inv["payment_mode"] or "Cash", float(inv["subtotal"] or 0), float(inv["gst"] or 0),
                             float(inv["total"] or 0), inv["notes"] or "", repr(its), float(inv["tax_rate"] or 18),
                             inv["tax_mode"] or "Intra-state (CGST + SGST)", float(inv["discount_pct"] or 0),
                             float(inv["discount_amount"] or 0)),
                        )
                        pulled["invoices"] += 1

                cur.execute("SELECT product_name, stock_qty, reorder_level, unit, unit_cost FROM inventory")
                for it in cur.fetchall():
                    con.execute(
                        """INSERT INTO inventory(product_name,stock_qty,reorder_level,unit,unit_cost,updated_at)
                           VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
                           ON CONFLICT(product_name) DO UPDATE SET
                           stock_qty=excluded.stock_qty, reorder_level=excluded.reorder_level,
                           unit=excluded.unit, unit_cost=excluded.unit_cost, updated_at=CURRENT_TIMESTAMP""",
                        (it["product_name"], float(it["stock_qty"] or 0), float(it["reorder_level"] or 0), it["unit"] or "pcs", float(it["unit_cost"] or 0)),
                    )

                cur.execute("SELECT invoice_no, payment_date, amount, payment_mode, notes FROM invoice_payments")
                for pay in cur.fetchall():
                    if not con.execute("SELECT 1 FROM invoice_payments WHERE invoice_no=? AND payment_date=? AND ABS(amount-?)<0.01 AND payment_mode=?", (pay["invoice_no"], pay["payment_date"], float(pay["amount"] or 0), pay["payment_mode"])).fetchone():
                        con.execute("INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes) VALUES(?,?,?,?,?)", (pay["invoice_no"], pay["payment_date"], float(pay["amount"] or 0), pay["payment_mode"], pay["notes"] or ""))

                cur.execute("SELECT expense_date, category, description, amount, payment_mode, notes FROM expenses")
                for ex in cur.fetchall():
                    if not con.execute("SELECT 1 FROM expenses WHERE expense_date=? AND category=? AND description=? AND ABS(amount-?)<0.01", (ex["expense_date"], ex["category"], ex["description"] or "", float(ex["amount"] or 0))).fetchone():
                        con.execute("INSERT INTO expenses(expense_date,category,description,amount,payment_mode,notes) VALUES(?,?,?,?,?,?)", (ex["expense_date"], ex["category"], ex["description"] or "", float(ex["amount"] or 0), ex["payment_mode"] or "Cash", ex["notes"] or ""))

        con.commit()
        return {"mode": "Neon Lakebase Postgres", "pushed": pushed, "pulled": pulled}
    finally:
        con.close()

def cloud_request(base_url, api_key, path, method="GET", payload=None, timeout=12):
    url = str(base_url or "").strip().rstrip("/") + path
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = str(api_key).strip()
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))

def sync_with_cloud_db(base_url, api_key=""):
    """Bidirectional sync between local SQLite DB and the SAI INFOTECH Cloud Server."""
    import ast
    con = db()
    try:
        # 1. Gather local rows to push to cloud
        customers = [
            {"phone_key": r[0], "phone": r[1], "name": r[2], "address": r[3], "gstin": r[4]}
            for r in con.execute("SELECT phone_key, phone, name, address, gstin FROM customers").fetchall()
        ]
        products = [
            {"name": r[0], "last_rate": r[1]}
            for r in con.execute("SELECT name, last_rate FROM products").fetchall()
        ]
        invoices = []
        for r in con.execute("""SELECT invoice_no, invoice_date, customer, customer_address, customer_phone,
                                customer_gstin, bill_type, payment_mode, subtotal, gst, total, notes, items,
                                tax_rate, tax_mode, discount_pct, discount_amount FROM invoices""").fetchall():
            try:
                parsed_items = json.loads(r[12]) if str(r[12] or "").strip().startswith("[") and '"' in str(r[12] or "") else ast.literal_eval(r[12] or "[]")
            except Exception:
                try:
                    parsed_items = ast.literal_eval(r[12] or "[]")
                except Exception:
                    parsed_items = []
            invoices.append({
                "invoice_no": r[0], "invoice_date": r[1], "customer": r[2], "customer_address": r[3] or "",
                "customer_phone": r[4] or "", "customer_gstin": r[5] or "", "bill_type": r[6] or "GST Invoice",
                "payment_mode": r[7] or "Cash", "subtotal": r[8] or 0, "gst": r[9] or 0, "total": r[10] or 0,
                "notes": r[11] or "", "items": parsed_items, "tax_rate": r[13] if r[13] is not None else 18,
                "tax_mode": r[14] or "Intra-state (CGST + SGST)", "discount_pct": r[15] or 0, "discount_amount": r[16] or 0,
            })
        inventory = [
            {"product_name": r[0], "stock_qty": r[1], "reorder_level": r[2], "unit": r[3], "unit_cost": r[4]}
            for r in con.execute("SELECT product_name, stock_qty, reorder_level, unit, unit_cost FROM inventory").fetchall()
        ]
        invoice_payments = [
            {"invoice_no": r[0], "payment_date": r[1], "amount": r[2], "payment_mode": r[3], "notes": r[4]}
            for r in con.execute("SELECT invoice_no, payment_date, amount, payment_mode, notes FROM invoice_payments").fetchall()
        ]
        purchases = [
            {"purchase_no": r[0], "purchase_date": r[1], "supplier_name": r[2], "supplier_phone": r[3],
             "supplier_gstin": r[4], "product_name": r[5], "quantity": r[6], "unit_cost": r[7],
             "total": r[8], "payment_mode": r[9], "notes": r[10]}
            for r in con.execute("""SELECT purchase_no, purchase_date, supplier_name, supplier_phone, supplier_gstin,
                                    product_name, quantity, unit_cost, total, payment_mode, notes FROM purchases""").fetchall()
        ]
        suppliers = [
            {"name": r[0], "phone": r[1], "gstin": r[2], "address": r[3], "notes": r[4]}
            for r in con.execute("SELECT name, phone, gstin, address, notes FROM suppliers").fetchall()
        ]
        expenses = [
            {"expense_date": r[0], "category": r[1], "description": r[2], "amount": r[3], "payment_mode": r[4], "notes": r[5]}
            for r in con.execute("SELECT expense_date, category, description, amount, payment_mode, notes FROM expenses").fetchall()
        ]

        push_res = cloud_request(base_url, api_key, "/api/sync/push", method="POST", payload={
            "customers": customers, "products": products, "invoices": invoices, "inventory": inventory,
            "invoice_payments": invoice_payments, "purchases": purchases, "suppliers": suppliers, "expenses": expenses,
        }, timeout=20)

        # 2. Pull cloud data created on Mobile / other PCs into local SQLite
        pull_res = cloud_request(base_url, api_key, "/api/sync/pull", method="GET", timeout=20)
        pulled = {"customers": 0, "invoices": 0, "products": 0}

        for c in pull_res.get("customers", []) or []:
            key = normalize_phone(c.get("phone_key") or c.get("phone", ""))
            if not key:
                continue
            con.execute(
                """INSERT INTO customers(phone_key,phone,name,address,gstin,updated_at)
                   VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
                   ON CONFLICT(phone_key) DO UPDATE SET
                   phone=CASE WHEN excluded.phone<>'' THEN excluded.phone ELSE customers.phone END,
                   name=CASE WHEN excluded.name<>'' THEN excluded.name ELSE customers.name END,
                   address=CASE WHEN excluded.address<>'' THEN excluded.address ELSE customers.address END,
                   gstin=CASE WHEN excluded.gstin<>'' THEN excluded.gstin ELSE customers.gstin END,
                   updated_at=CURRENT_TIMESTAMP""",
                (key, c.get("phone", ""), c.get("name", ""), c.get("address", ""), c.get("gstin", "")),
            )
            pulled["customers"] += 1

        for p in pull_res.get("products", []) or []:
            pname = str(p.get("name", "")).strip()
            if pname:
                con.execute(
                    "INSERT INTO products(name,last_rate) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET last_rate=excluded.last_rate",
                    (pname, float(p.get("last_rate", 0) or 0)),
                )
                pulled["products"] += 1

        for inv in pull_res.get("invoices", []) or []:
            inv_no = str(inv.get("invoice_no", "")).strip()
            if not inv_no:
                continue
            exists = con.execute("SELECT 1 FROM invoices WHERE invoice_no=?", (inv_no,)).fetchone()
            if not exists:
                con.execute(
                    """INSERT INTO invoices(invoice_no,invoice_date,customer,customer_address,customer_phone,
                       customer_gstin,bill_type,payment_mode,subtotal,gst,total,notes,items,tax_rate,tax_mode,
                       discount_pct,discount_amount) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (
                        inv_no, inv.get("invoice_date", ""), inv.get("customer", ""), inv.get("customer_address", ""),
                        inv.get("customer_phone", ""), inv.get("customer_gstin", ""), inv.get("bill_type", "GST Invoice"),
                        inv.get("payment_mode", "Cash"), float(inv.get("subtotal", 0) or 0), float(inv.get("gst", 0) or 0),
                        float(inv.get("total", 0) or 0), inv.get("notes", ""), repr(inv.get("items", [])),
                        float(inv.get("tax_rate", 18) or 0), inv.get("tax_mode", "Intra-state (CGST + SGST)"),
                        float(inv.get("discount_pct", 0) or 0), float(inv.get("discount_amount", 0) or 0),
                    ),
                )
                pulled["invoices"] += 1

        for it in pull_res.get("inventory", []) or []:
            pname = str(it.get("product_name", "")).strip()
            if pname:
                con.execute(
                    """INSERT INTO inventory(product_name,stock_qty,reorder_level,unit,unit_cost,updated_at)
                       VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
                       ON CONFLICT(product_name) DO UPDATE SET
                       stock_qty=excluded.stock_qty, reorder_level=excluded.reorder_level,
                       unit=excluded.unit, unit_cost=excluded.unit_cost, updated_at=CURRENT_TIMESTAMP""",
                    (pname, float(it.get("stock_qty", 0) or 0), float(it.get("reorder_level", 0) or 0),
                     it.get("unit", "pcs"), float(it.get("unit_cost", 0) or 0)),
                )

        for pay in pull_res.get("invoice_payments", []) or []:
            inv_no = str(pay.get("invoice_no", "")).strip()
            amt = float(pay.get("amount", 0) or 0)
            if not inv_no or amt <= 0:
                continue
            dup = con.execute(
                "SELECT 1 FROM invoice_payments WHERE invoice_no=? AND payment_date=? AND ABS(amount-?)<0.01 AND payment_mode=?",
                (inv_no, pay.get("payment_date", ""), amt, pay.get("payment_mode", "")),
            ).fetchone()
            if not dup:
                con.execute(
                    "INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes) VALUES(?,?,?,?,?)",
                    (inv_no, pay.get("payment_date", ""), amt, pay.get("payment_mode", ""), pay.get("notes", "")),
                )

        for ex in pull_res.get("expenses", []) or []:
            amt = float(ex.get("amount", 0) or 0)
            if amt <= 0:
                continue
            dup = con.execute(
                "SELECT 1 FROM expenses WHERE expense_date=? AND category=? AND description=? AND ABS(amount-?)<0.01",
                (ex.get("expense_date", ""), ex.get("category", ""), ex.get("description", ""), amt),
            ).fetchone()
            if not dup:
                con.execute(
                    "INSERT INTO expenses(expense_date,category,description,amount,payment_mode,notes) VALUES(?,?,?,?,?,?)",
                    (ex.get("expense_date", ""), ex.get("category", ""), ex.get("description", ""),
                     amt, ex.get("payment_mode", "Cash"), ex.get("notes", "")),
                )

        con.commit()
        return {"pushed": push_res.get("synced", {}), "pulled": pulled}
    finally:
        con.close()

class BillingApp:
    def __init__(self, root):
        self.root = root
        root.title("SAI INFOTECH | Premium Billing")
        if ICON_PATH.exists():
            try:
                root.iconbitmap(str(ICON_PATH))
            except Exception:
                pass
        root.geometry("1220x850")
        root.minsize(1050, 720)
        root.configure(bg=BG)
        self.rows = []
        self.signature = ""
        self.seal = ""
        self.cloud_url = ""
        self.cloud_api_key = ""
        self.cloud_auto_sync = True
        if CONFIG_PATH.exists():
            try:
                settings = dict(line.strip().split("=", 1) for line in CONFIG_PATH.read_text(encoding="utf-8").splitlines() if "=" in line)
                self.signature = settings.get("signature", "")
                self.seal = settings.get("seal", "")
                self.cloud_url = settings.get("cloud_url", "").strip()
                self.cloud_api_key = settings.get("cloud_api_key", "").strip()
                self.cloud_auto_sync = settings.get("cloud_auto_sync", "1").strip() != "0"
            except Exception:
                pass
        self._style()
        self._header()
        self._business_tools_menu()
        self._form()
        self._items_panel()
        self._footer()
        self.add_item()
        self.invoice_no.set(next_invoice())
        self.refresh_totals()

    def _style(self):
        s = ttk.Style()
        try: s.theme_use("clam")
        except: pass
        s.configure("TFrame", background=BG)
        s.configure("TLabel", background=BG, foreground="#26364A", font=("Segoe UI", 9))
        s.configure("TEntry", padding=6)
        s.configure("TCombobox", padding=5)
        s.configure("Treeview", rowheight=28, font=("Segoe UI", 9))
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E5ECF6")
        s.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=8, background=BLUE, foreground="white")
        s.map("Accent.TButton", background=[("active", "#24579A")])
        s.configure("Orange.TButton", font=("Segoe UI", 9, "bold"), padding=8, background=ORANGE, foreground="white")

    def _header(self):
        top = tk.Frame(self.root, bg=BLUE, height=88)
        top.pack(fill="x")
        top.pack_propagate(False)
        if LOGO_PATH.exists():
            try:
                from PIL import Image, ImageTk
                im = Image.open(LOGO_PATH).convert("RGBA")
                im.thumbnail((72,72))
                self.logo_img = ImageTk.PhotoImage(im)
                tk.Label(top, image=self.logo_img, bg=BLUE).pack(side="left", padx=(18,10), pady=6)
            except Exception: pass
        tk.Label(top, text="SAI INFOTECH", bg=BLUE, fg="white", font=("Segoe UI", 22, "bold")).pack(anchor="w", pady=(14,0))
        tk.Label(top, text="PREMIUM GST & NON-GST BILLING  •  SALES & SERVICES", bg=BLUE, fg="#DCE9FA", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(top, text="WINDOWS DESKTOP  |  SINGLE USER", bg=BLUE, fg="#FFC16A", font=("Segoe UI", 8, "bold")).place(relx=.98, rely=.78, anchor="e")

    def field(self, parent, label, var, width=28):
        f = tk.Frame(parent, bg=BG)
        tk.Label(f, text=label, bg=BG, fg="#53657C", font=("Segoe UI",8,"bold")).pack(anchor="w")
        ttk.Entry(f, textvariable=var, width=width).pack(fill="x", pady=(3,0))
        return f

    def _form(self):
        wrap = ttk.Frame(self.root, padding=(18,12,18,4)); wrap.pack(fill="x")
        left = tk.LabelFrame(wrap, text=" INVOICE DETAILS ", bg=BG, fg=BLUE, font=("Segoe UI",9,"bold"), padx=10,pady=8)
        left.pack(side="left", fill="both", expand=True, padx=(0,8))
        right = tk.LabelFrame(wrap, text=" CUSTOMER DETAILS ", bg=BG, fg=BLUE, font=("Segoe UI",9,"bold"), padx=10,pady=8)
        right.pack(side="left", fill="both", expand=True, padx=(8,0))
        self.invoice_no=tk.StringVar(); self.invoice_date=tk.StringVar(value=date.today().strftime("%d-%m-%Y"))
        self.bill_type=tk.StringVar(value="GST Invoice"); self.payment=tk.StringVar(value="Cash")
        self.customer=tk.StringVar(); self.customer_address=tk.StringVar(); self.customer_phone=tk.StringVar(); self.customer_gstin=tk.StringVar()
        for var,label in [(self.invoice_no,"Invoice Number"),(self.invoice_date,"Invoice Date")]:
            self.field(left,label,var).pack(side="left",fill="x",expand=True,padx=5)
        for label,var,opts in [("Invoice Type",self.bill_type,["GST Invoice","Non-GST Bill"]),("Payment Mode",self.payment,["Cash","UPI","Card","Bank Transfer","Credit","Other"])]:
            f=tk.Frame(left,bg=BG); tk.Label(f,text=label,bg=BG,fg="#53657C",font=("Segoe UI",8,"bold")).pack(anchor="w")
            ttk.Combobox(f,textvariable=var,values=opts,state="readonly",width=18).pack(fill="x",pady=(3,0))
            f.pack(side="left",fill="x",expand=True,padx=5)
        for var,label,w in [(self.customer,"Customer Name",24),(self.customer_address,"Address",24)]:
            self.field(right,label,var,w).pack(side="left",fill="x",expand=True,padx=4)
        phone_box=tk.Frame(right,bg=BG)
        tk.Label(phone_box,text="Mobile Number",bg=BG,fg="#53657C",font=("Segoe UI",8,"bold")).pack(anchor="w")
        phone_line=tk.Frame(phone_box,bg=BG); phone_line.pack(fill="x",pady=(3,0))
        self.phone_entry=ttk.Entry(phone_line,textvariable=self.customer_phone,width=15)
        self.phone_entry.pack(side="left",fill="x",expand=True)
        ttk.Button(phone_line,text="Find",width=5,command=self.lookup_customer).pack(side="left",padx=(3,0))
        self.phone_entry.bind("<KeyRelease>",self._phone_key_release)
        self.phone_entry.bind("<FocusOut>",lambda event:self.lookup_customer(show_not_found=False))
        phone_box.pack(side="left",fill="x",expand=True,padx=4)
        self.field(right,"Customer GSTIN (optional)",self.customer_gstin,20).pack(side="left",fill="x",expand=True,padx=4)
        self.customer_lookup_status=tk.Label(right,text="",bg=BG,fg="#238B55",font=("Segoe UI",8))
        self.customer_lookup_status.pack(anchor="w",padx=5,pady=(4,0))

    def _items_panel(self):
        outer = ttk.Frame(self.root, padding=(18,6,18,4)); outer.pack(fill="both",expand=True)
        bar=tk.Frame(outer,bg=BG); bar.pack(fill="x")
        tk.Label(bar,text="INVOICE ITEMS",bg=BG,fg=BLUE,font=("Segoe UI",11,"bold")).pack(side="left")
        ttk.Button(bar,text="+ Add Item",command=self.add_item,style="Accent.TButton").pack(side="right")
        heads=tk.Frame(outer,bg="#E5ECF6"); heads.pack(fill="x",pady=(8,2))
        for text,w in [("Description / Product",5),("Qty",1),("Rate (₹)",2),("Amount (₹)",2),("",1)]:
            tk.Label(heads,text=text,bg="#E5ECF6",fg="#354B68",font=("Segoe UI",8,"bold"),anchor="w").pack(side="left",fill="x",expand=True,padx=8,pady=7)
        self.items_frame=tk.Frame(outer,bg="white",highlightbackground="#DCE4EF",highlightthickness=1)
        self.items_frame.pack(fill="both",expand=True)
        bottom=tk.Frame(outer,bg=BG); bottom.pack(fill="x",pady=8)
        self.tax_mode=tk.StringVar(value="Intra-state (CGST + SGST)")
        self.tax_rate=tk.StringVar(value="18")
        self.discount_pct=tk.StringVar(value="0")
        tk.Label(bottom,text="GST split:",bg=BG,fg="#53657C").pack(side="left")
        ttk.Combobox(bottom,textvariable=self.tax_mode,values=["Intra-state (CGST + SGST)","Inter-state (IGST)"],state="readonly",width=27).pack(side="left",padx=5)
        tk.Label(bottom,text="GST %:",bg=BG,fg="#53657C").pack(side="left",padx=(10,2))
        ttk.Entry(bottom,textvariable=self.tax_rate,width=6).pack(side="left")
        tk.Label(bottom,text="Discount %:",bg=BG,fg="#53657C").pack(side="left",padx=(12,2))
        ttk.Entry(bottom,textvariable=self.discount_pct,width=6).pack(side="left")
        self.tax_mode.trace_add("write",lambda *_:self.refresh_totals())
        self.tax_rate.trace_add("write",lambda *_:self.refresh_totals())
        self.discount_pct.trace_add("write",lambda *_:self.refresh_totals())
        self.bill_type.trace_add("write",lambda *_:self.refresh_totals())

    def _phone_key_release(self, event=None):
        # Lookup automatically once a complete 10-digit Indian mobile number is entered.
        key=normalize_phone(self.customer_phone.get())
        if len(key)==10:
            self.lookup_customer(show_not_found=False)

    def lookup_customer(self, show_not_found=True):
        key=normalize_phone(self.customer_phone.get())
        if not key:
            if hasattr(self,"customer_lookup_status"):
                self.customer_lookup_status.config(text="")
            return False
        if len(key)<10:
            if show_not_found:
                self.customer_lookup_status.config(text="Enter the full mobile number",fg="#B45309")
            return False
        con=db()
        row=con.execute(
            "SELECT phone,name,address,gstin FROM customers WHERE phone_key=?",
            (key,)
        ).fetchone()
        con.close()
        if row:
            phone,name,address,gstin=row
            self.customer_phone.set(phone or self.customer_phone.get())
            self.customer.set(name or "")
            self.customer_address.set(address or "")
            self.customer_gstin.set(gstin or "")
            self.customer_lookup_status.config(text="Existing customer details loaded",fg="#238B55")
            return True
        if get_neon_url(direct=False):
            try:
                with _pg_connect(direct=False, timeout=4) as pg:
                    with pg.cursor() as cur:
                        cur.execute("SELECT phone, name, address, gstin FROM customers WHERE phone_key=%s", (key,))
                        c = cur.fetchone()
                if c:
                    self.customer_phone.set(c["phone"] or self.customer_phone.get())
                    self.customer.set(c["name"] or "")
                    self.customer_address.set(c["address"] or "")
                    self.customer_gstin.set(c["gstin"] or "")
                    self.save_customer_record({"customer_phone": self.customer_phone.get(), "customer": self.customer.get(), "customer_address": self.customer_address.get(), "customer_gstin": self.customer_gstin.get()})
                    self.customer_lookup_status.config(text="Customer loaded from Neon Cloud", fg="#238B55")
                    return True
            except Exception:
                pass
        if self.cloud_url:
            try:
                res = cloud_request(self.cloud_url, self.cloud_api_key, f"/api/customers/phone/{urllib.parse.quote(key)}", timeout=3)
                if res.get("found") and res.get("customer"):
                    c = res["customer"]
                    self.customer_phone.set(c.get("phone") or self.customer_phone.get())
                    self.customer.set(c.get("name") or "")
                    self.customer_address.set(c.get("address") or "")
                    self.customer_gstin.set(c.get("gstin") or "")
                    self.save_customer_record({"customer_phone": self.customer_phone.get(), "customer": self.customer.get(), "customer_address": self.customer_address.get(), "customer_gstin": self.customer_gstin.get()})
                    self.customer_lookup_status.config(text="Customer loaded from Cloud",fg="#238B55")
                    return True
            except Exception:
                pass
        if show_not_found:
            self.customer_lookup_status.config(text="New customer – enter details",fg="#B45309")
        return False

    def save_customer_record(self, data):
        phone=data["customer_phone"].strip()
        key=normalize_phone(phone)
        if not key:
            return
        con=db()
        con.execute(
            """INSERT INTO customers(phone_key,phone,name,address,gstin,updated_at)
               VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)
               ON CONFLICT(phone_key) DO UPDATE SET
               phone=excluded.phone,name=excluded.name,address=excluded.address,
               gstin=excluded.gstin,updated_at=CURRENT_TIMESTAMP""",
            (key,phone,data["customer"],data["customer_address"],data["customer_gstin"])
        )
        con.commit()
        con.close()

    def add_item(self):
        row=tk.Frame(self.items_frame,bg="white"); row.pack(fill="x",pady=3,padx=5)
        desc=tk.StringVar(); qty=tk.StringVar(value="1"); rate=tk.StringVar(value="0.00"); amount=tk.StringVar(value="₹ 0.00")
        e1=ttk.Combobox(row,textvariable=desc,values=self.product_names(),width=45)
        e1.pack(side="left",fill="x",expand=True,padx=5)
        e1.bind("<KeyRelease>",lambda event, box=e1, var=desc:self.filter_products(event,box,var))
        e1.bind("<<ComboboxSelected>>",lambda event, var=desc, ratevar=rate:self.fill_product_rate(var,ratevar))
        e2=ttk.Entry(row,textvariable=qty,width=9); e2.pack(side="left",padx=5)
        e3=ttk.Entry(row,textvariable=rate,width=15); e3.pack(side="left",padx=5)
        ttk.Label(row,textvariable=amount,width=17).pack(side="left",padx=5)
        ttk.Button(row,text="✕",width=3,command=lambda:self.remove_item(item)).pack(side="left",padx=5)
        item={"frame":row,"desc":desc,"qty":qty,"rate":rate,"amount":amount}
        self.rows.append(item)
        for v in (qty,rate): v.trace_add("write",lambda *_:self.refresh_totals())
        self.refresh_totals()

    def remove_item(self,item):
        if len(self.rows)==1:
            item["desc"].set(""); item["qty"].set("1"); item["rate"].set("0")
        else:
            self.rows.remove(item); item["frame"].destroy()
        self.refresh_totals()

    def calc(self):
        subtotal=0.0
        for r in self.rows:
            try: amt=max(0,float(r["qty"].get() or 0))*max(0,float(r["rate"].get() or 0))
            except: amt=0
            r["amount"].set(money(amt)); subtotal+=amt
        try: rate=max(0,float(self.tax_rate.get() or 0))
        except: rate=0
        try: discount_pct=min(100,max(0,float(self.discount_pct.get() or 0)))
        except: discount_pct=0
        self.discount_amount=round(subtotal*discount_pct/100,2)
        self.taxable_amount=max(0,subtotal-self.discount_amount)
        gst=self.taxable_amount*rate/100 if self.bill_type.get()=="GST Invoice" else 0
        return subtotal,gst,self.taxable_amount+gst

    def refresh_totals(self):
        subtotal,gst,total=self.calc()
        if hasattr(self,"subtotal_lbl"):
            self.subtotal_lbl.config(text=money(subtotal))
            self.discount_lbl.config(text=money(getattr(self,"discount_amount",0)))
            self.gst_lbl.config(text=money(gst))
            self.total_lbl.config(text=money(total))
            if self.bill_type.get()=="GST Invoice" and self.tax_mode.get().startswith("Intra"):
                self.tax_label.config(text=f"CGST {float(self.tax_rate.get() or 0)/2:g}% + SGST {float(self.tax_rate.get() or 0)/2:g}%")
            elif self.bill_type.get()=="GST Invoice": self.tax_label.config(text=f"IGST {self.tax_rate.get()}%")
            else: self.tax_label.config(text="GST not applied")

    def _footer(self):
        area=tk.Frame(self.root,bg="#EAF0F8",padx=18,pady=10); area.pack(fill="x")
        totals=tk.Frame(area,bg="#EAF0F8"); totals.pack(side="left",fill="x",expand=True)
        self.subtotal_lbl=tk.Label(totals,text="₹ 0.00",bg="#EAF0F8",fg="#344A65",font=("Segoe UI",10,"bold"))
        self.discount_lbl=tk.Label(totals,text="₹ 0.00",bg="#EAF0F8",fg="#B45309",font=("Segoe UI",10,"bold"))
        self.gst_lbl=tk.Label(totals,text="₹ 0.00",bg="#EAF0F8",fg="#344A65",font=("Segoe UI",10,"bold"))
        self.total_lbl=tk.Label(totals,text="₹ 0.00",bg="#EAF0F8",fg=BLUE,font=("Segoe UI",16,"bold"))
        self.tax_label=tk.Label(totals,text="GST",bg="#EAF0F8",fg="#65758A",font=("Segoe UI",8))
        for label,w in [("SUBTOTAL",self.subtotal_lbl),("DISCOUNT",self.discount_lbl),("TAX",self.gst_lbl),("GRAND TOTAL",self.total_lbl)]:
            tk.Label(totals,text=label,bg="#EAF0F8",fg="#65758A",font=("Segoe UI",8,"bold")).pack(side="left",padx=(0,4))
            w.pack(side="left",padx=(0,18))
        self.tax_label.pack(side="left")
        actions=tk.Frame(area,bg="#EAF0F8"); actions.pack(side="right")
        ttk.Button(actions,text="Save Invoice",command=self.save_invoice,style="Orange.TButton").pack(side="left",padx=3)
        ttk.Button(actions,text="Print / PDF",command=self.export_pdf,style="Accent.TButton").pack(side="left",padx=3)
        ttk.Button(actions,text="Direct Print",command=self.direct_print,style="Orange.TButton").pack(side="left",padx=3)
        ttk.Button(actions,text="Invoice History",command=self.history,style="Accent.TButton").pack(side="left",padx=3)
        ttk.Button(actions,text="Signature / Seal",command=self.branding,style="Accent.TButton").pack(side="left",padx=3)
        ttk.Button(actions,text="New Bill",command=self.new_bill).pack(side="left",padx=3)
        self.refresh_totals()

    def _business_tools_menu(self):
        menubar=tk.Menu(self.root)
        tools_menu=tk.Menu(menubar,tearoff=0)
        tools_menu.add_command(label="Stock / Inventory",command=self.inventory_window)
        tools_menu.add_command(label="Customer Outstanding & Payments",command=self.outstanding_window)
        tools_menu.add_command(label="Sales Reports",command=self.sales_reports)
        tools_menu.add_command(label="Business Dashboard",command=self.business_dashboard)
        tools_menu.add_command(label="Purchase Management",command=self.purchase_management)
        tools_menu.add_command(label="Supplier Management & Payments",command=self.supplier_management)
        tools_menu.add_command(label="Business Expenses",command=self.expense_management)
        tools_menu.add_command(label="Profit & Loss Report (Estimate)",command=self.profit_loss_report)
        tools_menu.add_separator()
        tools_menu.add_command(label="Cloud / Neon Sync Settings...",command=self.cloud_sync_settings)
        tools_menu.add_command(label="Sync with Neon / Cloud Now",command=self.sync_cloud_now)
        tools_menu.add_separator()
        tools_menu.add_command(label="Backup Database Now",command=self.backup_database)
        tools_menu.add_command(label="Restore Database Backup",command=self.restore_database)
        tools_menu.add_separator()
        tools_menu.add_command(label="Sign Out / Lock App",command=self.sign_out_lock)
        menubar.add_cascade(label="Business Tools",menu=tools_menu)
        self.root.config(menu=menubar)

    def _save_settings(self):
        lines = [
            f"signature={self.signature}",
            f"seal={self.seal}",
            f"cloud_url={self.cloud_url}",
            f"cloud_api_key={self.cloud_api_key}",
            f"cloud_auto_sync={'1' if self.cloud_auto_sync else '0'}",
        ]
        try:
            CONFIG_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
        except Exception:
            pass

    def cloud_sync_settings(self):
        win = tk.Toplevel(self.root)
        win.title("SAI INFOTECH | Cloud Sync Settings")
        win.configure(bg=BG)
        tk.Label(win, text="CLOUD SYNC (PC + MOBILE)", bg=BLUE, fg="white", font=("Segoe UI", 14, "bold"), pady=12).pack(fill="x")
        body = tk.Frame(win, bg=BG, padx=20, pady=14)
        body.pack(fill="both", expand=True)
        tk.Label(body, text="Connect your Vercel / Railway cloud server URL so PC and Android mobile share the same customers & invoices 24/7.", bg=BG, fg="#475569", wraplength=480, justify="left").pack(anchor="w", pady=(0, 12))

        url_var = tk.StringVar(value=self.cloud_url)
        key_var = tk.StringVar(value=self.cloud_api_key)
        auto_var = tk.BooleanVar(value=self.cloud_auto_sync)

        tk.Label(body, text="Cloud Server URL (e.g. https://your-app.vercel.app)", bg=BG, fg=BLUE, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Entry(body, textvariable=url_var, width=58).pack(fill="x", pady=(3, 10))

        tk.Label(body, text="API Key (optional — must match server API_KEY)", bg=BG, fg=BLUE, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        ttk.Entry(body, textvariable=key_var, width=58, show="*").pack(fill="x", pady=(3, 10))

        ttk.Checkbutton(body, text="Auto-sync to cloud whenever an invoice is saved", variable=auto_var).pack(anchor="w", pady=(0, 10))
        status_lbl = tk.Label(body, text="", bg=BG, fg="#334E68", font=("Segoe UI", 9, "bold"))
        status_lbl.pack(anchor="w", pady=(0, 10))

        def test_conn():
            u = url_var.get().strip().rstrip("/")
            if not u:
                status_lbl.config(text="Enter a Cloud Server URL first.", fg="#B91C1C"); return
            try:
                h = cloud_request(u, key_var.get().strip(), "/api/health", timeout=8)
                s = cloud_request(u, key_var.get().strip(), "/api/sync/summary", timeout=8)
                status_lbl.config(text=f"Connected! DB: {h.get('database','').upper()} | Invoices: {s.get('total_invoices',0)} | Customers: {s.get('total_customers',0)}", fg="#15803D")
            except Exception as e:
                status_lbl.config(text=f"Connection failed: {e}", fg="#B91C1C")

        def save_and_close(and_sync=False):
            self.cloud_url = url_var.get().strip().rstrip("/")
            self.cloud_api_key = key_var.get().strip()
            self.cloud_auto_sync = auto_var.get()
            self._save_settings()
            win.destroy()
            if and_sync and self.cloud_url:
                self.sync_cloud_now()
            else:
                messagebox.showinfo("Saved", "Cloud Sync settings saved.")

        btns = tk.Frame(body, bg=BG)
        btns.pack(fill="x", pady=(4, 0))
        ttk.Button(btns, text="Test Connection", command=test_conn).pack(side="left")
        ttk.Button(btns, text="Save & Sync Now", style="Accent.TButton", command=lambda: save_and_close(True)).pack(side="right", padx=(8, 0))
        ttk.Button(btns, text="Save", command=lambda: save_and_close(False)).pack(side="right")
        win.update_idletasks()
        win.minsize(540, win.winfo_reqheight() + 12)

    def sync_cloud_now(self):
        if get_neon_url(direct=False):
            try:
                res = sync_with_neon_direct()
                self.invoice_no.set(next_invoice())
                p = res.get("pushed", {})
                g = res.get("pulled", {})
                messagebox.showinfo(
                    "Neon Cloud Sync Complete",
                    f"Synced directly with Neon Lakebase Postgres!\n\n"
                    f"Pushed to Neon: {p.get('invoices',0)} invoices, {p.get('customers',0)} customers\n"
                    f"Pulled from Neon: {g.get('invoices',0)} new invoices, {g.get('customers',0)} customers",
                )
                return
            except Exception as e:
                if not self.cloud_url:
                    messagebox.showerror("Neon Sync Failed", f"Could not sync with Neon:\n{e}")
                    return
        if not self.cloud_url:
            self.cloud_sync_settings()
            return
        try:
            res = sync_with_cloud_db(self.cloud_url, self.cloud_api_key)
            self.invoice_no.set(next_invoice())
            p = res.get("pushed", {})
            g = res.get("pulled", {})
            messagebox.showinfo(
                "Cloud Sync Complete",
                f"Synced with {self.cloud_url}\n\n"
                f"Pushed to Cloud: {p.get('invoices',0)} invoices, {p.get('customers',0)} customers\n"
                f"Pulled from Cloud: {g.get('invoices',0)} new invoices, {g.get('customers',0)} customers",
            )
        except Exception as e:
            messagebox.showerror("Cloud Sync Failed", f"Could not sync with cloud server:\n{e}")

    def _auto_push_invoice_bg(self, data):
        if not self.cloud_auto_sync:
            return
        if get_neon_url(direct=False):
            threading.Thread(target=lambda: self._quiet_neon_sync(), daemon=True).start()
            return
        if not self.cloud_url:
            return
        def worker():
            try:
                cloud_request(self.cloud_url, self.cloud_api_key, "/api/sync/push", method="POST", payload={
                    "customers": [{"phone": data["customer_phone"], "name": data["customer"], "address": data["customer_address"], "gstin": data["customer_gstin"]}] if data.get("customer_phone") else [],
                    "invoices": [data],
                }, timeout=8)
            except Exception:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _quiet_neon_sync(self):
        try:
            sync_with_neon_direct()
        except Exception:
            pass

    def sign_out_lock(self):
        self.root.withdraw()
        if not show_login_window(self.root):
            self.root.destroy()
        else:
            self.root.deiconify()

    def business_dashboard(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Business Dashboard"); win.geometry("900x600")
        win.configure(bg=BG)
        today=date.today().strftime("%d-%m-%Y"); month=date.today().strftime("%m-%Y")
        con=db()
        today_sales=con.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM invoices WHERE invoice_date=?",(today,)).fetchone()
        month_sales=con.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM invoices WHERE substr(invoice_date,4,7)=?",(month,)).fetchone()
        month_purchases=con.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM purchases WHERE substr(purchase_date,4,7)=?",(month,)).fetchone()
        all_purchases=con.execute("SELECT COUNT(*),COALESCE(SUM(total),0) FROM purchases").fetchone()
        due=con.execute("""SELECT COALESCE(SUM(i.total-COALESCE((SELECT SUM(p.amount) FROM invoice_payments p WHERE p.invoice_no=i.invoice_no),0)),0)
                           FROM invoices i""").fetchone()[0]
        stock=con.execute("SELECT COUNT(*),COALESCE(SUM(stock_qty*unit_cost),0) FROM inventory").fetchone()
        low=con.execute("SELECT COUNT(*) FROM inventory WHERE stock_qty<=reorder_level").fetchone()[0]
        con.close()
        tk.Label(win,text="SAI INFOTECH  |  BUSINESS DASHBOARD",bg=BLUE,fg="white",font=("Segoe UI",17,"bold"),pady=16).pack(fill="x")
        tk.Label(win,text=f"Business snapshot • {today}",bg=BG,fg="#53657C",font=("Segoe UI",10)).pack(anchor="w",padx=20,pady=10)
        cards=[
            ("TODAY'S SALES",money(today_sales[1]),f"{today_sales[0]} invoices"),
            ("THIS MONTH SALES",money(month_sales[1]),f"{month_sales[0]} invoices"),
            ("THIS MONTH PURCHASES",money(month_purchases[1]),f"{month_purchases[0]} purchase entries"),
            ("TOTAL PURCHASES",money(all_purchases[1]),f"{all_purchases[0]} purchase entries"),
            ("CUSTOMER OUTSTANDING",money(due),"Unpaid invoice balance"),
            ("STOCK VALUE",money(stock[1]),f"{stock[0]} tracked products"),
            ("LOW-STOCK PRODUCTS",str(low),"At or below alert level"),
        ]
        area=tk.Frame(win,bg=BG); area.pack(fill="both",expand=True,padx=14,pady=8)
        for i,(label,value,sub) in enumerate(cards):
            card=tk.LabelFrame(area,text=label,bg="white",fg=BLUE,font=("Segoe UI",9,"bold"),padx=14,pady=12)
            card.grid(row=i//3,column=i%3,sticky="nsew",padx=7,pady=7)
            tk.Label(card,text=value,bg="white",fg=BLUE,font=("Segoe UI",16,"bold")).pack(anchor="w")
            tk.Label(card,text=sub,bg="white",fg="#64748B",font=("Segoe UI",8)).pack(anchor="w",pady=(4,0))
        for c in range(3): area.grid_columnconfigure(c,weight=1)
        for r in range(3): area.grid_rowconfigure(r,weight=1)
        tk.Label(win,text="Note: Dashboard figures are based on invoices and purchase entries recorded in this software. Stock value uses the latest recorded unit cost; it is not a profit calculation.",bg=BG,fg="#64748B",wraplength=850,font=("Segoe UI",8)).pack(padx=16,pady=8)

    def purchase_management(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Purchase Management"); win.geometry("1120x680")
        form=tk.LabelFrame(win,text=" Record a Supplier Purchase ",padx=10,pady=8); form.pack(fill="x",padx=12,pady=10)
        supplier=tk.StringVar(); phone=tk.StringVar(); gstin=tk.StringVar(); product=tk.StringVar()
        qty=tk.StringVar(value="1"); cost=tk.StringVar(value="0"); mode=tk.StringVar(value="Cash")
        pdate=tk.StringVar(value=date.today().strftime("%d-%m-%Y")); pno=tk.StringVar()
        fields=[("Purchase No",pno,16),("Date (DD-MM-YYYY)",pdate,16),("Supplier",supplier,22),("Phone",phone,14),("Supplier GSTIN",gstin,18),("Product",product,22),("Qty",qty,8),("Unit Cost ₹",cost,12)]
        for label,var,width in fields:
            box=tk.Frame(form); box.pack(side="left",padx=4,pady=3)
            tk.Label(box,text=label).pack(anchor="w"); ttk.Entry(box,textvariable=var,width=width).pack()
        box=tk.Frame(form); box.pack(side="left",padx=4)
        tk.Label(box,text="Payment").pack(anchor="w")
        ttk.Combobox(box,textvariable=mode,values=["Cash","UPI","Card","Bank Transfer","Credit"],state="readonly",width=14).pack()
        cols=("no","date","supplier","product","qty","cost","total","mode")
        tree=ttk.Treeview(win,columns=cols,show="headings",height=16)
        for c,t,w in zip(cols,["Purchase No","Date","Supplier","Product","Qty","Unit Cost","Total","Payment"],[120,95,170,190,65,100,110,110]):
            tree.heading(c,text=t); tree.column(c,width=w)
        tree.pack(fill="both",expand=True,padx=12,pady=8)
        summary=tk.StringVar(value="Purchase total: ₹ 0.00")
        tk.Label(win,textvariable=summary,font=("Segoe UI",11,"bold"),fg=BLUE).pack(anchor="e",padx=18)
        def refresh():
            tree.delete(*tree.get_children()); con=db()
            rows=con.execute("SELECT purchase_no,purchase_date,supplier_name,product_name,quantity,unit_cost,total,payment_mode FROM purchases ORDER BY id DESC").fetchall()
            grand=0
            for row in rows:
                grand+=float(row[6] or 0)
                tree.insert("","end",values=(row[0],row[1],row[2],row[3],row[4],money(row[5]),money(row[6]),row[7]))
            con.close(); summary.set("All purchase entries total: "+money(grand))
        def save_purchase():
            try:
                s=supplier.get().strip(); pr=product.get().strip(); q=float(qty.get()); c=float(cost.get())
                if not s or not pr: raise ValueError("Enter supplier and product name.")
                if q<=0 or c<0: raise ValueError("Quantity must be above zero and unit cost cannot be negative.")
                dt=datetime.strptime(pdate.get().strip(),"%d-%m-%Y").strftime("%d-%m-%Y")
                number=pno.get().strip() or f"PUR-{date.today().strftime('%y%m%d')}-{datetime.now().strftime('%H%M%S')}"
                total=round(q*c,2)
                con=db()
                con.execute("""INSERT INTO purchases(purchase_no,purchase_date,supplier_name,supplier_phone,supplier_gstin,product_name,quantity,unit_cost,total,payment_mode)
                               VALUES(?,?,?,?,?,?,?,?,?,?)""",(number,dt,s,phone.get().strip(),gstin.get().strip(),pr,q,c,total,mode.get()))
                con.execute("""INSERT INTO suppliers(name,phone,gstin) VALUES(?,?,?)
                    ON CONFLICT(name) DO UPDATE SET phone=excluded.phone,gstin=excluded.gstin""",
                    (s,phone.get().strip(),gstin.get().strip()))
                con.execute("""INSERT INTO inventory(product_name,stock_qty,reorder_level,unit,unit_cost)
                               VALUES(?,?,0,'pcs',?) ON CONFLICT(product_name) DO UPDATE SET
                               stock_qty=inventory.stock_qty+excluded.stock_qty,
                               unit_cost=excluded.unit_cost,updated_at=CURRENT_TIMESTAMP""",(pr,q,c))
                con.execute("INSERT INTO products(name,last_rate) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET last_rate=excluded.last_rate",(pr,c))
                con.commit(); con.close()
                pno.set(""); supplier.set(""); phone.set(""); gstin.set(""); product.set(""); qty.set("1"); cost.set("0")
                refresh(); messagebox.showinfo("Purchase saved",f"Purchase {number} saved. Stock increased by {q:g} units.")
            except sqlite3.IntegrityError:
                messagebox.showerror("Duplicate purchase number","This purchase number already exists.")
            except Exception as e: messagebox.showerror("Purchase",str(e))
        bar=tk.Frame(win); bar.pack(fill="x",padx=12,pady=10)
        ttk.Button(bar,text="Save Purchase & Add Stock",command=save_purchase,style="Accent.TButton").pack(side="left")
        ttk.Button(bar,text="Refresh",command=refresh).pack(side="left",padx=8)
        refresh()

    def supplier_management(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Supplier Management & Payments"); win.geometry("1080x650")
        form=tk.LabelFrame(win,text=" Supplier Details ",padx=10,pady=8); form.pack(fill="x",padx=12,pady=10)
        name=tk.StringVar(); phone=tk.StringVar(); gstin=tk.StringVar(); address=tk.StringVar()
        for label,var,width in [("Supplier Name",name,24),("Phone",phone,16),("GSTIN",gstin,20),("Address",address,38)]:
            box=tk.Frame(form); box.pack(side="left",padx=5); tk.Label(box,text=label).pack(anchor="w"); ttk.Entry(box,textvariable=var,width=width).pack()
        cols=("name","phone","gstin","purchases","paid","due")
        tree=ttk.Treeview(win,columns=cols,show="headings",height=15)
        for c,t,w in zip(cols,["Supplier","Phone","GSTIN","Credit Purchases","Payments Made","Balance Due"],[220,120,170,145,145,145]):
            tree.heading(c,text=t); tree.column(c,width=w)
        tree.pack(fill="both",expand=True,padx=12,pady=8)
        def refresh():
            tree.delete(*tree.get_children()); con=db()
            rows=con.execute("SELECT name,phone,gstin FROM suppliers ORDER BY name COLLATE NOCASE").fetchall()
            for n,ph,g in rows:
                bought=con.execute("SELECT COALESCE(SUM(total),0) FROM purchases WHERE supplier_name=? AND LOWER(payment_mode)='credit'",(n,)).fetchone()[0]
                paid=con.execute("SELECT COALESCE(SUM(amount),0) FROM supplier_payments WHERE supplier_name=?",(n,)).fetchone()[0]
                tree.insert("","end",values=(n,ph,g,money(bought),money(paid),money(max(0,bought-paid))))
            con.close()
        def save_supplier():
            n=name.get().strip()
            if not n: messagebox.showwarning("Supplier","Enter supplier name."); return
            try:
                con=db(); con.execute("INSERT INTO suppliers(name,phone,gstin,address) VALUES(?,?,?,?) ON CONFLICT(name) DO UPDATE SET phone=excluded.phone,gstin=excluded.gstin,address=excluded.address",(n,phone.get().strip(),gstin.get().strip(),address.get().strip())); con.commit(); con.close(); refresh(); messagebox.showinfo("Supplier","Supplier details saved.")
            except Exception as e: messagebox.showerror("Supplier",str(e))
        def select_supplier(event=None):
            sel=tree.selection()
            if not sel:return
            vals=tree.item(sel[0],"values"); name.set(vals[0]); phone.set(vals[1]); gstin.set(vals[2])
            con=db(); row=con.execute("SELECT address FROM suppliers WHERE name=?",(vals[0],)).fetchone(); con.close(); address.set(row[0] if row else "")
        def record_payment():
            sel=tree.selection()
            if not sel: messagebox.showwarning("Select supplier","Select a supplier first."); return
            supplier=tree.item(sel[0],"values")[0]
            con=db(); bought=con.execute("SELECT COALESCE(SUM(total),0) FROM purchases WHERE supplier_name=? AND LOWER(payment_mode)='credit'",(supplier,)).fetchone()[0]; paid=con.execute("SELECT COALESCE(SUM(amount),0) FROM supplier_payments WHERE supplier_name=?",(supplier,)).fetchone()[0]; con.close()
            due=max(0,float(bought)-float(paid))
            if due<=0: messagebox.showinfo("Supplier payment","No recorded credit purchase balance for this supplier."); return
            dlg=tk.Toplevel(win); dlg.title("Record Supplier Payment"); dlg.geometry("380x330"); dlg.transient(win); dlg.grab_set()
            tk.Label(dlg,text=supplier,font=("Segoe UI",12,"bold")).pack(pady=(14,5)); tk.Label(dlg,text="Recorded credit purchase balance: "+money(due)).pack()
            amt=tk.StringVar(value=f"{due:.2f}"); mode=tk.StringVar(value="Bank Transfer"); ref=tk.StringVar(); note=tk.StringVar()
            for label,var,opts in [("Payment Amount",amt,None),("Payment Mode",mode,["Cash","UPI","Card","Bank Transfer","Other"]),("Reference / UTR",ref,None),("Notes",note,None)]:
                tk.Label(dlg,text=label).pack(anchor="w",padx=22,pady=(7,0))
                if opts: ttk.Combobox(dlg,textvariable=var,values=opts,state="readonly").pack(fill="x",padx=22)
                else: ttk.Entry(dlg,textvariable=var).pack(fill="x",padx=22)
            def commit():
                try:
                    a=float(amt.get())
                    if a<=0 or a>due+0.009: raise ValueError("Enter an amount greater than zero and not more than the recorded balance.")
                    con=db(); con.execute("INSERT INTO supplier_payments(supplier_name,payment_date,amount,payment_mode,reference,notes) VALUES(?,?,?,?,?,?)",(supplier,date.today().strftime("%d-%m-%Y"),a,mode.get(),ref.get(),note.get())); con.commit(); con.close(); dlg.destroy(); refresh(); messagebox.showinfo("Payment saved","Supplier payment recorded.")
                except Exception as e: messagebox.showerror("Supplier payment",str(e))
            ttk.Button(dlg,text="Save Payment",command=commit,style="Accent.TButton").pack(pady=14)
        tree.bind("<<TreeviewSelect>>",select_supplier)
        bar=tk.Frame(win); bar.pack(fill="x",padx=12,pady=8)
        ttk.Button(bar,text="Save / Update Supplier",command=save_supplier,style="Accent.TButton").pack(side="left",padx=4)
        ttk.Button(bar,text="Record Supplier Payment",command=record_payment,style="Orange.TButton").pack(side="left",padx=4)
        ttk.Button(bar,text="Refresh",command=refresh).pack(side="left",padx=4); refresh()

    def expense_management(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Business Expenses"); win.geometry("900x590")
        form=tk.LabelFrame(win,text=" Record Business Expense ",padx=10,pady=8); form.pack(fill="x",padx=12,pady=10)
        dt=tk.StringVar(value=date.today().strftime("%d-%m-%Y")); cat=tk.StringVar(value="Rent"); desc=tk.StringVar(); amt=tk.StringVar(); mode=tk.StringVar(value="Cash"); note=tk.StringVar()
        fields=[("Date DD-MM-YYYY",dt,15),("Category",cat,18),("Description",desc,28),("Amount ₹",amt,13),("Payment",mode,15)]
        for label,var,w in fields:
            box=tk.Frame(form); box.pack(side="left",padx=5); tk.Label(box,text=label).pack(anchor="w")
            if var is cat: ttk.Combobox(box,textvariable=var,values=["Rent","Salary","Electricity","Internet","Transport","Repair & Maintenance","Office Supplies","Marketing","Bank Charges","Other"],width=w).pack()
            elif var is mode: ttk.Combobox(box,textvariable=var,values=["Cash","UPI","Card","Bank Transfer","Other"],state="readonly",width=w).pack()
            else: ttk.Entry(box,textvariable=var,width=w).pack()
        cols=("date","category","description","amount","mode")
        tree=ttk.Treeview(win,columns=cols,show="headings",height=16)
        for c,t,w in zip(cols,["Date","Category","Description","Amount","Payment Mode"],[120,170,300,140,140]): tree.heading(c,text=t); tree.column(c,width=w)
        tree.pack(fill="both",expand=True,padx=12,pady=8)
        total_lbl=tk.StringVar(value="Total expenses: ₹ 0.00"); tk.Label(win,textvariable=total_lbl,font=("Segoe UI",12,"bold"),fg=BLUE).pack(anchor="e",padx=18)
        def refresh():
            tree.delete(*tree.get_children()); con=db(); rows=con.execute("SELECT expense_date,category,description,amount,payment_mode FROM expenses ORDER BY id DESC").fetchall(); total=0
            for row in rows: total+=float(row[3] or 0); tree.insert("","end",values=(row[0],row[1],row[2],money(row[3]),row[4]))
            con.close(); total_lbl.set("All recorded expenses: "+money(total))
        def save():
            try:
                d=datetime.strptime(dt.get().strip(),"%d-%m-%Y").strftime("%d-%m-%Y"); a=float(amt.get())
                if not cat.get().strip() or a<=0: raise ValueError("Enter an expense category and an amount greater than zero.")
                con=db(); con.execute("INSERT INTO expenses(expense_date,category,description,amount,payment_mode,notes) VALUES(?,?,?,?,?,?)",(d,cat.get().strip(),desc.get().strip(),a,mode.get(),note.get())); con.commit(); con.close(); amt.set(""); desc.set(""); refresh(); messagebox.showinfo("Expense saved","Business expense recorded.")
            except Exception as e: messagebox.showerror("Expense",str(e))
        bar=tk.Frame(win); bar.pack(fill="x",padx=12,pady=8); ttk.Button(bar,text="Save Expense",command=save,style="Accent.TButton").pack(side="left"); ttk.Button(bar,text="Refresh",command=refresh).pack(side="left",padx=8); refresh()

    def profit_loss_report(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Profit & Loss (Estimate)"); win.geometry("820x570")
        month=date.today().strftime("%m-%Y"); con=db()
        sales=con.execute("SELECT COALESCE(SUM(subtotal-discount_amount),0),COALESCE(SUM(gst),0),COUNT(*) FROM invoices WHERE substr(invoice_date,4,7)=?",(month,)).fetchone()
        purchases=con.execute("SELECT COALESCE(SUM(total),0) FROM purchases WHERE substr(purchase_date,4,7)=?",(month,)).fetchone()[0]
        expenses=con.execute("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE substr(expense_date,4,7)=?",(month,)).fetchone()[0]
        supplier_due=con.execute("SELECT COALESCE(SUM(CASE WHEN LOWER(p.payment_mode)='credit' THEN p.total ELSE 0 END),0) FROM purchases p WHERE substr(p.purchase_date,4,7)=?",(month,)).fetchone()[0]
        # Estimate cost of goods sold using the latest unit cost currently stored per product.
        import ast
        cogs=0.0; cost_rows=0
        for items, in con.execute("SELECT items FROM invoices WHERE substr(invoice_date,4,7)=?",(month,)).fetchall():
            try:
                for item in ast.literal_eval(items or "[]"):
                    pname=str(item.get("description","")).strip(); q=float(item.get("qty",0) or 0)
                    rate=con.execute("SELECT unit_cost FROM inventory WHERE product_name=? COLLATE NOCASE",(pname,)).fetchone()
                    if rate and rate[0] is not None: cogs += q*float(rate[0]); cost_rows+=1
            except Exception: continue
        con.close()
        net=sales[0]-cogs-expenses
        tk.Label(win,text="SAI INFOTECH | MONTHLY PROFIT & LOSS",font=("Segoe UI",16,"bold"),fg=BLUE).pack(pady=(16,4))
        tk.Label(win,text="Current month: "+date.today().strftime("%B %Y"),font=("Segoe UI",10)).pack(pady=(0,12))
        rows=[("Sales before GST (after invoice discounts)",money(sales[0])),("GST collected (shown separately)",money(sales[1])),("Estimated cost of goods sold",money(cogs)),("Recorded business expenses",money(expenses)),("Estimated operating result",money(net)),("Purchases recorded this month",money(purchases)),("Credit purchases recorded this month",money(supplier_due))]
        panel=tk.Frame(win); panel.pack(fill="x",padx=35)
        for i,(label,value) in enumerate(rows):
            bg="#EAF0F8" if i in (0,4) else "white"; r=tk.Frame(panel,bg=bg,padx=12,pady=10); r.pack(fill="x",pady=2)
            tk.Label(r,text=label,bg=bg,fg=BLUE if i==4 else "#344A65",font=("Segoe UI",10,"bold" if i in (0,4) else "normal")).pack(side="left")
            tk.Label(r,text=value,bg=bg,fg=BLUE,font=("Segoe UI",11,"bold")).pack(side="right")
        note=("COGS estimate uses the latest unit cost currently stored for each tracked product; it is not historical FIFO/weighted-average costing. "
              "Items without a tracked unit cost are excluded from COGS ("+str(cost_rows)+" item lines had a cost available). "
              "This is a management estimate, not audited accounts or a tax filing report.")
        tk.Label(win,text=note,wraplength=760,justify="left",fg="#64748B",font=("Segoe UI",9)).pack(padx=24,pady=18)
        ttk.Button(win,text="Close",command=win.destroy).pack(pady=4)

    def inventory_window(self):
        win=tk.Toplevel(self.root); win.title("SAI INFOTECH | Stock & Inventory"); win.geometry("850x540")
        form=tk.LabelFrame(win,text=" Add / Update Stock ",padx=10,pady=8); form.pack(fill="x",padx=12,pady=10)
        name=tk.StringVar(); qty=tk.StringVar(value="0"); reorder=tk.StringVar(value="0"); unit=tk.StringVar(value="pcs")
        for label,var,w in [("Product name",name,28),("Current stock",qty,12),("Low-stock alert at",reorder,12),("Unit",unit,10)]:
            box=tk.Frame(form); box.pack(side="left",padx=5)
            tk.Label(box,text=label).pack(anchor="w"); ttk.Entry(box,textvariable=var,width=w).pack()
        tree=ttk.Treeview(win,columns=("product","qty","reorder","unit","status"),show="headings",height=14)
        for col,title,width in [("product","Product",300),("qty","Stock",100),("reorder","Alert Level",100),("unit","Unit",90),("status","Status",130)]:
            tree.heading(col,text=title); tree.column(col,width=width)
        tree.pack(fill="both",expand=True,padx=12,pady=6)
        def refresh():
            tree.delete(*tree.get_children())
            con=db()
            for pname,q,r,u in con.execute("SELECT product_name,stock_qty,reorder_level,unit FROM inventory ORDER BY product_name"):
                tree.insert("","end",values=(pname,q,r,u,"LOW STOCK" if q<=r else "In Stock"))
            con.close()
        def select_row(event=None):
            sel=tree.selection()
            if not sel:return
            vals=tree.item(sel[0],"values")
            name.set(vals[0]); qty.set(str(vals[1])); reorder.set(str(vals[2])); unit.set(vals[3])
        def save_stock():
            try:
                pname=name.get().strip(); q=float(qty.get()); r=float(reorder.get()); u=unit.get().strip() or "pcs"
                if not pname: raise ValueError("Enter a product name.")
                if q<0 or r<0: raise ValueError("Stock values cannot be negative.")
                con=db()
                con.execute("""INSERT INTO inventory(product_name,stock_qty,reorder_level,unit)
                    VALUES(?,?,?,?) ON CONFLICT(product_name) DO UPDATE SET
                    stock_qty=excluded.stock_qty,reorder_level=excluded.reorder_level,
                    unit=excluded.unit,updated_at=CURRENT_TIMESTAMP""",(pname,q,r,u))
                con.commit(); con.close()
                refresh(); messagebox.showinfo("Inventory","Stock saved. Matching invoice items will reduce stock automatically.")
            except Exception as e: messagebox.showerror("Inventory",str(e))
        def delete_stock():
            sel=tree.selection()
            if not sel:return
            pname=tree.item(sel[0],"values")[0]
            if messagebox.askyesno("Remove tracking",f"Stop tracking stock for {pname}?"):
                con=db(); con.execute("DELETE FROM inventory WHERE product_name=?",(pname,)); con.commit(); con.close(); refresh()
        tree.bind("<<TreeviewSelect>>",select_row)
        bar=tk.Frame(win); bar.pack(fill="x",padx=12,pady=8)
        ttk.Button(bar,text="Save / Update Stock",command=save_stock,style="Accent.TButton").pack(side="left",padx=4)
        ttk.Button(bar,text="Remove Stock Tracking",command=delete_stock).pack(side="left",padx=4)
        ttk.Button(bar,text="Refresh",command=refresh).pack(side="right",padx=4)
        refresh()

    def outstanding_window(self):
        win=tk.Toplevel(self.root); win.title("Customer Outstanding & Payments"); win.geometry("1000x560")
        cols=("invoice","date","customer","total","paid","due","status")
        tree=ttk.Treeview(win,columns=cols,show="headings",height=16)
        for c,t,w in zip(cols,["Invoice No","Date","Customer","Invoice Total","Paid","Balance Due","Status"],[130,90,190,120,120,120,100]):
            tree.heading(c,text=t); tree.column(c,width=w,anchor="w")
        tree.pack(fill="both",expand=True,padx=12,pady=10)
        total_due=tk.StringVar(value="Total outstanding: ₹ 0.00")
        tk.Label(win,textvariable=total_due,font=("Segoe UI",12,"bold"),fg=BLUE).pack(anchor="e",padx=18,pady=4)
        def refresh():
            tree.delete(*tree.get_children()); due_sum=0
            con=db()
            rows=con.execute("""SELECT i.invoice_no,i.invoice_date,i.customer,i.total,
                COALESCE((SELECT SUM(p.amount) FROM invoice_payments p WHERE p.invoice_no=i.invoice_no),0)
                FROM invoices i ORDER BY i.id DESC""").fetchall()
            for inv,dt,cust,total,paid in rows:
                due=max(0,float(total)-float(paid or 0))
                if due>0.009:
                    due_sum+=due
                    tree.insert("","end",values=(inv,dt,cust,money(total),money(paid),money(due),"DUE"))
            con.close(); total_due.set("Total outstanding: "+money(due_sum))
        def add_payment():
            sel=tree.selection()
            if not sel:
                messagebox.showwarning("Select invoice","Select an outstanding invoice first."); return
            inv=tree.item(sel[0],"values")[0]
            con=db()
            row=con.execute("""SELECT i.total,COALESCE((SELECT SUM(amount) FROM invoice_payments WHERE invoice_no=i.invoice_no),0)
                               FROM invoices i WHERE invoice_no=?""",(inv,)).fetchone()
            con.close()
            if not row:return
            due=round(float(row[0])-float(row[1]),2)
            dlg=tk.Toplevel(win); dlg.title("Record Customer Payment"); dlg.geometry("360x270"); dlg.transient(win); dlg.grab_set()
            tk.Label(dlg,text=f"Invoice {inv}",font=("Segoe UI",11,"bold")).pack(pady=(12,4))
            tk.Label(dlg,text=f"Balance due: {money(due)}").pack()
            amt=tk.StringVar(value=f"{due:.2f}"); mode=tk.StringVar(value="Cash"); note=tk.StringVar()
            for label,var,opts in [("Payment amount",amt,None),("Payment mode",mode,["Cash","UPI","Card","Bank Transfer","Other"]),("Notes",note,None)]:
                tk.Label(dlg,text=label).pack(anchor="w",padx=22,pady=(8,0))
                if opts: ttk.Combobox(dlg,textvariable=var,values=opts,state="readonly").pack(fill="x",padx=22)
                else: ttk.Entry(dlg,textvariable=var).pack(fill="x",padx=22)
            def commit_payment():
                try:
                    amount=float(amt.get())
                    if amount<=0 or amount>due+0.009: raise ValueError("Enter an amount greater than zero and not more than the balance due.")
                    con=db(); con.execute("INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes) VALUES(?,?,?,?,?)",
                        (inv,date.today().strftime("%d-%m-%Y"),amount,mode.get(),note.get()))
                    con.commit(); con.close(); dlg.destroy(); refresh()
                    messagebox.showinfo("Payment saved",f"Payment {money(amount)} recorded for {inv}.")
                except Exception as e: messagebox.showerror("Payment",str(e))
            ttk.Button(dlg,text="Save Payment",command=commit_payment,style="Accent.TButton").pack(pady=14)
        bar=tk.Frame(win); bar.pack(fill="x",padx=12,pady=8)
        ttk.Button(bar,text="Record Payment",command=add_payment,style="Orange.TButton").pack(side="left")
        ttk.Button(bar,text="Refresh",command=refresh).pack(side="left",padx=6)
        refresh()

    def sales_reports(self):
        win=tk.Toplevel(self.root); win.title("Sales Reports"); win.geometry("720x440")
        con=db()
        allrow=con.execute("SELECT COUNT(*),COALESCE(SUM(total),0),COALESCE(SUM(gst),0) FROM invoices").fetchone()
        month=date.today().strftime("%m-%Y")
        monrow=con.execute("""SELECT COUNT(*),COALESCE(SUM(total),0),COALESCE(SUM(gst),0)
            FROM invoices WHERE substr(invoice_date,4,7)=?""",(month,)).fetchone()
        mode_rows=con.execute("SELECT payment_mode,COUNT(*),COALESCE(SUM(total),0) FROM invoices GROUP BY payment_mode ORDER BY SUM(total) DESC").fetchall()
        low=con.execute("SELECT COUNT(*) FROM inventory WHERE stock_qty<=reorder_level").fetchone()[0]
        con.close()
        tk.Label(win,text="SAI INFOTECH | SALES SUMMARY",font=("Segoe UI",15,"bold"),fg=BLUE).pack(pady=14)
        grid=tk.Frame(win); grid.pack(fill="x",padx=18)
        cards=[("THIS MONTH – INVOICES",str(monrow[0])),("THIS MONTH – SALES",money(monrow[1])),("THIS MONTH – GST",money(monrow[2])),
               ("ALL-TIME – INVOICES",str(allrow[0])),("ALL-TIME – SALES",money(allrow[1])),("LOW-STOCK ITEMS",str(low))]
        for i,(label,value) in enumerate(cards):
            box=tk.LabelFrame(grid,text=label,padx=12,pady=12); box.grid(row=i//3,column=i%3,sticky="nsew",padx=5,pady=5)
            tk.Label(box,text=value,font=("Segoe UI",12,"bold"),fg=BLUE).pack()
        tk.Label(win,text="Sales by payment mode",font=("Segoe UI",10,"bold")).pack(anchor="w",padx=24,pady=(14,4))
        tree=ttk.Treeview(win,columns=("mode","count","sales"),show="headings",height=5)
        for c,t,w in [("mode","Payment Mode",200),("count","Invoices",100),("sales","Sales Total",180)]:
            tree.heading(c,text=t); tree.column(c,width=w)
        tree.pack(fill="x",padx=24)
        for row in mode_rows: tree.insert("","end",values=(row[0],row[1],money(row[2])))
        ttk.Button(win,text="Refresh Report",command=lambda:(win.destroy(),self.sales_reports())).pack(pady=12)

    def backup_database(self):
        import shutil
        from datetime import datetime
        if not DB_PATH.exists():
            messagebox.showwarning("Backup","No billing database found yet."); return
        default=f"SAI_INFOTECH_Backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        path=filedialog.asksaveasfilename(title="Save SAI INFOTECH backup",defaultextension=".zip",
            initialfile=default,filetypes=[("ZIP backup","*.zip")])
        if not path:return
        try:
            import zipfile
            with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
                z.write(DB_PATH,arcname="billing.db")
                if CONFIG_PATH.exists(): z.write(CONFIG_PATH,arcname="settings.txt")
            messagebox.showinfo("Backup completed",f"Backup saved successfully:\n{path}")
        except Exception as e: messagebox.showerror("Backup failed",str(e))

    def restore_database(self):
        import zipfile, shutil
        from datetime import datetime
        path=filedialog.askopenfilename(title="Select SAI INFOTECH backup",filetypes=[("ZIP backup","*.zip")])
        if not path:return
        try:
            with zipfile.ZipFile(path,"r") as z:
                names=set(z.namelist())
                if "billing.db" not in names:
                    raise ValueError("This ZIP does not contain billing.db and is not a valid SAI INFOTECH backup.")
                # Validate that the database can be opened before replacing the live file.
                temp=APP_DIR/"restore_validation.db"
                with z.open("billing.db") as source, open(temp,"wb") as target:
                    shutil.copyfileobj(source,target)
                test=sqlite3.connect(temp)
                tables={r[0] for r in test.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                test.close()
                if "invoices" not in tables:
                    temp.unlink(missing_ok=True)
                    raise ValueError("The selected backup does not contain the billing invoice database.")
                if DB_PATH.exists():
                    safety=APP_DIR/f"billing_before_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
                    shutil.copy2(DB_PATH,safety)
                shutil.move(str(temp),str(DB_PATH))
                if "settings.txt" in names:
                    with z.open("settings.txt") as source:
                        CONFIG_PATH.write_bytes(source.read())
            messagebox.showinfo("Restore completed","Backup restored successfully. Please close and reopen SAI INFOTECH Billing.")
        except Exception as e:
            messagebox.showerror("Restore failed",str(e))

    def product_names(self):
        try:
            con=db()
            names=[r[0] for r in con.execute("SELECT name FROM products ORDER BY name COLLATE NOCASE")]
            con.close()
            return names
        except Exception:
            return []

    def filter_products(self, event, combo, variable):
        if event.keysym in ("Up","Down","Left","Right","Return","Escape","Tab"):
            return
        typed=variable.get()
        if not typed.strip():
            combo["values"]=self.product_names()
            return
        matches=[name for name in self.product_names() if name.lower().startswith(typed.lower())]
        combo["values"]=matches
        if matches:
            combo.after_idle(lambda: combo.event_generate("<Down>"))

    def fill_product_rate(self, name_var, rate_var):
        try:
            con=db()
            row=con.execute("SELECT last_rate FROM products WHERE name=? COLLATE NOCASE",(name_var.get(),)).fetchone()
            con.close()
            if row and row[0] is not None:
                rate_var.set(f"{float(row[0]):.2f}")
        except Exception:
            pass

    def direct_print(self):
        if platform.system() != "Windows":
            messagebox.showwarning("Windows only", "Direct print is available in the Windows desktop version. Use Print / PDF on this system.")
            return
        self.export_pdf(open_after=False, after_print=True)

    def data(self):
        subtotal,gst,total=self.calc()
        items=[]
        for r in self.rows:
            try: q=float(r["qty"].get() or 0); rate=float(r["rate"].get() or 0)
            except: q=rate=0
            if r["desc"].get().strip() or q*rate:
                if q <= 0: raise ValueError(f"Quantity must be greater than zero for {r['desc'].get() or 'each item'}.")
                if rate < 0: raise ValueError("Product rate cannot be negative.")
                items.append({"description":r["desc"].get(),"qty":q,"rate":rate,"amount":q*rate})
        if not items: raise ValueError("Add at least one invoice item.")
        return {"invoice_no":self.invoice_no.get().strip(),"invoice_date":self.invoice_date.get().strip(),
        "customer":self.customer.get().strip(),"customer_address":self.customer_address.get().strip(),
        "customer_phone":self.customer_phone.get().strip(),"customer_gstin":self.customer_gstin.get().strip(),
        "bill_type":self.bill_type.get(),"payment_mode":self.payment.get(),"subtotal":subtotal,"gst":gst,"total":total,
        "tax_rate":float(self.tax_rate.get() or 0),"tax_mode":self.tax_mode.get(),
        "discount_pct":min(100,max(0,float(self.discount_pct.get() or 0))),
        "discount_amount":getattr(self,"discount_amount",0),"taxable_amount":getattr(self,"taxable_amount",subtotal),
        "items":items}

    def save_invoice(self):
        try:
            d=self.data()
        except Exception as e:
            messagebox.showerror("Check invoice",str(e)); return
        if not d["invoice_no"] or not d["customer"]:
            messagebox.showwarning("Required","Enter invoice number and customer name."); return
        con=db()
        try:
            # Check tracked stock before saving. Untracked products are unaffected.
            requested={}
            for item in d["items"]:
                pname=item["description"].strip()
                if pname:
                    requested[pname]=requested.get(pname,0)+float(item["qty"])
            for pname,needed in requested.items():
                stock=con.execute("SELECT stock_qty,unit FROM inventory WHERE product_name=? COLLATE NOCASE",(pname,)).fetchone()
                if stock and float(stock[0]) < needed:
                    raise ValueError(f"Insufficient stock for {pname}. Available: {stock[0]} {stock[1]}, required: {needed}.")
            con.execute("""INSERT INTO invoices(invoice_no,invoice_date,customer,customer_address,customer_phone,customer_gstin,bill_type,payment_mode,subtotal,gst,total,notes,items,tax_rate,tax_mode,discount_pct,discount_amount)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(d["invoice_no"],d["invoice_date"],d["customer"],d["customer_address"],d["customer_phone"],d["customer_gstin"],d["bill_type"],d["payment_mode"],d["subtotal"],d["gst"],d["total"],"",str(d["items"]),d["tax_rate"],d["tax_mode"],d["discount_pct"],d["discount_amount"]))
            for product in d["items"]:
                pname=product["description"].strip()
                if pname:
                    con.execute("INSERT INTO products(name,last_rate) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET last_rate=excluded.last_rate",
                                (pname,product["rate"]))
            # Reduce tracked stock once per product, using combined quantities across invoice rows.
            for pname,needed in requested.items():
                con.execute("""UPDATE inventory SET stock_qty=stock_qty-?, updated_at=CURRENT_TIMESTAMP
                               WHERE product_name=? COLLATE NOCASE""",(needed,pname))
            if d["payment_mode"].strip().lower() != "credit":
                con.execute("""INSERT INTO invoice_payments(invoice_no,payment_date,amount,payment_mode,notes)
                               VALUES(?,?,?,?,?)""",(d["invoice_no"],d["invoice_date"],d["total"],d["payment_mode"],"Invoice payment"))
            con.commit()
            self.save_customer_record(d)
            self._auto_push_invoice_bg(d)
            messagebox.showinfo("Saved",f"Invoice {d['invoice_no']} saved successfully.")
        except sqlite3.IntegrityError:
            con.rollback()
            messagebox.showerror("Duplicate invoice","This invoice number already exists. Click New Bill for the next number.")
        except Exception as e:
            con.rollback()
            messagebox.showerror("Could not save invoice",str(e))
        finally:
            con.close()

    def branding(self):
        win=tk.Toplevel(self.root); win.title("Company Signature & Seal"); win.geometry("500x220"); win.configure(bg=BG)
        tk.Label(win,text="Choose optional image files for the authorised signature and company seal.",bg=BG,wraplength=450).pack(pady=12)
        def choose(which):
            p=filedialog.askopenfilename(filetypes=[("Image files","*.png *.jpg *.jpeg *.webp")])
            if p:
                setattr(self,which,p)
                self._save_settings()
                messagebox.showinfo("Selected",f"{which.title()} image saved for future invoices.")
        ttk.Button(win,text="Select Signature Image",command=lambda:choose("signature")).pack(pady=8)
        ttk.Button(win,text="Select Seal Image",command=lambda:choose("seal")).pack(pady=8)
        tk.Label(win,text="For permanent use, keep the selected image files on this computer.",bg=BG,fg="#697A90").pack(pady=8)

    def export_pdf(self, d=None, open_after=True, paper=None, after_print=False):
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, A5
            from reportlab.lib.units import mm
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
        except ImportError:
            messagebox.showerror("Missing package","Install dependencies using: pip install -r requirements.txt"); return
        if d is None:
            try: d=self.data()
            except Exception as e: messagebox.showerror("Check invoice",str(e)); return
        if paper is None:
            paperwin=tk.Toplevel(self.root); paperwin.title("Choose print size"); paperwin.geometry("300x220"); paperwin.configure(bg=BG)
            tk.Label(paperwin,text="Select invoice paper size",bg=BG,font=("Segoe UI",11,"bold")).pack(pady=12)
            var=tk.StringVar(value="A4")
            for p in ["A4","A5","80mm Thermal","58mm Thermal"]:
                ttk.Radiobutton(paperwin,text=p,variable=var,value=p).pack(anchor="w",padx=65)
            def go():
                p=var.get(); paperwin.destroy(); self.export_pdf(d,open_after,p,after_print)
            ttk.Button(paperwin,text="Continue",command=go,style="Accent.TButton").pack(pady=12)
            return
        outdir=Path.home()/"Documents"/"SAI_INFOTECH_Invoices"; outdir.mkdir(parents=True,exist_ok=True)
        safe=d["invoice_no"].replace("/","-").replace("\\","-")
        path=outdir/f"{safe}_{paper.replace(' ','_')}.pdf"
        if paper=="A4": pagesize=A4; margin=14*mm
        elif paper=="A5": pagesize=A5; margin=9*mm
        else:
            width=(80 if paper.startswith("80") else 58)*mm
            height=max(140, 90+len(d["items"])*17)*mm
            pagesize=(width,height); margin=4*mm
        try:
            # Bundle DejaVu Sans with the app: unlike the built-in Helvetica font,
            # it contains the Indian Rupee glyph (₹) and is embedded in the PDF.
            font_name="Helvetica"
            font_regular = ASSET_DIR / "DejaVuSans.ttf"
            if font_regular.exists():
                pdfmetrics.registerFont(TTFont("SAIUnicode", str(font_regular)))
                font_bold = ASSET_DIR / "DejaVuSans-Bold.ttf"
                if font_bold.exists():
                    pdfmetrics.registerFont(TTFont("SAIUnicode-Bold", str(font_bold)))
                    pdfmetrics.registerFontFamily("SAIUnicode", normal="SAIUnicode",
                                                  bold="SAIUnicode-Bold",
                                                  italic="SAIUnicode", boldItalic="SAIUnicode-Bold")
                font_name="SAIUnicode"
            else:
                # Fallback to a Unicode-capable Windows font when available.
                for fp in [r"C:\\Windows\\Fonts\\arial.ttf", r"C:\\Windows\\Fonts\\Arial.ttf"]:
                    if os.path.exists(fp):
                        pdfmetrics.registerFont(TTFont("ArialUnicode",fp)); font_name="ArialUnicode"; break
            styles=getSampleStyleSheet()
            normal=ParagraphStyle("normal",parent=styles["Normal"],fontName=font_name,fontSize=8,leading=11)
            small=ParagraphStyle("small",parent=normal,fontSize=7,leading=9)
            header_style=ParagraphStyle("table_header",parent=small,
                                         fontName="SAIUnicode-Bold" if font_name=="SAIUnicode" and (ASSET_DIR/"DejaVuSans-Bold.ttf").exists() else font_name,
                                         textColor=colors.white)
            title=ParagraphStyle("title",parent=normal,fontSize=17,leading=20,textColor=colors.HexColor(BLUE),spaceAfter=3)
            story=[]
            if LOGO_PATH.exists() and paper in ("A4","A5"):
                try:
                    from PIL import Image
                    from reportlab.lib.utils import ImageReader
                    im=Image.open(LOGO_PATH).convert("RGB")
                    import io
                    b=io.BytesIO(); im.save(b,format="PNG"); b.seek(0)
                    logo=RLImage(b,width=25*mm,height=17*mm)
                except: logo=""
            else: logo=""
            company=Paragraph(f"<b>{COMPANY['name']}</b><br/>{COMPANY['address']}<br/>Phone: {COMPANY['phone']}<br/>GSTIN: {COMPANY['gstin']}",normal)
            head=Table([[logo,company,Paragraph(f"<b>{d['bill_type'].upper()}</b><br/>Invoice: {d['invoice_no']}<br/>Date: {d['invoice_date']}",normal)]],colWidths=[28*mm if paper in ("A4","A5") else 1, None, 45*mm if paper in ("A4","A5") else 1])
            head.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LINEBELOW",(0,0),(-1,-1),1,colors.HexColor(ORANGE)),("BOTTOMPADDING",(0,0),(-1,-1),8)]))
            story += [head,Spacer(1,7)]
            cust=f"<b>Bill To:</b> {d['customer']}<br/>{d['customer_address']}<br/>Phone: {d['customer_phone']}<br/>GSTIN: {d['customer_gstin']}"
            story += [Paragraph(cust,normal),Spacer(1,8)]
            data=[[Paragraph("<b>SL NO</b>",header_style),Paragraph("<b>Description</b>",header_style),Paragraph("<b>Qty</b>",header_style),Paragraph("<b>Rate</b>",header_style),Paragraph("<b>Amount</b>",header_style)]]
            for i,it in enumerate(d["items"],1):
                data.append([str(i),Paragraph(it["description"] or "-",small),f"{it['qty']:g}",f"₹ {it['rate']:,.2f}",f"₹ {it['amount']:,.2f}"])
            if paper.startswith("80"): widths=[6*mm, None, 10*mm, 15*mm, 16*mm]
            elif paper.startswith("58"): widths=[4*mm, None, 6*mm, 10*mm, 11*mm]
            elif paper=="A5": widths=[18*mm, 39*mm, 13*mm, 28*mm, 32*mm]
            else: widths=[16*mm, 81*mm, 18*mm, 32*mm, 35*mm]
            tab=Table(data,colWidths=widths,repeatRows=1)
            tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor(BLUE)),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.35,colors.HexColor("#CBD5E1")),("FONTNAME",(0,0),(-1,-1),font_name),("VALIGN",(0,0),(-1,-1),"TOP"),("ALIGN",(2,1),(-1,-1),"RIGHT"),("FONTSIZE",(0,0),(-1,-1),7.5 if paper=="A4" else 7),("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),6),("BOTTOMPADDING",(0,0),(-1,-1),6)]))
            # Add a clearer breathing gap between the product table and totals.
            story += [tab,Spacer(1,17)]
            rate=d["tax_rate"]
            discount_amount = float(d.get("discount_amount", 0) or 0)
            summary=[[ "Subtotal",money(d["subtotal"]) ]]
            if discount_amount:
                summary += [[f"Discount ({float(d.get('discount_pct',0) or 0):g}%)", "- " + money(discount_amount)],
                            ["Taxable Amount", money(max(0,d["subtotal"]-discount_amount))]]
            if d["bill_type"]=="GST Invoice":
                if d["tax_mode"].startswith("Intra"):
                    summary += [[f"CGST ({rate/2:g}%)",money(d["gst"]/2)],[f"SGST ({rate/2:g}%)",money(d["gst"]/2)]]
                else: summary += [[f"IGST ({rate:g}%)",money(d["gst"])]]
            summary += [["GRAND TOTAL",money(d["total"])]]
            st=Table(summary,colWidths=[45*mm if paper.startswith("5") or paper.startswith("8") else 55*mm,45*mm if paper.startswith("5") or paper.startswith("8") else 45*mm],hAlign="RIGHT")
            st.setStyle(TableStyle([("ALIGN",(1,0),(1,-1),"RIGHT"),("FONTNAME",(0,0),(-1,-1),font_name),("FONTNAME",(0,-1),(-1,-1),"SAIUnicode-Bold" if font_name=="SAIUnicode" and (ASSET_DIR/"DejaVuSans-Bold.ttf").exists() else font_name),("TEXTCOLOR",(0,-1),(-1,-1),colors.HexColor(BLUE)),("LINEABOVE",(0,-1),(-1,-1),1,colors.HexColor(ORANGE)),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
            emphasis_style=ParagraphStyle(
                "invoice_emphasis", parent=small, fontSize=9.5, leading=12,
                fontName="SAIUnicode-Bold" if font_name=="SAIUnicode" and (ASSET_DIR/"DejaVuSans-Bold.ttf").exists() else "Helvetica-Bold"
            )
            story += [
                st, Spacer(1,6),
                Paragraph("<b>Amount in Words:</b> <b>"+amount_words(d["total"])+"</b>",emphasis_style),
                Spacer(1,6),
                Paragraph("<b>Payment Mode:</b> <b>"+d["payment_mode"]+"</b>",emphasis_style),
                Spacer(1,14)
            ]
            if d["bill_type"]=="Non-GST Bill": story.append(Paragraph("This is a non-GST bill. GST has not been charged.",small))
            thank_you_style=ParagraphStyle(
                "thank_you_center", parent=normal, alignment=1
            )
            story += [Paragraph("Thank you for your business!",thank_you_style),Spacer(1,16)]
            if paper in ("A4","A5"):
                if self.signature and os.path.exists(self.signature):
                    try:
                        customer_mark=RLImage(self.signature,width=30*mm,height=12*mm)
                    except Exception:
                        customer_mark=Paragraph("________________________",small)
                else:
                    customer_mark=Paragraph("________________________",small)

                company_style=ParagraphStyle(
                    "company_signature_right_v10", parent=small,
                    alignment=2, rightIndent=0, leftIndent=0
                )
                company_text=Paragraph(
                    "<b>For SAI INFOTECH</b><br/>Authorised Signature",
                    company_style
                )

                # Clean two-sided signature row: customer at the far left,
                # company authorisation at the far right. Company Seal is
                # intentionally omitted from the invoice PDF.
                printable_width=pagesize[0]-(2*margin)
                if paper=="A5":
                    customer_col=55*mm
                else:
                    customer_col=70*mm
                company_col=printable_width-customer_col
                customer_block=Table(
                    [["Customer Signature"],[customer_mark]],
                    colWidths=[customer_col], hAlign="LEFT"
                )
                customer_block.setStyle(TableStyle([
                    ("ALIGN",(0,0),(-1,-1),"LEFT"),
                    ("VALIGN",(0,0),(-1,-1),"BOTTOM"),
                    ("LEFTPADDING",(0,0),(-1,-1),0),
                    ("RIGHTPADDING",(0,0),(-1,-1),0),
                    ("TOPPADDING",(0,0),(-1,-1),0),
                    ("BOTTOMPADDING",(0,0),(-1,-1),0),
                ]))
                sig=Table(
                    [[customer_block,company_text]],
                    colWidths=[customer_col,company_col],hAlign="LEFT"
                )
                sig.setStyle(TableStyle([
                    ("VALIGN",(0,0),(-1,-1),"BOTTOM"),
                    ("ALIGN",(0,0),(0,0),"LEFT"),
                    ("ALIGN",(1,0),(1,0),"RIGHT"),
                    ("LEFTPADDING",(0,0),(-1,-1),0),
                    ("RIGHTPADDING",(0,0),(-1,-1),0),
                    ("TOPPADDING",(0,0),(-1,-1),0),
                    ("BOTTOMPADDING",(0,0),(-1,-1),0),
                ]))
                story.append(sig)
            else:
                story.append(Paragraph("For SAI INFOTECH • Authorised Signature",small))
            doc=SimpleDocTemplate(str(path),pagesize=pagesize,rightMargin=margin,leftMargin=margin,topMargin=margin,bottomMargin=margin)
            doc.build(story)
            if after_print:
                if platform.system()=="Windows":
                    os.startfile(str(path), "print")
                    messagebox.showinfo("Sent to printer", "The invoice has been sent to your Windows default printer. Check the printer queue.")
                else:
                    messagebox.showwarning("Direct print", "Direct printing is supported in this Windows build. The PDF has been saved.")
            elif open_after:
                if platform.system()=="Windows": os.startfile(str(path))
                else: subprocess.Popen(["xdg-open",str(path)])
            messagebox.showinfo("PDF created",f"Invoice PDF saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("PDF error",f"Could not create invoice PDF:\n{e}")

    def history(self):
        win=tk.Toplevel(self.root); win.title("Invoice History"); win.geometry("850x480")
        cols=("invoice_no","invoice_date","customer","bill_type","payment_mode","total")
        tree=ttk.Treeview(win,columns=cols,show="headings")
        for c,title,w in zip(cols,["Invoice No","Date","Customer","Type","Payment","Total"],[120,90,210,110,110,120]):
            tree.heading(c,text=title); tree.column(c,width=w)
        tree.pack(fill="both",expand=True,padx=12,pady=12)
        con=db()
        for row in con.execute("SELECT invoice_no,invoice_date,customer,bill_type,payment_mode,total FROM invoices ORDER BY id DESC"):
            tree.insert("","end",values=(row[0],row[1],row[2],row[3],row[4],money(row[5])))
        con.close()
        def reprint():
            sel=tree.selection()
            if not sel: return
            inv=tree.item(sel[0],"values")[0]
            con=db(); row=con.execute("SELECT invoice_no,invoice_date,customer,customer_address,customer_phone,customer_gstin,bill_type,payment_mode,subtotal,gst,total,items,tax_rate,tax_mode,discount_pct,discount_amount FROM invoices WHERE invoice_no=?",(inv,)).fetchone(); con.close()
            if not row: return
            import ast
            its=ast.literal_eval(row[11])
            d={"invoice_no":row[0],"invoice_date":row[1],"customer":row[2],"customer_address":row[3],"customer_phone":row[4],"customer_gstin":row[5],"bill_type":row[6],"payment_mode":row[7],"subtotal":row[8],"gst":row[9],"total":row[10],"items":its,"tax_rate":row[12],"tax_mode":row[13],"discount_pct":row[14] or 0,"discount_amount":row[15] or 0}
            self.export_pdf(d)
        ttk.Button(win,text="Reprint selected invoice (PDF)",command=reprint,style="Accent.TButton").pack(pady=(0,12))

    def new_bill(self):
        for v in (self.customer,self.customer_address,self.customer_phone,self.customer_gstin): v.set("")
        if hasattr(self,"customer_lookup_status"): self.customer_lookup_status.config(text="")
        self.invoice_no.set(next_invoice()); self.invoice_date.set(date.today().strftime("%d-%m-%Y"))
        self.bill_type.set("GST Invoice"); self.payment.set("Cash"); self.discount_pct.set("0")
        for r in list(self.rows): self.remove_item(r)
        if not self.rows: self.add_item()
        self.refresh_totals()

def show_login_window(parent=None):
    """Branded Windows Login dialog required before opening SAI INFOTECH Billing."""
    win = tk.Toplevel(parent) if parent else tk.Tk()
    win.title("SAI INFOTECH | Sign In")
    win.configure(bg=BG)
    if ICON_PATH.exists():
        try:
            win.iconbitmap(str(ICON_PATH))
        except Exception:
            pass

    authenticated = {"ok": False}

    header = tk.Frame(win, bg=BLUE, padx=22, pady=16)
    header.pack(side="top", fill="x")
    tk.Label(header, text="SAI INFOTECH", bg=BLUE, fg="white", font=("Segoe UI", 18, "bold")).pack(anchor="w")
    neon_badge = "Neon Cloud Connected" if get_neon_url(direct=False) else "Local Mode"
    tk.Label(header, text=f"Premium Billing v14  •  {neon_badge}", bg=BLUE, fg="#DCE9FA", font=("Segoe UI", 9, "bold")).pack(anchor="w")

    footer = tk.Frame(win, bg="#E5ECF6", padx=22, pady=14)
    footer.pack(side="bottom", fill="x")

    body = tk.Frame(win, bg=BG, padx=24, pady=18)
    body.pack(side="top", fill="both", expand=True)

    user_var = tk.StringVar()
    pass_var = tk.StringVar()
    show_var = tk.BooleanVar(value=False)
    err_var = tk.StringVar()

    tk.Label(body, text="Username", bg=BG, fg=BLUE, font=("Segoe UI", 9, "bold")).pack(anchor="w")
    u_entry = ttk.Entry(body, textvariable=user_var, width=36)
    u_entry.pack(fill="x", pady=(4, 12))

    tk.Label(body, text="Password", bg=BG, fg=BLUE, font=("Segoe UI", 9, "bold")).pack(anchor="w")
    p_entry = ttk.Entry(body, textvariable=pass_var, width=36, show="*")
    p_entry.pack(fill="x", pady=(4, 6))

    def toggle_show():
        p_entry.config(show="" if show_var.get() else "*")

    ttk.Checkbutton(body, text="Show password", variable=show_var, command=toggle_show).pack(anchor="w", pady=(0, 8))
    err_lbl = tk.Label(body, textvariable=err_var, bg=BG, fg="#B91C1C", font=("Segoe UI", 9, "bold"), wraplength=340, justify="left")
    err_lbl.pack(anchor="w")

    def try_login(event=None):
        err_lbl.config(fg="#334E68")
        err_var.set("Verifying credentials...")
        win.update()
        ok, msg = authenticate_user(user_var.get(), pass_var.get())
        if ok:
            authenticated["ok"] = True
            win.destroy()
        else:
            err_lbl.config(fg="#B91C1C")
            err_var.set(msg)
            pass_var.set("")
            p_entry.focus_set()

    tk.Button(
        footer, text="Exit", command=win.destroy,
        bg="#FFFFFF", fg="#26364A", activebackground="#DCE4F0",
        font=("Segoe UI", 10), padx=18, pady=7, relief="solid", bd=1, cursor="hand2"
    ).pack(side="right", padx=(10, 0))
    tk.Button(
        footer, text="Sign In", command=try_login,
        bg=BLUE, fg="white", activebackground="#24579A", activeforeground="white",
        font=("Segoe UI", 10, "bold"), padx=24, pady=8, relief="flat", bd=0, cursor="hand2"
    ).pack(side="right")

    u_entry.bind("<Return>", lambda e: p_entry.focus_set())
    p_entry.bind("<Return>", try_login)
    win.protocol("WM_DELETE_WINDOW", win.destroy)

    win.update_idletasks()
    w = max(420, win.winfo_reqwidth() + 24)
    h = max(330, win.winfo_reqheight() + 16)
    x = max(0, (win.winfo_screenwidth() - w) // 2)
    y = max(0, (win.winfo_screenheight() - h) // 2)
    win.geometry(f"{w}x{h}+{x}+{y}")
    win.minsize(w, h)
    u_entry.focus_set()

    if parent:
        win.transient(parent)
        win.grab_set()
        parent.wait_window(win)
    else:
        win.mainloop()
    return authenticated["ok"]

if __name__=="__main__":
    if show_login_window():
        root=tk.Tk()
        app=BillingApp(root)
        if get_neon_url(direct=False) and app.cloud_auto_sync:
            threading.Thread(target=app._quiet_neon_sync, daemon=True).start()
        root.mainloop()

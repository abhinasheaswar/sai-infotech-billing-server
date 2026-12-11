"""
Shared formatting, GST/Non-GST, UPI QR, and Indian Rupee helpers for
both the Web Cloud Server and the Windows Desktop (.exe) app.
"""

import base64
import io
from datetime import date, datetime
from typing import Optional
from urllib.parse import quote


def normalize_phone(value) -> str:
    digits = "".join(ch for ch in str(value or "") if ch.isdigit())
    return digits[-10:] if len(digits) >= 10 else digits


def format_money(value) -> str:
    try:
        v = float(value or 0)
    except Exception:
        v = 0.0
    neg = v < 0
    v = abs(v)
    whole = int(v)
    frac = f"{v - whole:.2f}"[1:]
    s = str(whole)
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        s = ",".join(groups) + "," + last3
    return f"{'-' if neg else ''}₹ {s}{frac}"


def amount_words(n) -> str:
    ones = [
        "Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine",
        "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen",
    ]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def under1000(x: int) -> str:
        out = ""
        if x >= 100:
            out += ones[x // 100] + " Hundred"
            x %= 100
            if x:
                out += " "
        if x >= 20:
            out += tens[x // 10]
            if x % 10:
                out += " " + ones[x % 10]
        elif x:
            out += ones[x]
        return out

    try:
        total_p = int(round(abs(float(n or 0)) * 100))
    except Exception:
        total_p = 0
    rupees = total_p // 100
    paise = total_p % 100
    if rupees == 0:
        words = "Zero"
    else:
        parts = []
        for value, label in [(10000000, "Crore"), (100000, "Lakh"), (1000, "Thousand"), (1, "")]:
            q, rupees = divmod(rupees, value)
            if q:
                parts.append(under1000(q) + ((" " + label) if label else ""))
        words = " ".join(parts)
    result = "Indian Rupees " + words
    if paise:
        result += " and " + under1000(paise) + " Paise"
    return result + " Only"


def is_gst_bill(bill_type: str = "", gst_amount: float = 0.0, tax_rate: float = 0.0) -> bool:
    bt = str(bill_type or "").strip().lower()
    if "non" in bt:
        return False
    if float(gst_amount or 0) > 0.001:
        return True
    if bt.startswith("gst") and float(tax_rate or 0) > 0.001:
        return True
    return False


def get_invoice_print_title(bill_type: str = "", gst_amount: float = 0.0, tax_rate: float = 0.0, is_quotation: bool = False) -> str:
    """
    CRITICAL PRINT RULE:
    - GST bill (tax > 0): 'GST INVOICE' (or 'QUOTATION')
    - Non-GST bill: clean 'INVOICE' — NEVER mentions 'Non-GST' or 'NON-GST' anywhere!
    """
    if is_quotation:
        return "QUOTATION"
    return "GST INVOICE" if is_gst_bill(bill_type, gst_amount, tax_rate) else "INVOICE"


def build_upi_uri(upi_id: str, payee_name: str, amount: float = 0.0, doc_no: str = "") -> str:
    uid = str(upi_id or "").strip()
    if not uid:
        return ""
    pn = str(payee_name or "SAI INFOTECH").strip() or "SAI INFOTECH"
    params = [f"pa={quote(uid, safe='@._-')}", f"pn={quote(pn)}", "cu=INR"]
    try:
        amt = float(amount or 0)
        if amt > 0:
            params.append(f"am={amt:.2f}")
    except Exception:
        pass
    if doc_no:
        params.append(f"tn={quote(str(doc_no).strip())}")
    return "upi://pay?" + "&".join(params)


def decode_base64_image_bytes(b64_str: str) -> Optional[bytes]:
    raw = str(b64_str or "").strip()
    if not raw:
        return None
    if raw.startswith("data:") and "," in raw:
        raw = raw.split(",", 1)[1]
    try:
        return base64.b64decode(raw)
    except Exception:
        return None


def resize_image_to_png_base64(image_bytes: bytes, max_dim: int = 512) -> str:
    from PIL import Image
    im = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    if max(im.size) > max_dim:
        im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def generate_upi_qr_png_bytes(upi_uri: str, box_size: int = 10, border: int = 2) -> Optional[bytes]:
    if not upi_uri:
        return None
    try:
        import qrcode
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=box_size,
            border=border,
        )
        qr.add_data(upi_uri)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception:
        return None


def resolve_upi_qr_png_bytes(settings: dict, amount: float = 0.0, doc_no: str = "") -> Optional[bytes]:
    if not settings or not settings.get("upi_enabled"):
        return None
    uploaded_b64 = str(settings.get("upi_qr_base64") or "").strip()
    if uploaded_b64:
        decoded = decode_base64_image_bytes(uploaded_b64)
        if decoded:
            return decoded
    upi_id = str(settings.get("upi_id") or "").strip()
    if upi_id:
        uri = build_upi_uri(upi_id, settings.get("upi_name") or settings.get("business_name") or "SAI INFOTECH", amount, doc_no)
        return generate_upi_qr_png_bytes(uri)
    return None


def normalize_date_dmy(val: str) -> str:
    s = str(val or "").strip()
    if not s:
        return date.today().strftime("%d-%m-%Y")
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%y"):
        try:
            return datetime.strptime(s, fmt).strftime("%d-%m-%Y")
        except Exception:
            pass
    return s


def dmy_month_key(val: str) -> str:
    d = normalize_date_dmy(val)
    return d[3:10] if len(d) >= 10 else ""


def format_staff_display_name(full_name: str = "", username: str = "") -> str:
    """Return clean human display name (e.g., 'Akhil', 'Roshan', 'SAI INFOTECH') — never 'sai_<name>'."""
    fn = str(full_name or "").strip()
    un = str(username or "").strip()
    un_clean = un.lower().replace(" ", "")
    if un_clean == "saiinfotech":
        return "SAI INFOTECH"
    if fn and not fn.lower().startswith("sai_"):
        if fn == fn.lower():
            return " ".join(w.capitalize() for w in fn.split())
        return fn
    raw = fn if fn else un
    if not raw:
        return ""
    if raw.lower().startswith("sai_"):
        raw = raw[4:]
    raw = raw.replace("_", " ").strip()
    if raw.lower().replace(" ", "") in ("saiinfotech", "sai infotech"):
        return "SAI INFOTECH"
    return " ".join(w.capitalize() for w in raw.split()) if raw else un

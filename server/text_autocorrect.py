"""
Exact Python port of SAI INFOTECH TextAutoCorrector:
- Fixes 140+ common IT/hardware/billing spelling mistakes
- Preserves technical acronyms (USB, SSD, NVMe, HDMI, UPS, CCTV, 256GB, etc.)
- Normalizes capitalization cleanly
- Performs Levenshtein fuzzy matching while guarding numeric capacities (128GB vs 256GB)
"""

import re
from typing import Iterable, Optional, Tuple

WORD_CORRECTIONS = {
    "keybord": "Keyboard", "keybaord": "Keyboard", "keybords": "Keyboards", "keboard": "Keyboard",
    "wirless": "Wireless", "wireles": "Wireless", "wirelss": "Wireless", "wirles": "Wireless",
    "mose": "Mouse", "mouce": "Mouse", "mous": "Mouse", "opticl": "Optical", "opticall": "Optical",
    "blutooth": "Bluetooth", "bluetoth": "Bluetooth", "bluethooth": "Bluetooth", "bluetooth": "Bluetooth",
    "webcm": "Webcam", "webacm": "Webcam", "hedphone": "Headphone", "headfone": "Headphone",
    "headset": "Headset", "hedset": "Headset", "speker": "Speaker", "spekar": "Speaker", "spekers": "Speakers",
    "microfone": "Microphone", "mikrophone": "Microphone", "joystik": "Joystick", "gamepd": "Gamepad", "mousepd": "Mousepad",
    "printr": "Printer", "prntr": "Printer", "priter": "Printer", "prnter": "Printer",
    "scannr": "Scanner", "scaner": "Scanner", "lazer": "Laser", "lazerjet": "LaserJet", "laserjet": "LaserJet",
    "inkjt": "Inkjet", "inkjet": "Inkjet", "ecotank": "EcoTank", "tonar": "Toner", "toner": "Toner",
    "cartige": "Cartridge", "cartidge": "Cartridge", "cartrige": "Cartridge", "cartrdge": "Cartridge",
    "cartrig": "Cartridge", "catridge": "Cartridge", "ribbn": "Ribbon", "drumm": "Drum",
    "refil": "Refill", "refill": "Refill", "thrmal": "Thermal", "termal": "Thermal",
    "reciept": "Receipt", "receit": "Receipt", "recipt": "Receipt", "barcod": "Barcode", "barcde": "Barcode",
    "pendrv": "Pen Drive", "pendrive": "Pen Drive", "hardisk": "Hard Disk", "harddisk": "Hard Disk",
    "hardrive": "Hard Drive", "memry": "Memory", "memori": "Memory", "flashdrv": "Flash Drive",
    "extrnal": "External", "extrenal": "External", "intrnal": "Internal", "portble": "Portable", "portabl": "Portable", "storge": "Storage",
    "laptp": "Laptop", "labtop": "Laptop", "lapotp": "Laptop", "desktp": "Desktop", "deskop": "Desktop",
    "computr": "Computer", "compter": "Computer", "monitr": "Monitor", "moniter": "Monitor", "mntr": "Monitor",
    "proccesor": "Processor", "procesor": "Processor", "processr": "Processor",
    "mothrboard": "Motherboard", "motherbord": "Motherboard", "moterboard": "Motherboard",
    "grafics": "Graphics", "graphcs": "Graphics", "cabnet": "Cabinet", "cabinat": "Cabinet", "chasis": "Chassis",
    "smps": "SMPS", "coolr": "Cooler", "heatsnk": "Heatsink",
    "batry": "Battery", "batery": "Battery", "battrey": "Battery", "battry": "Battery",
    "adpter": "Adapter", "adaptor": "Adapter", "chager": "Charger", "chargr": "Charger", "chargar": "Charger",
    "powr": "Power", "suplly": "Supply", "suply": "Supply", "invertor": "Inverter", "stablizer": "Stabilizer", "stabilzer": "Stabilizer",
    "routr": "Router", "roter": "Router", "modm": "Modem", "swich": "Switch", "swutch": "Switch",
    "ethrnet": "Ethernet", "ethenet": "Ethernet", "cabls": "Cables", "cabl": "Cable", "cabel": "Cable",
    "conector": "Connector", "conectr": "Connector", "connectr": "Connector", "convrter": "Converter", "convertr": "Converter",
    "extensn": "Extension", "extention": "Extension", "extnsion": "Extension",
    "camra": "Camera", "camara": "Camera", "survellance": "Surveillance", "surveilance": "Surveillance", "survillance": "Surveillance",
    "antena": "Antenna", "repeter": "Repeater", "repeator": "Repeater",
    "antivrus": "Antivirus", "antivirs": "Antivirus", "instalation": "Installation", "installtion": "Installation", "instaltion": "Installation",
    "formating": "Formatting", "formattng": "Formatting", "reparing": "Repairing", "repar": "Repair",
    "maintanance": "Maintenance", "maintenence": "Maintenance", "maintainance": "Maintenance",
    "servcing": "Servicing", "srvice": "Service", "servis": "Service", "upgrde": "Upgrade", "upgrd": "Upgrade",
    "configration": "Configuration", "configuraton": "Configuration", "troublshoot": "Troubleshooting",
    "softwre": "Software", "hardwre": "Hardware", "waranty": "Warranty", "warrnty": "Warranty",
    "replcment": "Replacement", "replacment": "Replacement", "accesories": "Accessories", "accessries": "Accessories",
    "accesory": "Accessory", "stationry": "Stationery", "statonery": "Stationery",
    "lamintion": "Lamination", "photocpy": "Photocopy", "xrox": "Xerox",
    "custmer": "Customer", "customr": "Customer", "custmor": "Customer", "compny": "Company",
    "enterprices": "Enterprises", "enterprizes": "Enterprises", "entp": "Enterprises",
    "traders": "Traders", "tradrs": "Traders", "solutins": "Solutions", "solutons": "Solutions",
    "systms": "Systems", "systm": "System", "techology": "Technology", "technlogy": "Technology",
    "infotech": "Infotech", "electrncs": "Electronics", "eletronics": "Electronics",
    "communcation": "Communication", "associats": "Associates", "distrbutors": "Distributors", "distributrs": "Distributors",
    "offce": "Office", "ofice": "Office", "streat": "Street", "stret": "Street", "roadd": "Road",
    "bulding": "Building", "bilding": "Building", "complx": "Complex", "florr": "Floor",
    "markt": "Market", "markett": "Market", "jnction": "Junction", "juncion": "Junction",
    "nagar": "Nagar", "distict": "District", "distrct": "District", "kerala": "Kerala",
    "trivandrum": "Thiruvananthapuram", "tvm": "Thiruvananthapuram",
    "eletricity": "Electricity", "electrcity": "Electricity", "intenet": "Internet", "internett": "Internet",
    "brodband": "Broadband", "rechage": "Recharge", "statinary": "Stationery", "curier": "Courier", "coureir": "Courier",
    "salry": "Salary", "sallary": "Salary", "rentt": "Rent", "maintance": "Maintenance",
    "travell": "Travel", "trvel": "Travel", "fule": "Fuel", "petrl": "Petrol", "disel": "Diesel", "diesl": "Diesel",
}

PRESERVE_ACRONYMS = {
    "usb": "USB", "ssd": "SSD", "hdd": "HDD", "nvme": "NVMe", "m.2": "M.2", "ram": "RAM", "rom": "ROM",
    "cpu": "CPU", "gpu": "GPU", "hdmi": "HDMI", "vga": "VGA", "dvi": "DVI", "dp": "DP",
    "lan": "LAN", "wan": "WAN", "wifi": "Wi-Fi", "wi-fi": "Wi-Fi", "ups": "UPS", "smps": "SMPS",
    "cctv": "CCTV", "dvr": "DVR", "nvr": "NVR", "ip": "IP", "poe": "PoE", "cat6": "CAT6", "cat5e": "CAT5e", "rj45": "RJ45",
    "led": "LED", "lcd": "LCD", "ips": "IPS", "fhd": "FHD", "uhd": "UHD", "4k": "4K", "2k": "2K", "hd": "HD",
    "otg": "OTG", "pd": "PD", "qc": "QC", "ac": "AC", "dc": "DC", "pc": "PC", "os": "OS", "gst": "GST", "hsn": "HSN", "sac": "SAC",
    "hp": "HP", "dell": "Dell", "asus": "ASUS", "acer": "Acer", "lenovo": "Lenovo", "msi": "MSI", "lg": "LG", "tvs": "TVS",
    "tp-link": "TP-Link", "tplink": "TP-Link", "d-link": "D-Link", "dlink": "D-Link", "wd": "WD", "rgb": "RGB",
    "ddr3": "DDR3", "ddr4": "DDR4", "ddr5": "DDR5", "sata": "SATA", "pcie": "PCIe",
    "type-c": "Type-C", "typec": "Type-C", "usb-c": "USB-C", "usbc": "USB-C", "2.4g": "2.4G", "5g": "5G", "bt": "BT",
    "a4": "A4", "a3": "A3", "a5": "A5", "12v": "12V", "5v": "5V", "24v": "24V",
    "amc": "AMC", "sai": "SAI", "it": "IT", "id": "ID", "upi": "UPI", "qr": "QR", "pos": "POS", "b2b": "B2B", "b2c": "B2C",
}

_CAP_UNITS_RE = re.compile(r"^(\d+)(gb|tb|mb|kb|mah|va|kva|w|hz|ghz|mhz|v|a|mm|cm|m|ft|inch|in|pcs|nos)$", re.I)
_MULTI_SPACE_RE = re.compile(r"\s+")
_NUM_TOKENS_RE = re.compile(r"\d+(?:\.\d+)?(?:gb|tb|mb|kb|mah|va|kva|w|hz|ghz|mhz|v|a|mm|cm|m|ft|inch|in)?", re.I)


def _correct_token(token: str) -> str:
    if not token:
        return token
    m = re.match(r"^([^A-Za-z0-9]*)([A-Za-z0-9.\-/]+)([^A-Za-z0-9]*)$", token)
    if not m:
        return token
    lead, core, trail = m.groups()
    lc = core.lower()
    if lc in WORD_CORRECTIONS:
        return f"{lead}{WORD_CORRECTIONS[lc]}{trail}"
    if lc in PRESERVE_ACRONYMS:
        return f"{lead}{PRESERVE_ACRONYMS[lc]}{trail}"
    cap_m = _CAP_UNITS_RE.match(core)
    if cap_m:
        num, unit = cap_m.groups()
        unit_fmt = {
            "gb": "GB", "tb": "TB", "mb": "MB", "kb": "KB",
            "mah": "mAh", "va": "VA", "kva": "kVA", "w": "W",
            "hz": "Hz", "ghz": "GHz", "mhz": "MHz", "v": "V", "a": "A",
            "mm": "mm", "cm": "cm", "m": "m", "ft": "ft",
            "inch": "inch", "in": "in", "pcs": "pcs", "nos": "nos",
        }.get(unit.lower(), unit)
        return f"{lead}{num}{unit_fmt}{trail}"
    if "/" in core and not core.startswith("http"):
        return f"{lead}{'/'.join(_correct_token(p) for p in core.split('/'))}{trail}"
    if core.islower() or core.isupper():
        if len(core) <= 3 and core.isupper() and core.isalpha():
            return token
        return f"{lead}{core[0].upper()}{core[1:].lower()}{trail}"
    return token


def autocorrect_text(text: str) -> str:
    if not text:
        return ""
    cleaned = _MULTI_SPACE_RE.sub(" ", str(text).strip())
    if not cleaned:
        return ""
    return " ".join(_correct_token(t) for t in cleaned.split(" "))


def autocorrect_product_name(text: str) -> str:
    return autocorrect_text(text)


def autocorrect_person_or_company(text: str) -> str:
    return autocorrect_text(text)


def autocorrect_address(text: str) -> str:
    if not text:
        return ""
    lines = [autocorrect_text(ln) for ln in str(text).splitlines()]
    return "\n".join(ln for ln in lines if ln).strip()


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1, prev[j - 1] + (0 if ca == cb else 1)))
        prev = curr
    return prev[-1]


def _numeric_signature(s: str) -> Tuple[str, ...]:
    return tuple(m.lower() for m in _NUM_TOKENS_RE.findall(s or ""))


def find_best_inventory_match(query: str, candidates: Iterable[str], max_ratio: float = 0.28) -> Optional[str]:
    corrected = autocorrect_product_name(query)
    if not corrected:
        return None
    q_lc = corrected.lower()
    q_nums = _numeric_signature(corrected)
    best_match = None
    best_dist = 10**9
    for cand in candidates:
        c_str = str(cand or "").strip()
        if not c_str:
            continue
        c_lc = c_str.lower()
        if c_lc == q_lc:
            return c_str
        if q_nums != _numeric_signature(c_str):
            continue
        max_len = max(len(q_lc), len(c_lc))
        if max_len < 4:
            continue
        dist = levenshtein(q_lc, c_lc)
        if dist / max_len <= max_ratio and dist < best_dist:
            best_dist = dist
            best_match = c_str
    return best_match

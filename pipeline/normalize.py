import os
import json
import re
from typing import Optional, Union, Dict, Tuple, Any


def load_json_reference(filename: str) -> Dict[str, Any]:
    ref_path = os.path.join(os.path.dirname(__file__), f"../data/reference/{filename}")
    if os.path.exists(ref_path):
        with open(ref_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


# Master UOM Standard Abbreviation Table
UOM_REFERENCE = load_json_reference("uom_standards.json")
FRACTION_REFERENCE = load_json_reference("fraction_decimal.json")
FITTINGS_LOV_REF = load_json_reference("fittings_lov.json")

# Build Quick UOM Map
UOM_MAP: Dict[str, str] = {
    # Length / Size
    "in": "in", "inch": "in", "inches": "in", "\"": "in", "''": "in", "in.": "in", "inch.": "in",
    "ft": "ft", "foot": "ft", "feet": "ft", "'": "ft", "ft.": "ft",
    "mm": "mm", "millimeter": "mm", "millimeters": "mm", "mm.": "mm",
    "cm": "cm", "centimeter": "cm", "centimeters": "cm", "cm.": "cm",
    "m": "m", "meter": "m", "meters": "m", "m.": "m",

    # Weight / Force
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb", "#": "lb", "lb.": "lb", "lbs.": "lb",
    "oz": "oz", "ounce": "oz", "ounces": "oz", "oz.": "oz",
    "kg": "kg", "kilogram": "kg", "kilograms": "kg", "kg.": "kg",
    "g": "g", "gram": "g", "grams": "g", "g.": "g",

    # Pressure
    "psi": "psi", "lb/sq in": "psi", "psi.": "psi", "lbs/sq in": "psi",
    "bar": "bar", "bars": "bar",

    # Flow / Temperature
    "gpm": "gpm", "gal/min": "gpm", "gallons per minute": "gpm", "gpm.": "gpm",
    "deg": "deg", "degree": "deg", "degrees": "deg", "°": "deg", "deg.": "deg",

    # Pack / Count
    "ea": "ea", "each": "ea", "ea.": "ea",
    "pk": "pk", "pack": "pk", "pkg": "pk", "package": "pk", "pk.": "pk",
    "ct": "ct", "count": "ct", "ct.": "ct",
    "bx": "bx", "box": "bx", "bx.": "bx",
}

# Add all from reference if loaded
for k, meta in UOM_REFERENCE.items():
    canonical = meta.get("canonical", k)
    UOM_MAP[k.lower()] = canonical
    for alias in meta.get("aliases", []):
        UOM_MAP[alias.lower()] = canonical

# Standard Industrial Decimal-Fraction Matrix
DECIMAL_TO_FRACTION: Dict[float, str] = {
    0.0625: "1/16",
    0.125: "1/8",
    0.1875: "3/16",
    0.25: "1/4",
    0.3125: "5/16",
    0.375: "3/8",
    0.4375: "7/16",
    0.5: "1/2",
    0.5625: "9/16",
    0.625: "5/8",
    0.6875: "11/16",
    0.75: "3/4",
    0.8125: "13/16",
    0.875: "7/8",
    0.9375: "15/16",
}

if "decimal_to_fraction" in FRACTION_REFERENCE:
    for dec_str, frac in FRACTION_REFERENCE["decimal_to_fraction"].items():
        try:
            DECIMAL_TO_FRACTION[float(dec_str)] = frac
        except ValueError:
            pass

# Synonym maps for connections and materials
SYNONYM_MAP: Dict[str, str] = FITTINGS_LOV_REF.get("Synonym_Map", {
    "fpt": "FNPT",
    "mpt": "MNPT",
    "fip": "FNPT",
    "mip": "MNPT",
    "fpt x mpt": "FNPT x MNPT",
    "mpt x fpt": "FNPT x MNPT",
    "fnpt x mnpt": "FNPT x MNPT",
    "mnpt x fnpt": "FNPT x MNPT",
    "fip x mip": "FNPT x MNPT",
    "mip x fip": "FNPT x MNPT",
    "c x c": "Solder",
    "cxc": "Solder",
    "sweat": "Solder",
    "solder joint": "Solder",
    "soc": "Socket Weld",
    "sw": "Socket Weld",
    "bw": "Butt Weld",
    "thd": "Threaded",
    "threaded": "Threaded",
    "comp": "Compression",
    "wrot": "Wrot Copper",
    "wrot copper": "Wrot Copper",
    "copper wrot": "Wrot Copper",
    "red brass": "Brass",
    "yellow brass": "Brass",
    "black iron": "Malleable Iron",
    "black malleable": "Malleable Iron",
    "galvanized": "Malleable Iron",
    "304 ss": "Stainless Steel",
    "316 ss": "Stainless Steel",
    "ss": "Stainless Steel",
    "street ell": "Street Elbow",
    "90 deg elbow": "Elbow",
    "90 degree elbow": "Elbow",
    "45 deg elbow": "Elbow",
    "45 degree elbow": "Elbow",
    "red tee": "Reducing Tee",
    "red coupling": "Reducing Coupling",
    "press": "ProPress"
})


def normalize_uom(uom_str: Optional[str]) -> Optional[str]:
    """
    Normalizes a UOM string to approved Unilog standard abbreviation.
    """
    if not uom_str:
        return None

    clean_uom = str(uom_str).strip().lower()
    clean_uom = re.sub(r"[\.:]", "", clean_uom)

    return UOM_MAP.get(clean_uom, clean_uom)


def decimal_to_approved_fraction(val: float) -> str:
    """
    Converts float value to approved industrial fraction string.
    Example: 1.5 -> "1-1/2", 0.75 -> "3/4", 0.500 -> "1/2"
    """
    whole = int(val)
    frac = round(val - whole, 4)

    best_match = None
    min_diff = 0.005

    for dec, frac_str in DECIMAL_TO_FRACTION.items():
        diff = abs(frac - dec)
        if diff < min_diff:
            min_diff = diff
            best_match = frac_str

    if best_match:
        if whole > 0:
            return f"{whole}-{best_match}"
        return best_match

    # If no fraction match, return decimal or integer
    if frac == 0:
        return str(whole)
    return str(round(val, 4))


def normalize_numeric_dimension(val_str: Optional[str], default_uom: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses value string containing numbers and optional unit:
    Example: '1/2"' -> ('1/2', 'in')
             '.5"' -> ('1/2', 'in')
             '0.500 in' -> ('1/2', 'in')
             '1-1/2 in' -> ('1-1/2', 'in')
             '150 PSI' -> ('150', 'psi')
    """
    if not val_str:
        return None, normalize_uom(default_uom)

    s = str(val_str).strip()

    # Pattern: extract trailing UOM e.g. "1/2 in" or "150lb" or '1/2"'
    match = re.search(r"^(.*?)\s*([a-zA-Z\"'#°]+)$", s)
    if match:
        num_part = match.group(1).strip()
        uom_part = match.group(2).strip()
    else:
        num_part = s
        uom_part = default_uom or ""

    uom_norm = normalize_uom(uom_part) if uom_part else normalize_uom(default_uom)

    # Normalize fractions like "1 1/2" -> "1-1/2"
    num_part = re.sub(r"^(\d+)\s+(\d+/\d+)$", r"\1-\2", num_part)

    # If num_part is a decimal or leading dot (e.g. .5), attempt fraction conversion
    try:
        f_val = float(num_part)
        num_part = decimal_to_approved_fraction(f_val)
    except ValueError:
        pass

    return num_part, uom_norm


def normalize_connection_type(conn_str: Optional[str]) -> Optional[str]:
    """
    Normalizes connection type against synonym table and canonical LOV.
    Example: 'FPT x MPT' -> 'FNPT x MNPT', 'C x C' -> 'Solder'
    """
    if not conn_str:
        return None

    clean_conn = str(conn_str).strip()
    lower_conn = clean_conn.lower()

    if lower_conn in SYNONYM_MAP:
        return SYNONYM_MAP[lower_conn]

    # Normalize separators (e.g., FPT X MPT -> FNPT x MNPT)
    parts = re.split(r"\s*[xX/]\s*", clean_conn)
    if len(parts) == 2:
        p1 = SYNONYM_MAP.get(parts[0].strip().lower(), parts[0].strip())
        p2 = SYNONYM_MAP.get(parts[1].strip().lower(), parts[1].strip())
        return f"{p1} x {p2}"

    return clean_conn


def format_value_with_uom(val: Optional[str], uom: Optional[str]) -> Optional[str]:
    """
    Formats normalized value and unit according to Unilog spacing standard:
    <number> <space> <uom>
    Example: ('1/2', 'in') -> '1/2 in'
    """
    if not val and not uom:
        return None
    if val and not uom:
        return str(val)
    if not val and uom:
        return str(uom)

    return f"{str(val).strip()} {str(uom).strip()}"

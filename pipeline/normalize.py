import re
from typing import Optional, Union, Dict, Tuple


# Master UOM Standard Abbreviation Table
UOM_MAP: Dict[str, str] = {
    # Length / Size
    "in": "in",
    "inch": "in",
    "inches": "in",
    "\"": "in",
    "''": "in",
    "ft": "ft",
    "foot": "ft",
    "feet": "ft",
    "'": "ft",
    "mm": "mm",
    "cm": "cm",
    "m": "m",

    # Weight / Force
    "lb": "lb",
    "lbs": "lb",
    "pound": "lb",
    "pounds": "lb",
    "#": "lb",
    "oz": "oz",
    "ounce": "oz",
    "ounces": "oz",
    "kg": "kg",
    "g": "g",

    # Pressure
    "psi": "psi",
    "lb/sq in": "psi",
    "bar": "bar",

    # Flow / Temperature
    "gpm": "gpm",
    "deg": "deg",
    "degree": "deg",
    "degrees": "deg",
    "°": "deg",

    # Pack / Count
    "ea": "ea",
    "each": "ea",
    "pk": "pk",
    "pack": "pk",
    "ct": "ct",
    "count": "ct",
}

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


def normalize_uom(uom_str: Optional[str]) -> Optional[str]:
    """
    Normalizes a UOM string to approved Unilog standard abbreviation.
    """
    if not uom_str:
        return None

    clean_uom = uom_str.strip().lower()
    clean_uom = re.sub(r"[\.:]", "", clean_uom)

    return UOM_MAP.get(clean_uom, clean_uom)


def decimal_to_approved_fraction(val: float) -> str:
    """
    Converts float value to approved industrial fraction string.
    Example: 1.5 -> "1-1/2", 0.75 -> "3/4"
    """
    whole = int(val)
    frac = round(val - whole, 4)

    best_match = None
    min_diff = 0.001

    for dec, frac_str in DECIMAL_TO_FRACTION.items():
        diff = abs(frac - dec)
        if diff < min_diff:
            min_diff = diff
            best_match = frac_str

    if best_match:
        if whole > 0:
            return f"{whole}-{best_match}"
        return best_match

    # If no fraction match, return decimal rounded
    if frac == 0:
        return str(whole)
    return str(round(val, 4))


def normalize_numeric_dimension(val_str: Optional[str], default_uom: Optional[str] = None) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses value string containing numbers and optional unit:
    Example: '1/2"' -> ('1/2', 'in')
             '0.75 in' -> ('3/4', 'in')
             '150 PSI' -> ('150', 'psi')
    """
    if not val_str:
        return None, normalize_uom(default_uom)

    s = str(val_str).strip()

    # Pattern: extract trailing UOM e.g. "1/2 in" or "150lb"
    match = re.search(r"^(.*?)\s*([a-zA-Z\"'#°]+)$", s)
    if match:
        num_part = match.group(1).strip()
        uom_part = match.group(2).strip()
    else:
        num_part = s
        uom_part = default_uom or ""

    uom_norm = normalize_uom(uom_part) if uom_part else normalize_uom(default_uom)

    # If num_part is a decimal, attempt fraction conversion
    try:
        f_val = float(num_part)
        num_part = decimal_to_approved_fraction(f_val)
    except ValueError:
        pass

    return num_part, uom_norm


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

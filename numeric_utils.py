"""
Numeric value parsing and comparison utilities
"""
import re
import math
from typing import Tuple

def parse_numeric_value(value_str: str) -> Tuple[float, str]:
    """Parse numeric values from strings like '300ml', '3.56mm'"""
    if not value_str:
        return 0.0, ""
    
    value_str = str(value_str).strip()
    match = re.match(r'([\d.,]+)\s*([a-zA-Z°%]*)', value_str)
    if match:
        numeric_part = match.group(1).replace(',', '')
        try:
            numeric_value = float(numeric_part)
            unit = match.group(2).lower() if match.group(2) else ""
            return numeric_value, unit
        except ValueError:
            return 0.0, ""
    return 0.0, ""

def normalize_unit(value: float, unit: str) -> Tuple[float, str]:
    """Normalize units to common base"""
    unit_conversions = {
        'ml': ('ml', 1.0),
        'l': ('ml', 1000.0),
        'cl': ('ml', 10.0),
        'mm': ('mm', 1.0),
        'cm': ('mm', 10.0),
        'm': ('mm', 1000.0),
        'g': ('g', 1.0),
        'kg': ('g', 1000.0),
    }
    
    if unit in unit_conversions:
        base_unit, multiplier = unit_conversions[unit]
        return value * multiplier, base_unit
    return value, unit

def calculate_numeric_score(query_value: float, doc_value: float, tolerance_percent: float = 10.0) -> float:
    """Calculate similarity score for numeric values"""
    if doc_value == 0:
        return 0.0
    
    if query_value == doc_value:
        return 1.0
    
    tolerance = query_value * (tolerance_percent / 100.0)
    difference = abs(query_value - doc_value)
    
    if difference <= tolerance:
        return 1.0 - (difference / tolerance) * 0.5
    else:
        excess_ratio = (difference - tolerance) / query_value
        return 0.5 * math.exp(-excess_ratio * 2)
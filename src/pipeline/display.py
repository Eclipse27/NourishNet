"""
Generic display labels for the 17-site Chennai network.

The research site table (data/processed/chennai_rescue_nodes_clean.csv) keeps its
original names because it is audited research data. Anything shown in a user
interface uses the generic labels below instead, so that no real organisation is
represented in the demo. Short codes (D01, N01, ...) follow the design spec.
"""

from typing import Dict

SITE_DISPLAY: Dict[str, Dict[str, str]] = {
    "DEPOT_01": {"code": "DEPOT", "label": "Central logistics depot"},
    "DON_01": {"code": "D01", "label": "Campus food court"},
    "DON_02": {"code": "D02", "label": "Campus diner"},
    "DON_03": {"code": "D03", "label": "Potheri banquet hall"},
    "DON_04": {"code": "D04", "label": "Guduvanchery caterer"},
    "DON_05": {"code": "D05", "label": "Tambaram convention hall"},
    "DON_06": {"code": "D06", "label": "Maraimalai Nagar canteen"},
    "DON_07": {"code": "D07", "label": "Vandalur restaurant cluster"},
    "DON_08": {"code": "D08", "label": "Chromepet banquet pavilion"},
    "REC_01": {"code": "N01", "label": "Chengalpattu care home"},
    "REC_02": {"code": "N02", "label": "Guduvanchery children's shelter"},
    "REC_03": {"code": "N03", "label": "Tambaram community centre"},
    "REC_04": {"code": "N04", "label": "Tambaram seniors' home"},
    "REC_05": {"code": "N05", "label": "Pallavaram migrant shelter"},
    "REC_06": {"code": "N06", "label": "Singaperumal Koil welfare board"},
    "REC_07": {"code": "N07", "label": "Kattankulathur village relief"},
    "REC_08": {"code": "N08", "label": "St. Thomas Mount free kitchen"},
}

CATEGORY_LABELS: Dict[str, str] = {
    "Cooked_Meals": "Cooked meals",
    "Dairy_Paneer": "Dairy / paneer",
    "Bakery_Pastry": "Bakery",
    "Fresh_Produce": "Fresh produce",
    "Packaged_Pantry": "Packaged pantry",
}


def site_code(node_id: str) -> str:
    """Short code (D01/N01/DEPOT) for a node id; falls back to the id itself.

    Lot ids of the form "DON_03#12" (one posted donation at site DON_03) map to
    "D03#12".
    """
    base, _, suffix = node_id.partition("#")
    code = SITE_DISPLAY.get(base, {}).get("code", base)
    return f"{code}#{suffix}" if suffix else code


def site_label(node_id: str) -> str:
    """Generic human label for a node id; falls back to the id itself."""
    base = node_id.partition("#")[0]
    return SITE_DISPLAY.get(base, {}).get("label", base)


def vehicle_code(vehicle_id: str) -> str:
    """VEH_01 -> V01."""
    if vehicle_id and vehicle_id.upper().startswith("VEH_"):
        return "V" + vehicle_id.split("_", 1)[1]
    return vehicle_id


def shipment_code(request_id: str) -> str:
    """SHIP_001_... -> S001."""
    if request_id and request_id.startswith("SHIP_"):
        return "S" + request_id.split("_")[1]
    return request_id

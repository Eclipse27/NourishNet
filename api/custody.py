"""
Hash-chained chain-of-custody records.

Each record stores the SHA-256 of the previous record of the same shipment, and its
own hash is computed over a canonical JSON encoding of its fields plus that previous
hash. Changing any stored field of any earlier record changes its hash and breaks
every later link, which `verify_chain` detects.

This module is pure Python (no database imports) so the export script and the API
compute identical hashes.
"""

import hashlib
import json
from typing import Any, Dict, Iterable, List, Optional, Tuple

GENESIS_HASH = "0" * 64

EVENT_TYPES = ("POSTED", "ALLOCATED", "PICKED_UP", "DELIVERED", "RECEIVED", "REJECTED")


def _normalize(v: Any) -> Any:
    """Make the encoding language-neutral: integral floats become ints (60.0 -> 60),
    other floats are rounded to 6 decimals, so Python and JavaScript produce
    identical text for the same values (lib/custody.ts mirrors this)."""
    if isinstance(v, bool) or v is None or isinstance(v, (int, str)):
        return v
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return str(v)
        r = round(v, 6)
        return int(r) if r.is_integer() else r
    if isinstance(v, dict):
        return {str(k): _normalize(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_normalize(x) for x in v]
    return str(v)


def canonical_payload(record: Dict[str, Any]) -> str:
    """Canonical JSON (sorted keys, no whitespace, normalised numbers) of the hashed fields."""
    fields = {
        "shipment_code": record["shipment_code"],
        "seq": int(record["seq"]),
        "event_type": record["event_type"],
        "actor": record.get("actor") or "",
        "timestamp": record.get("timestamp") or "",
        "details": record.get("details") or {},
        "prev_hash": record["prev_hash"],
    }
    return json.dumps(_normalize(fields), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def compute_hash(record: Dict[str, Any]) -> str:
    return hashlib.sha256(canonical_payload(record).encode("utf-8")).hexdigest()


def append_event(chain: List[Dict[str, Any]], shipment_code: str, event_type: str,
                 actor: str, timestamp: str, details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create the next record for `chain` (does not mutate chain)."""
    if event_type not in EVENT_TYPES:
        raise ValueError(f"unknown custody event type {event_type!r}")
    prev = chain[-1]["hash"] if chain else GENESIS_HASH
    rec = {
        "shipment_code": shipment_code,
        "seq": len(chain),
        "event_type": event_type,
        "actor": actor,
        "timestamp": timestamp,
        "details": details or {},
        "prev_hash": prev,
    }
    rec["hash"] = compute_hash(rec)
    return rec


def verify_chain(chain: Iterable[Dict[str, Any]]) -> Tuple[bool, Optional[int], str]:
    """Return (ok, first_bad_seq, message)."""
    prev = GENESIS_HASH
    for i, rec in enumerate(chain):
        if int(rec["seq"]) != i:
            return False, i, f"record {i}: sequence number {rec['seq']} out of order"
        if rec["prev_hash"] != prev:
            return False, i, f"record {i}: prev_hash does not match hash of record {i - 1}"
        if compute_hash(rec) != rec["hash"]:
            return False, i, f"record {i}: stored hash does not match its contents"
        prev = rec["hash"]
    return True, None, "chain intact"

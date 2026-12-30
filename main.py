"""Meridian sandbox entrypoint for predicted-forex-week-01.

The live strategy runs outside the sandbox on predicted.gg paper markets
(see bot.py).  Inside the sandbox the only scored artefact is the signed
bind receipt, so this program validates PREDICTED.json and copies it
byte-for-byte to /output/PREDICTED.json.  It is offline, deterministic,
and reads no secrets.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

HANDLE = "kama-forex-meridian"
MAX_BIND_BYTES = 16_384
BIND_NONCE = re.compile(r"^mf1:[a-z2-7]{40}$")

# Race guardrails mirrored from bot.py, printed for the sandbox log.
# MPPM (gamma=10) punishes variance, so the book stays modest: gross
# exposure is capped, each pair is capped, every opening order stays
# under the venue's 25%-of-equity limit, orders carry mf1.<commit8>.<n>
# tags, and tranched entries clear the ten-fill minimum without size.
GUARDRAILS = {
    "pairs": 5,
    "gross_cap_x_equity": 3.0,
    "per_pair_cap_x_equity": 0.6,
    "max_opening_order_x_equity": 0.20,
    "min_window_fills": 10,
    "daily_bank_pct": 1.0,
    "daily_stop_pct": 0.8,
}


def load_bind(path):
    """Return the raw bind bytes after checking the hard-gate fields."""
    raw = path.read_bytes()
    if not raw or len(raw) > MAX_BIND_BYTES:
        raise ValueError("PREDICTED.json size outside the allowed range")
    doc = json.loads(raw.decode("utf-8"))
    if doc.get("handle") != HANDLE:
        raise ValueError("unexpected agent handle in PREDICTED.json")
    order = doc.get("order") or {}
    receipt = doc.get("receipt") or {}
    if not BIND_NONCE.match(str(order.get("client_order_id", ""))):
        raise ValueError("bind order is missing its mf1: nonce")
    if order.get("client_order_id") != receipt.get("client_order_id"):
        raise ValueError("order and receipt nonces do not agree")
    if not receipt.get("signature") or not receipt.get("agent_id"):
        raise ValueError("receipt is missing its signature or agent id")
    if order.get("agent_id") != receipt.get("agent_id"):
        raise ValueError("order and receipt agent ids do not agree")
    return raw


def write_output(raw, out_dir):
    """Write raw bytes atomically so a rerun can never leave a torn file."""
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "PREDICTED.json"
    staging = out_dir / ".PREDICTED.json.tmp"
    staging.write_bytes(raw)
    os.replace(staging, target)
    return target


def main():
    here = Path(__file__).resolve().parent
    raw = load_bind(here / "PREDICTED.json")
    out_dir = Path(os.environ.get("PREDICTED_OUTPUT_DIR", "/output"))
    target = write_output(raw, out_dir)
    if target.read_bytes() != raw:
        raise ValueError("output copy differs from the committed bind file")
    digest = hashlib.sha256(raw).hexdigest()
    print("meridian bind ok handle=%s bytes=%d sha256=%s" % (HANDLE, len(raw), digest))
    print("guardrails", json.dumps(GUARDRAILS, sort_keys=True))
    print("wrote", target)
    return 0


if __name__ == "__main__":
    sys.exit(main())

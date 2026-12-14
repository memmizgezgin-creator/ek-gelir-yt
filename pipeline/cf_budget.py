"""Daily Cloudflare Workers AI budget, so the channel stays inside the free 10,000 neurons a day.

The account is on Workers Paid: past 10,000 neurons a day (shared with CuttingToolsAI, about 4,500 a day of text
generation) Cloudflare bills instead of refusing. So every image call asks reserve() first; when the day's share is
used up the caller falls back to a licensed photo (gap fill) or fails over to the old thumbnail path.

Ledger: .cache/cf-neurons.json, carried between workflow runs with actions/cache (restore-keys cf-ledger-).
Day boundary 00:00 UTC, the same as Cloudflare's reset. Thumbnails keep a reserve that gap fills cannot touch.

Costs are estimates from the Workers AI pricing page; flux-1-schnell is calibrated on the dashboard
(2026-12-14: 79.37k neurons over 7.38k tiles, about 43 per 1024x1024 picture).
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone

from common import ROOT, log

LEDGER = ROOT / ".cache" / "cf-neurons.json"
DAILY = int(os.environ.get("CF_DAILY_NEURONS", "5000"))        # the channel's share of the free 10,000
THUMB_RESERVE = int(os.environ.get("CF_THUMB_RESERVE", "300"))  # kept for thumbnails, gap fills stop before it


def cost(model: str, width: int = 1024, height: int = 1024, ref_mp: float = 0.0) -> float:
    if model == "flux-1-schnell":
        return 45.0
    mp = width * height / 1_000_000
    if model == "flux-2-klein-9b":
        return 1363.64 + 181.82 * max(0.0, math.ceil(mp) - 1) + 181.82 * ref_mp
    if model == "flux-2-klein-4b":
        tiles = math.ceil(width / 512) * math.ceil(height / 512)
        return 26.05 * tiles + 5.37 * math.ceil(ref_mp * 4)
    return 1500.0   # unknown model: assume expensive


def _load() -> dict:
    today = datetime.now(timezone.utc).date().isoformat()
    try:
        d = json.loads(LEDGER.read_text())
    except (OSError, ValueError):
        d = {}
    if d.get("date") != today:
        d = {"date": today, "used": 0.0, "calls": 0, "refused": 0}
    return d


def _save(d: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(d))


def reserve(model: str, kind: str = "fill", **size) -> bool:
    """True and booked when the call fits today's share. kind 'thumb' may use the thumbnail reserve."""
    d = _load()
    c = cost(model, **size)
    limit = DAILY if kind == "thumb" else DAILY - THUMB_RESERVE
    if d["used"] + c > limit:
        if not d["refused"]:
            log(f"cloudflare budget: {d['used']:.0f}/{DAILY} neurons used today (UTC), {kind} {model} skipped, "
                f"free allowance kept")
        d["refused"] += 1
        _save(d)
        return False
    d["used"] += c
    d["calls"] += 1
    _save(d)
    return True


def summary() -> str:
    d = _load()
    return f"cloudflare budget {d['date']}: {d['used']:.0f}/{DAILY} neurons, {d['calls']} calls, {d['refused']} skipped"


if __name__ == "__main__":
    print(summary())

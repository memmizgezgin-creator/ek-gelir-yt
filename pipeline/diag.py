"""One-off: why do some long videos hold viewers badly? Splits views and watch time by traffic source,
country, subscribed status, device and day. Writes docs/retention-diag.json. Same secrets as retention.py."""
from __future__ import annotations

import json
from datetime import date

from common import ROOT, log
from reach import ANA, get
from upload import access_token

IDS = ["001", "002", "003", "051", "055", "057", "059", "062", "069", "077", "081", "093", "115"]
DIMS = ["insightTrafficSourceType", "country", "subscribedStatus", "deviceType", "day"]


def main() -> None:
    h = {"Authorization": f"Bearer {access_token()}"}
    out = {}
    base = {"ids": "channel==MINE", "startDate": "2025-01-01", "endDate": date.today().isoformat()}
    for i in IDS:
        d = next(ROOT.glob(f"out/{i}/"), None) or next(ROOT.glob(f"out/{i}*/"))
        up = json.loads((d / "upload.json").read_text())
        vid = up["video_id"]
        rec = {"video": vid, "publish_at": up.get("publish_at")}
        for dim in DIMS:
            try:
                j = get(h, ANA, **base, dimensions=dim, metrics="views,estimatedMinutesWatched",
                        filters=f"video=={vid}")
                rec[dim] = j.get("rows", [])
            except Exception as e:  # noqa: BLE001
                rec[dim] = str(e)[:200]
        for status in ("SUBSCRIBED", "UNSUBSCRIBED"):
            try:
                j = get(h, ANA, **base, dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio",
                        filters=f"video=={vid};subscribedStatus=={status}", sort="elapsedVideoTimeRatio")
                rec["curve_" + status] = [r[1] for r in j.get("rows", [])]
            except Exception as e:  # noqa: BLE001
                rec["curve_" + status] = str(e)[:200]
        out[i] = rec
        log(f"diag: {i} done")
    (ROOT / "docs" / "retention-diag.json").write_text(json.dumps(out))


if __name__ == "__main__":
    main()

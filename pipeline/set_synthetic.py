"""Turn on the altered/synthetic content disclosure (status.containsSyntheticMedia) on every upload.

The videos use AI-generated, realistic-looking illustrations of historical scenes, which YouTube asks
creators to disclose. The 2026-12-01 audit showed the flag unset on all uploads. Reads the current
status and writes it back with the flag, so privacy and other settings stay as they are.
"""
import requests

from common import log
from upload import access_token

API = "https://www.googleapis.com/youtube/v3"


def main():
    h = {"Authorization": f"Bearer {access_token()}"}
    ch = requests.get(f"{API}/channels", params={"part": "contentDetails", "mine": "true"}, headers=h, timeout=30).json()
    uploads = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    items = requests.get(f"{API}/playlistItems", params={"part": "contentDetails", "playlistId": uploads, "maxResults": 50},
                         headers=h, timeout=30).json().get("items", [])
    for vid in [i["contentDetails"]["videoId"] for i in items]:
        st = requests.get(f"{API}/videos", params={"part": "status", "id": vid}, headers=h, timeout=30).json()["items"][0]["status"]
        if st.get("containsSyntheticMedia") is True:
            log(f"{vid}: already disclosed")
            continue
        body = {k: st[k] for k in ("privacyStatus", "embeddable", "license", "publicStatsViewable",
                                   "selfDeclaredMadeForKids", "publishAt") if k in st}
        body["containsSyntheticMedia"] = True
        r = requests.put(f"{API}/videos", params={"part": "status"}, json={"id": vid, "status": body}, headers=h, timeout=30)
        after = requests.get(f"{API}/videos", params={"part": "status", "id": vid}, headers=h, timeout=30).json()["items"][0]["status"]
        log(f"{vid}: HTTP {r.status_code} {'' if r.ok else r.text[:200]} -> synthetic={after.get('containsSyntheticMedia')} "
            f"privacy={after['privacyStatus']}")


if __name__ == "__main__":
    main()

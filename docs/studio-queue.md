# Studio queue (read by the daily "Studio end screens and Shorts links" task)

Things the YouTube API refuses, done in Studio with Claude in Chrome. Mark an item DONE with the date when finished
(edit this file, commit to main). Raw files are public: https://raw.githubusercontent.com/memmizgezgin-creator/ek-gelir-yt/main/<path>

## 1. Replace thumbnails (API returns 403, probably an active Test & Compare or a lock)
Studio > Content > the video > Details > Thumbnail > Upload file (or, if a Test & Compare is running, stop it first).
Upload method that works without a file on disk: in the page run javascript_tool: fetch the raw URL, build a File from the blob,
put it into the thumbnail input[type=file] with a DataTransfer and dispatch a change event.

| Video | YouTube id | Thumbnail to use | Status |
| --- | --- | --- | --- |
| 001 Stellite | WDf2hU5lk54 | out/001/thumb-variants/photo-1.jpg | DONE 2026-12-13 (old test deleted, new Test & Compare with photo-1..3) |
| 002 Mushet | U7Ck0FI9NVw | out/002/thumb-variants/photo-2.jpg | DONE 2026-12-13 (old test deleted, new Test & Compare with photo-1..3) |
| 051 Widia | lkEjSrF3w40 | out/051/thumb-variants/photo-1.jpg | DONE 2026-12-13 (old test deleted, new Test & Compare with photo-1..3) |
| 059 Red-Hot | 8Vr3nF9TPQM | out/059/thumb-variants/photo-2.jpg | DONE 2026-12-13 (old test deleted, new Test & Compare with photo-1..3) |
| 003 Taylor-White | XmnagpyCF0o | set by API on 2026-12-13 | DONE |

## 2. Test & Compare for every new long video (API has no Test & Compare)
For each long video listed in out/*/upload.json with a folder out/<id>/thumb-variants/photo-1.jpg, photo-2.jpg, photo-3.jpg
that is not marked below as compared: Studio > video > Details > Thumbnail > Test & Compare, upload all three, start the test.
Then add the id to this list: compared = 001, 002, 003, 051, 059 (all started 2026-12-13 with photo-1..3), 062 (2026-12-14), 055 (running 2026-12-15). New videos produced after 2026-12-13 are the ones that need it.
- 062 Sheffield: Test & Compare started 2026-12-14 (photo-1..3).
- 055 Gun drill: public since 2026-12-15; a thumbnail A/B test with three template variants (THE DRILL STAYS STILL / OIL AT 1,000 PSI / THE 1877 PATENT) was already running on 2026-12-15, left as is (compared). End screen set 2026-12-14 (-> 062).
- End screens 2026-12-14: 062 -> 002 Mushet. Shorts 057-1, 057-2 related video -> 057 long (2026-12-14). Short 057-3 related video -> 057 long (2026-12-15).
Videos 001, 002, 051, 059 can also run Test & Compare with their three variants after item 1 (variants photo-1..3 in out/<id>/thumb-variants/).

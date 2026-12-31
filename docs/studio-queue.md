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
From 2026-12-17 (Murat: two videos a week, more time for packaging) every new script also has title_2 and title_3 in its front matter. If Studio's Test & Compare offers titles (or title and thumbnail together), test the three titles as well: title with photo-1, title_2 with photo-2, title_3 with photo-3 when pairs are allowed, otherwise a separate title test after the thumbnail test ends. Write which kind of test ran next to the id below.
Then add the id to this list: compared = 001, 002, 003, 051, 059 (all started 2026-12-13 with photo-1..3), 062 (2026-12-14), 055 (running 2026-12-15), 077 (2026-12-16), 081 (saved 2026-12-17, starts when public). 115 (saved 2026-12-21 with photo-1..3, "Yalnızca küçük resim"; photo-1 is the existing cover, photo-2 and photo-3 uploaded; starts when public, 22 Dec 14:30 UTC). New videos produced after 2026-12-13 are the ones that need it.
- 2026-12-22 (Murat approved): full-frame variant (out/<id>/thumb-variants/scene.jpg). Tests on 055, 081, 077, 062, 115 restarted as current + photo-2 + scene.jpg; 057 new test current + scene.jpg. These replace the older test notes below for those ids; leave them running. 001/059 untouched until the 25 Dec title comparison. New videos: photo-3 is already the full-frame one.
- 062 Sheffield: Test & Compare started 2026-12-14 (photo-1..3).
- 055 Gun drill: public since 2026-12-15; a thumbnail A/B test with three template variants (THE DRILL STAYS STILL / OIL AT 1,000 PSI / THE 1877 PATENT) was already running on 2026-12-15, left as is (compared). End screen set 2026-12-14 (-> 062).
- 081 Wind tear steel bridge (3Wz3CfY9WPo, planned): 2026-12-17 thumbnail test saved with photo-1..3 (Yalnızca küçük resim). Studio says "Test henüz başlamadı", it starts once the video is public. End screen set 2026-12-17 (Video, last 20 s, -> 077 Flettner ship).
- 077 Flettner: Test & Compare started 2026-12-16 (photo-1 current, photo-2, photo-3). End screen set 2026-12-16 (-> 055 gun drill).
- 2026-12-19 run: 055-2 related video -> 055 and pinned comment set. 115 (HBp7TLWROVg, planned 2026-12-22) has photo-1..3 but its Test & Compare was not started: the planned video shows no test controls yet. Start it once public.
- 2026-12-18 run: 055-1 related video -> 055 and pinned comment set. End screens checked on 081, 077, 055, 062 (all present). Test & Compare: nothing pending (057 has no photo-1..3 variants).
- 2026-12-16 check: every long video has an end screen; all 20 Shorts have Related video set and the channel comment pinned.
- End screens 2026-12-14: 062 -> 002 Mushet. Shorts 057-1, 057-2 related video -> 057 long (2026-12-14). Short 057-3 related video -> 057 long (2026-12-15).
Videos 001, 002, 051, 059 can also run Test & Compare with their three variants after item 1 (variants photo-1..3 in out/<id>/thumb-variants/).

## 3. Shorts: Related video and pinned comment (API cannot do either)
For each row without DONE: Studio > Content > Shorts > the Short > Details > Related video: pick the long video
(search its id or title), Save. Then Comments on that Short: pin our own comment that starts with
"The answer is in the full story" (three dots > Pin). Mark the row "DONE <date>" when both are set.
Do the three best Shorts first: 051-3 tungsten, 001-1 alloy, 002-1 plain air.
Rows are added automatically by shorts.py when a Short is posted (Ask Studio 2026-12-16: 69% of viewers watch
only Shorts; Studio asks for the long video link at the end, in the description and in the pinned comment).

| Short | Short id | Related video (long id) | Long video | Status |
| --- | --- | --- | --- | --- |
<!-- shorts-links -->| 001-1 The alloy that stayed hard when steel went soft | e9c3P3I8EVw | WDf2hU5lk54 | 001 | DONE 2026-12-16 (related + pinned) |
| 051-1 The cutting tool that cost twice the price of go | OKYmxBINKYk | lkEjSrF3w40 | 051 | DONE 2026-12-16 (related + pinned) |
| 002-1 The steel that hardened itself in plain air | COO6fy2ifso | U7Ck0FI9NVw | 002 | DONE 2026-12-16 (related + pinned) |
| 001-2 Hard on the bench, soft in the cut: the tool pro | Cj3oU3qIbbk | WDf2hU5lk54 | 001 | DONE 2026-12-16 (related + pinned) |
| 051-2 How much faster than steel? A crowd saw the answ | i3et7vSlzw4 | lkEjSrF3w40 | 051 | DONE 2026-12-16 (related + pinned) |
| 002-2 Ninety percent faster with no new machine | mPFz5dnNMUQ | U7Ck0FI9NVw | 002 | DONE 2026-12-16 (related + pinned) |
| 001-3 The irony that killed Stellite | N_ToE69F6pg | WDf2hU5lk54 | 001 | DONE 2026-12-16 (related + pinned) |
| 051-3 The country that ran out of tungsten in a war | SapjXU_nX7Y | lkEjSrF3w40 | 051 | DONE 2026-12-16 (related + pinned) |
| 002-3 Why keeping a secret never made him rich | CRuJmxXD58Q | U7Ck0FI9NVw | 002 | DONE 2026-12-16 (related + pinned) |
| 059-1 Why Hotter Hardening Made Steel Cut Three Times  | PlEO6DwmijA | 8Vr3nF9TPQM | 059 | DONE 2026-12-16 (related + pinned) |
| 059-2 The Alloy a Court Said Kept Cutting Red Hot | b3AswkYFy9E | 8Vr3nF9TPQM | 059 | DONE 2026-12-16 (related + pinned) |
| 059-3 What Really Won the Great Cutting Tool Contest | cfrROAUUu5w | 8Vr3nF9TPQM | 059 | DONE 2026-12-16 (related + pinned) |
| 003-1 The Tool That Glowed Red and Kept Cutting | oy2_y9Tkwko | XmnagpyCF0o | 003 | DONE 2026-12-16 (related + pinned) |
| 003-2 The Inventors Who Stunned Paris, Then Lost in Co | 4myIWb2xDjY | XmnagpyCF0o | 003 | DONE 2026-12-16 (related + pinned) |
| 003-3 Did Taylor Take Credit for Another Man's Discove | E7Ty7QVZlLc | XmnagpyCF0o | 003 | DONE 2026-12-16 (related + pinned) |
| 057-1 Why the Second Hardest Crystal Beat Diamond on S | SPYmGPxfeLo | zjvaMLbbuac | 057 | DONE 2026-12-16 (related + pinned) |
| 057-2 The Diamond Tool That Died After One Thumbnail o | cSekvueId70 | zjvaMLbbuac | 057 | DONE 2026-12-16 (related + pinned) |
| 057-3 He Made the First Diamond, Then Got a Savings Bo | Fg6ytedh6g0 | zjvaMLbbuac | 057 | DONE 2026-12-16 (related + pinned) |
| 062-1 Why Spinning Stone Wheels Exploded on Their Grin | Qg0ETQ1Tyec | c6-znLscF4w | 062 | DONE 2026-12-16 (related + pinned) |
| 062-2 Who Blew Up Their Houses With Gunpowder? | PmkjVO0rQZQ | c6-znLscF4w | 062 | DONE 2026-12-16 (related + pinned) |
| 062-3 Why Sheffield Grinders Died Before Thirty | VoWT5atma2U | c6-znLscF4w | 062 | DONE 2026-12-17 (related + pinned) |
| 055-1 Ten Feet Deep in Steel and Nobody Can See the Dr | 8LNxmwZXxow | jQ9siWMwog0 | 055 | DONE 2026-12-18 (related + pinned) |
| 055-2 He Failed for 20 Years Lowering Cannon Onto a Dr | 6n_uR88kqzc | jQ9siWMwog0 | 055 | DONE 2026-12-19 (related + pinned) |
| 055-3 The Oil Pressure That Threw a Machine Apart | DkVVp1-NgZ4 | jQ9siWMwog0 | 055 | DONE 2026-12-21 (related + pinned) |
| 077-1 The Ship Pulled Along by a Spinning Drum | cGUhkfneq3E | cXYQfGvkmws | 077 | DONE 2026-12-21 (related + pinned) |
| 077-2 A Drum Spun at 50 MPH to Move a Ship  cXYQfGvkmws | 077 | todo |
| 077-2 A Drum Spun at 50 MPH to Move a Ship | XDyLApAnnoA | cXYQfGvkmws | 077 | DONE 2026-12-29 (related + pinned 2026-12-30) |
| 077-3 Why Six More Rotor Ships Were Never Built | blzpgMLpH6k | cXYQfGvkmws | 077 | DONE 2026-12-24 (related + pinned 2026-12-30) |
| 081-1 How Did Wind Twist a Steel Road Deck 45 Degrees? | 9l3gpLCyGNk | 3Wz3CfY9WPo | 081 | DONE 2026-12-24 (related + pinned 2026-12-30) |
| 081-2 Why Did Steel Ropes Snap on a Swaying Road Deck? | VhnHiLWFoaE | 3Wz3CfY9WPo | 081 | DONE 2026-12-25 (related + pinned 2026-12-30) |
| 081-3 Why Did a Slimmer Steel Deck Gallop in Mild Wind | dmDh8F96S1c | 3Wz3CfY9WPo | 081 | DONE 2026-12-29 (related + pinned 2026-12-30) |
| 115-1 How Can a Glowing Red Lathe Edge Keep Cutting St | 50KfYfrTYj4 | HBp7TLWROVg | 115 | DONE 2026-12-30 (related + pinned, verified after reload) |
| 115-2 Why Did a Cutting Tip Lose Half Its Hardness and | to5OJQ6IqUw | HBp7TLWROVg | 115 | todo |
<!-- /shorts-links -->
- 2026-12-25 run: 081-2 related video -> 081 (pinned comment still to do). 093 end screen added (1 video, 1 abone, last 20 s, video element -> 077 long "A Drum Spun at 50 MPH"). 093 thumbnail A/B test: noted here as started, but Studio showed no test on 29 Dec (corrected 30 Dec). 115 end screen confirmed present.
- 2026-12-24 run: 081-1 and 077-3 related video set (pinned comment still to do). 115 end screen set -> 001 (Steel Tools Go Soft When Red Hot). 093 Test & Compare not started: Studio shows an error on the planned video, retry after its 25 Dec publish. 115 thumbnail test state not verified this run.
- 2026-12-22 run: 077-2 related video -> 077 and pinned comment set. 115 end screen NOT set: the video picker only lists Shorts for "Stellite" and the long 001 title did not show up in search, so the change was discarded. Retry by picking 001 WDf2hU5lk54 from the picker grid (scroll it), then 059.
- 115 Steel goes soft when red hot (planned for Tue 2026-12-22, pinned first, then 069): when public set its end screen -> 001 Stellite and 059 Red-Hot (the two films it continues), and add 115 as a second end-screen video on 001 and 059 if Studio allows two elements. Related video of the 115 Shorts -> 115 long.

- 2026-12-29 run: 081-3 related video -> 081 saved. 077-2 related verified (already set). 115 thumbnail test shows "Test ediliyor" (running). 093 has no A/B test running in Studio (Denemeler panel shows no active test): not started here, check with the 30 Dec plan in project memory. 069 (publish_at 29 Dec 14:30 UTC) still planned: no end screen yet (Studio disables "Belirli bir video" on planned videos), and Test & Compare for 069 (photo-1..3) waits until it is public. Pinned comments still pending on 081-1, 081-2, 081-3, 077-3.
- 2026-12-29 run (coordinator): 069 is public (Studio: Herkese açık, 29 Ara 2026; the 1 Oca 2027 row above it is 087). End screen saved on 069: 1 video + subscribe, last 20 s (12:33:10-12:53:10), video element = 051 long "The German Diamond Metal That Cost More Than Gold". Test & Compare started on 069 (A/B, Yalnızca küçük resim, slots: current cover, photo-2, photo-3 as in the 115 pattern; photo-1 is the current cover). Compared list: add 069.

## 071 atmospheric railway: after it goes public (9BMP6cu-_kw, publish_at 2027-01-05 14:30 UTC, 15:30 Amsterdam)

Do these only once the video is public. Status: todo.

- End screen (last 20 s): video element -> 077 long (cXYQfGvkmws, "A Drum Spun at 50 MPH"), plus subscribe.
- Test & Compare (thumbnail): the live cover is the painted scene "WHAT PUSHES IT?" (set 2026-12-30). Race it against the old cover:
  out/071/thumb-variants/previous-live.jpg ("PUSHED BY AIR"), third slot photo-3.jpg. To revert without a test, copy previous-live.jpg
  to out/071/thumbnail.jpg and dispatch thumbnail-preview with id=071, upload_only=true. Then add 071 to the compared list in section 2.
- Shorts 071-1..3 (queued 29 Dec, shorts-post uploads them one a day only after the long video is public; rows appear in
  the section 3 table by themselves): for each, set Related video -> 071 (9BMP6cu-_kw) and pin our own comment
  "The answer is in the full story: https://youtu.be/9BMP6cu-_kw".
- Pin the comment question (comment_question in scripts/071-atmospheric-railway.md). The API could not post it while the video was
  private: run the engage workflow (ids=071) first, or post it by hand, then pin it (three dots > Pin).

- 2026-12-30: title CTR recorded; new thumbnail tests started on 001, 002, 051, 059 (current + one photo + scene.jpg) and 093 (photo-1..3). Add 093 to the compared list. 115 test ended without a winner.
- 2026-12-30 run: LTA account was switched in Chrome by Murat. 115-1 related video -> 115 (HBp7TLWROVg) set and verified after reload. Pinned comment for 115-1 still pending.
- 2026-12-30 run (coordinator): pinned comments set on 077-2, 077-3, 081-1, 081-2, 081-3, 115-1 via /video/<id>/comments (remove the Yanıtlanmayan filter first, then menu > Sabitle > Sabitle). Account: Lost Tool Archive was made active in Chrome by Murat; the earlier 'not listed' check happened before that switch.

# Improvement log

Weekly cycle (improve.yml, Tuesday): own stats -> judge last week's changes -> outside research -> at most 3 changes -> this log.
Rule from Murat (2026-12-03): the channel is never finished; keep checking what gets more views and better videos and apply it.

## 2026-12-03
- Numbers: 3 long videos live (Stellite, Mushet, Widia) plus Shorts; first stats snapshot comes with the first weekly run.
- This week's changes:
  - config/series.json + pipeline/series.py: "The Hardness Race" (6 parts: Mushet, Taylor-White, Stellite, Widia, Ceramic/CBN, PCD). Hypothesis: series parts lift views per viewer and subscriber conversion. Metric: views/day of series parts vs non-series, subscribers per week.
  - next.py: series parts produced first (003, 057, 058 next).
  - prompts/script-gen.md: series bridge after the cold open and next-part tease at the end.
- Outside: YouTube microdramas 6.5B views in H1 2026, 40% of views after day 30 (https://www.netinfluencer.com/youtube-launches-shorts-series-feature-as-microdramas-pass-6-5b-views-in-h1-2026/). Shows and Shorts Series are YPP only (https://support.google.com/youtube/answer/16590581).
- Needs code or Studio: after YPP, turn the series playlist into a Serial show in Studio (Content > Playlists > Add show features).

## 2026-12-03
- Numbers: 3 subscribers (first snapshot, no change yet), 1,163 channel views. Long: best Stellite 33.9 views/day, worst Widia 19.8 (2.4 days old, 0 likes). Shorts: 114 to 715 views/day; Stellite Short 1,008 views in 1.4 days. Shorts carry the channel for now, at roughly 10x the long videos' views/day.
- Last week's changes: kept, too early to judge. Hardness Race series: only one series-titled part (Widia 4/6, 19.8 views/day) is live and it is the youngest, so there is no series vs non-series comparison yet. Series bridge/tease in script-gen: no part made with it is live yet. Check again when 003 is out.
- This week's changes:
  - prompts/shorts-pick.md: list Shorts best first (posted in that order) and rank paradox openings, then failure/war, then price. Evidence: paradox Shorts 715 and 296 views/day vs 114 for "cost twice the price of gold". Hypothesis: the first Short of each episode gets more views/day. Metric: views/day of each episode's first Short vs its other two.
  - prompts/script-gen.md: prefer a physical-paradox title when the story has one, and never use the previous episode's title pattern. Evidence: "Kept Cutting While Red Hot" 33.9 views/day vs "Secret Steel" 24.1 and "Cost More Than Gold" 19.8 (only 3 videos, Stellite also had the strongest Short). Hypothesis: paradox titles raise long views/day. Metric: views/day at day 5 of 003 and later parts vs these three.
  - docs/script-structures.md: logged 051 as investigation, so 003 must avoid investigation and cold-open-crisis. Hypothesis: keeps episodes from sharing skeletons. Metric: skeleton line in 003.
- Outside:
  - YouTube blog, 2026-07-14: set a Related video on Shorts to send viewers to the long video, and pay off the Short's promise in the first 5 to 10 seconds (https://blog.youtube/creator-and-artist-stories/youtube-related-videos-traffic-guide/).
  - Search Engine Journal, 2026-10-01: recommendations favour original Shorts and cut reach for re-uploaded clips. Our Shorts are cut from our own episodes, so we are fine as long as each one stands on its own (https://www.searchenginejournal.com/youtube-original-shorts-reposted-clips-reach/591774/).
  - Tubefilter, 2026-11-25: every creator can now set custom Shorts thumbnails in Studio (https://www.tubefilter.com/2026/11/25/youtube-shorts-thumbnails-all-creators/).
- Needs code or Studio: Related video link from each Short to its episode (out/improve-issue.md).

## 2026-12-03 (correction)
- Shorts length: cut to 22 to 36 s on a misread (59.7% was "stayed to watch", not average viewed), reverted the same day after per-Short Studio data: 55 s 66.9% avg viewed / 50.9% stayed, 50 s 72.4% / 34.7%, 40 s 59.5% / 38.2%. Our own channel data beats generic benchmarks.
- New rule (prompts/shorts-pick.md): 40 to 55 s, first sentence is the clip's strongest fact or paradox in under 3 s. Metric: "stayed to watch" per Short (Studio, weekly entry).
- Learning: always check which Studio metric a number is before acting; "stayed to watch" = swipe-away rate, "average percentage viewed" = retention.

## 2026-12-03 (Studio AI advice, applied)
- Descriptions of 001/002/051: first sentence now states the searched topic ("The history of high-speed steel...", "The history of tungsten carbide cutting tools..."); search-phrase tags added. Pushed to YouTube via fix-meta.yml. Metric: YouTube search share (1% on 2026-12-03).
- script-gen: thumbnail text 2-3 words, never repeating the title, single focal point; titles lead with the surprising problem, name last; keep the forgotten/secret invention angle (Mushet 5:41 avg view).
- Live titles NOT changed: they already put the name last, and the channel is taking off (1,417 views in 48 h); a retitle now would muddy the CTR baseline. Thumbnail A/B stays a Studio Test & Compare job.
- Short e9c3P3I8EVw -> Stellite long: Related video set by the nightly Studio task on 2026-12-01.

## 2026-12-03 (human-story titles, Murat)
- Murat asked for titles in the style YouTube Studio suggested ("Why He Kept This Revolutionary Steel a Secret", "The Forgotten Inventor Behind Modern Cutting Tools"). script-gen title rule rewritten: person/decision/twist first, open question, name optional and last, concrete fact on the thumbnail when the title is a question, no em dashes.
- Live test: only 002 Mushet retitled to "Why He Kept This Revolutionary Steel a Secret" (localized titles too). Stellite and Widia keep their titles as the control. Baseline: channel CTR 1.48%, Stellite 2.76% (Studio 2026-12-03). Metric: Mushet impressions CTR in the weekly Studio entries vs its own pre-change CTR and vs the control videos. Revert if Mushet CTR is lower after 2 weekly entries.

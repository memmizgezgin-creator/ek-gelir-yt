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

## 2026-12-08
- Numbers: 10 subscribers (+7 since 2026-12-03), 6,669 channel views; Studio 27 Nov to 6 Dec: CTR 1.85% (was 1.48%), Shorts 87.5% of views, long 62.4% of watch time. Best long: "Why a Red-Hot Cutting Edge Stopped Meaning Failure" (059) 50.1 views/day at day 5, best ever; worst: Mushet 15.3 and Widia 15.2. Best Short: "The country that ran out of tungsten in a war" 440 views/day (1,356 in 3 days); worst: "cost twice the price of gold" 23.
- Last week's changes:
  - Paradox titles (script-gen): kept. Red-Hot 059 50.1 views/day and Stellite 3.20% CTR lead; the secret title (Mushet) has the lowest CTR.
  - Mushet retitle test: kept for one more week. Mushet CTR 1.14% (4,211 impressions), lowest of 4, but this is the first weekly entry, there is no pre-change per-video CTR, and Mushet converts subscribers best (6.76 per 1,000). Revert via fix-meta if it is still lowest on 2026-12-15.
  - Shorts paradox-first order: kept, not proven. The only episode posted under it (059) had its paradox Short lowest (91 vs 150 and 111 views/day), and the two biggest Shorts open on stakes/irony. One week only, and newer Shorts have inflated views/day; refined below instead of undone.
  - Series bridge/labels: kept. Series parts 15 to 32 views/day vs non-series 059 at 50, but the series-labelled Mushet converts best. 003 is the first part written with the bridge (not live yet).
  - Skeleton rotation: kept, worked (003 rivalry, 059 countdown).
- This week's changes:
  - prompts/shorts-pick.md: every episode's 3 Shorts must include one physical paradox and one big-stakes/irony opener, never a price opener when either exists. Hypothesis: stakes bring reach, paradox brings subscribers, so each episode gets both. Metric: per episode, best Short views at day 3 and subs per 1,000 views (Studio).
  - prompts/script-gen.md: CTR data refreshed (1.85%, per-video CTRs) and rule to put the physical word inside the human-story "Why" title, Red-Hot 059 as the model. Hypothesis: question + physical word beats question alone. Metric: CTR and views/day at day 5 of 003 and 057 vs 1.85% and 059's 50.
  - docs/script-structures.md + docs/audience.md (records only): 059 countdown, 003 rivalry logged, 057 steered to life-of-an-object or investigation; audience refreshed with 2026-12-08 Studio data. Metric: skeleton line of 057.
- Outside:
  - PPC Land, 2026-11-14: Studio Analytics is now Insights, Trends is now Research, with outlier scores and a "Watched by my viewers" filter (https://ppc.land/youtube-studios-numbers-learn-to-talk-as-analytics-becomes-insights/).
  - Shorts series (seasons, episodes, sequential playback), launched 2026-09-23, is for YPP creators per Tubefilter and MediaPost (https://www.tubefilter.com/2026/09/24/made-on-youtube-shorts-series-microdramas/amp/); not for us until YPP, same as Shows.
  - AIR Media-Tech tracker, updated 2026-12-04: no recommendation change in Nov; Shorts feed favours original content since 2026-10-01 (https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views). Our Shorts are original cuts, no action.
- Needs code or Studio: weekly capture of the Research tab "Watched by my viewers" outliers and Short views at 48 h (out/improve-issue.md).

## 2026-12-16
- Numbers: 13 subscribers (+3 since 2026-12-08), 8,640 channel views. Best long: 057 "He Helped Make Diamond, Then Made a Crystal That Cuts Steel Better" 47.4 views/day (day 1.4), then 003 "The Overheated Steel That Tripled Cutting Speeds" 41.9 (day 6). Worst long: 051 Widia 11.6 and 002 (retitled 2026-12-15) 13.3. Best Short: "Why the Second Hardest Crystal Beat Diamond on Steel" 144.5. Worst Short: "The Inventors Who Stunned Paris, Then Lost in Court" 8.0.
- Shorts make about 963 views/day and long videos about 204 (4.7x, down from about 10x on 2026-12-03). Every older long video gained 57 to 83 views this week. No new Studio or reach data since 2026-12-03 and 2026-12-14, so there is no per-video CTR.
- Last week's changes:
  - shorts-pick paradox plus stakes mix: kept, worked. The paradox Short led both new episodes: 003 113.7 vs 42.7 and 8.0; 057 144.5 vs 82.3 and 48.0. There is no subscribers-per-1,000 data (Studio entry missing).
  - script-gen physical word in the title: kept. 003 got 41.9 at day 6 and 057 got 47.4, close to 059's record of 50.1 at day 5. CTR is not yet measurable.
  - Mushet retitle test: closed. Murat replaced the secret title on 2026-12-15 ("How Did a Steel Bar Harden Itself Without Water or Oil?"); compare its CTR from 2026-12-17 in docs/reach.md.
  - Series bridge and labels: kept. Series parts 003 (41.9) and 057 (47.4) now lead, while non-series 062 and 055 got about 20 at day 0.5 to 1.4.
  - Skeleton rotation: kept, worked (057 life-of-an-object, 062 investigation, 055 cold-open-crisis).
- This week's changes:
  - prompts/script-gen.md: the title rule is brought back in line with the permanent human-story rule. The riddle stays as the open question, but a person, decision or twist leads. Twist statements are the default and literal question titles are rationed to at most every third episode. Evidence: twist statements 47.4 and 41.9 views/day vs question titles 13.3 and 20; vidIQ 2026-07-16 has question titles at 0.82x. Hypothesis: twist-led human-story titles beat literal questions in browse and suggested. Metric: views/day at day 5 and CTR in reach.md of 058 and the next 2 episodes vs 003 and 057.
  - prompts/shorts-pick.md: no Short may open on a court, patent or credit dispute; open on the disputed physical thing instead. Evidence: 003's court and credit Shorts got 42.7 and 8.0 vs 113.7 for its paradox Short. Hypothesis: raises the weakest Short of each episode. Metric: views/day at day 3 of each episode's third Short.
  - docs/script-structures.md: logged 057, 062 and 055 and steered 058 (series finale) to rivalry with a twist-statement title. Hypothesis: keeps the skeletons varied. Metric: skeleton line of 058.
- Outside:
  - AIR Media-Tech tracker, updated 2026-12-04: no long-form recommendation change in Nov or Dec. Shorts series went live globally on 2026-11-19, custom Shorts thumbnails reached the Studio mobile app on 2026-11-23, and fully AI music lost Premium and Music payouts on 2026-12-04 (https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views). That change covers music only; Tubefilter 2026-12-08 confirms it says nothing about AI narration or images (https://www.tubefilter.com/newsletter/youtube-is-done-paying-for-ai-slop-music/).
  - YouTube Help, fetched 2026-12-16: Test & Compare tests up to 3 titles or thumbnails, picks the winner by watch time, and needs advanced features and desktop, not YPP (https://support.google.com/youtube/answer/16391400).
  - vidIQ title study of 4M 2026 uploads, 2026-07-16: question titles averaged 0.82x, "X does something surprising" nearly 2x and "X turned into Y" over 3x. It is observational and not split by niche (https://vidiq.com/tr/research/youtube-title-formulas-study/).
- Needs code or Studio: the weekly Studio entry has been missing since 2026-12-03, plus a Shorts series check and Test & Compare on 003 and 057 (out/improve-issue.md).

## 2026-12-22
- Numbers: 16 subscribers (+3 since 2026-12-16), 10,022 channel views. Best long: 081 "Why Did a 40 mph Wind Tear a Steel Bridge Apart?" 22.4 views/day (day 3.9) and 055 22.2; worst: 077 "The Ship That Crossed the Atlantic With Two Spinning Towers" 8.0 and 051 8.8. Best Short: 077 "The Ship Pulled Along by a Spinning Drum" 164.8 (day 0.8); worst: 055 "The Oil Pressure That Threw a Machine Apart" 1.0 and "He Failed for 20 Years Lowering Cannon Onto a Drill" 1.7.
- Shorts about 800 views/day vs long about 160 (5x). Long CTR 28 days 1.45 to 2.97%; 77% of long impressions come from Suggested at 1.56% (Ask Studio 2026-12-21). Retention at 0:30: 081 85% (best of ten), 055 64%, 077 73%.
- Last week's changes:
  - script-gen twist-led human-story titles (2026-12-16): superseded on 2026-12-17 by Murat's permanent "So how?" rule; the data agrees: the only human-led new title, 057 "He Helped Make Diamond...", has the lowest new CTR (1.89%) against 055 2.16%, 081 2.04%, 077 2.54%.
  - shorts-pick no court or credit openers: kept. No new Short opened on a dispute; the weakest Shorts this week failed on a person, a date or a back-reference opener instead (sharpened below).
  - script-structures logging: kept, but it had fallen behind (077, 081, 115, 069 not logged), fixed below.
  - From 2026-12-08: paradox plus stakes Short mix kept (the object-paradox Short led again in 077 and 055); retitles of 001 and 059: 001 CTR 7d 3.80% vs 1.99% before, 059 1.66% vs 2.54%; impressions under 110 a day, so noise until the 2026-12-25 check in docs/title-tests.md.
- This week's changes:
  - prompts/shorts-pick.md: the first sentence must be a self-contained scene with the object as subject, no date, no back-reference, no person. Evidence: self-contained openers 164.8, 72.9, 30.5 views/day vs 1.0, 1.7, 7.7, 9.0 for "All that pressure...", the cannon/He Failed run, "Of ninety-seven...", "On 25 April 1857..." across 3 episodes. Hypothesis: lifts the weakest Short of each episode. Metric: day-3 views/day of the weakest Short of 115 and 069 vs this week's 1.0 to 9.0.
  - docs/script-structures.md: logged 077, 081, 115, 069 (four explainers in a row) and paused the explainer skeleton for the two episodes after 069. Evidence: variety rule and the repetitive-content risk; explainer results are split (081 45.0% viewed, 077 33.4%). Hypothesis: keeps episodes varied while the test is judged. Metric: skeleton line of the next two scripts; 7-day average view duration in seconds of 115 and 069 vs 001, 002, 051, 059.
  - docs/audience.md: added the 2026-12-21 Studio picture (72/25/3 format overlap, 77% Suggested) and the 2027 goal of watch hours. Hypothesis: writers aim the long video at seconds watched per view. Metric: average view duration in seconds of new long videos (baseline 260 to 596 s).
  - Considered and not done: Studio's "hook in the first 45 to 50 characters" title advice. Our own titles show no length effect (48 to 58 characters: 1.45 to 2.54% CTR; 59 to 69: 1.89 to 2.97%), and ytgrowth.io found near-zero length correlation across 28,947 videos.
- Outside:
  - YouTube blog (fetched 2026-12-22, post dated 2026-08-10): from 2027-02-01 new YPP applicants need 8,000 watch hours in 365 days or 20 million Shorts views in 90 days, and Shorts revenue sharing needs 10 million Shorts views in 90 days (https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/). The Tech Outlook, 2026-12-16, confirms the date and adds the activity rule of 2 long videos or 5 Shorts per 90 days (https://www.thetechoutlook.com/news/apps/youtube-announces-three-updates-to-the-youtube-partner-programme-will-be-applicable-from-1st-february/).
  - AIR Media-Tech tracker, last updated 2026-12-04: no recommendation change since; public view counts include TV co-viewers since 2026-11-16 (CTR and YPP unchanged), TV channel pages got a formats shelf on 2026-11-19 (https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views).
  - Tubefilter, 2026-07-13 (no newer policy found): content that "looks like it's made with a template" is demonetized as inauthentic; AI use itself is not banned, generic templated AI content without the creator's own insight is (https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/). Supports the explainer pause.
- Needs code or Studio: next.py never picks series finale 058 because queued topics always go first, plus the "a 800 Degree" Short title of 115 (out/improve-issue.md).

## 2026-12-30 (daily)
- Numbers: long CTR last 7 report days (to 2026-12-28) 1.99% on 5,233 impressions; the 7 days before 2.17% on 7,890. Goal 6%. Long CTR 28 days about 2%. Checkup 2026-12-30: 115 keeps 0:30 retention at 49% (median 76%), 055 at 64%; the drops are the list and definition sentences already cut (115 at 0:23 to 0:31, 055 at 0:15 to 0:23). New long videos 069 (8 views) and 093 (3.26% CTR, 521 impressions) are too early to judge.
- Stalls: none. `checkup.py new` had no unseen findings. Scheduled work is in place: 071 publishes 2027-01-05 15:30 Amsterdam with its end screen and Test & Compare still to do (docs/studio-queue.md).
- Judged: title tests 001 and 059 (2026-12-18 change) inconclusive, titles kept (docs/title-tests.md). Shorts and 2026-12-22 pick and structure changes: kept, check dates 2027-01-05 (7-day view duration of 115 and 069 against 001, 002, 051, 059). Not judged yet.
- Changed: nothing new today. Open from 2026-12-30 (Studio research): familiar-object title rule and full-frame bright first cover for new videos (prompts/script-gen.md, docs/competitors.md), check date 2027-01-13 on new CTR for the next 2 long videos with 500+ impressions. Thumbnail tests running on 001, 002, 051, 059 and 093 are a measurement, not a change. Three open changes is the limit, so nothing added.
- Outside: nothing new in this run; the 2026-12-30 Studio research (Trestle, Full Chrome, Ask Studio advice on a known subject and one focal object) is already in docs/competitors.md.

# Retention findings, 2026-12-17

Source: docs/retention.md (pipeline/retention.py, YouTube Analytics retention curves to 2026-12-16, six long
videos 001, 002, 003, 051, 057, 059; each 18 to 21 minutes). Weekly rerun: .github/workflows/retention.yml.

1. Almost all loss is in the first minute. Section 1 (the hook, 0:00 to about 1:15) loses 31 to 49 points in
   five videos and 47 in 003. After 2:00 the curves fall only about 1.4 points a minute, and from 5:00 on
   most sections lose 0 to 3 points.
2. The single biggest drop of every video sits at 0:20 to 0:35, on a framing line, not on a fact:
   001 "Push it too fast and the edge began to glow ..." then "Then an inventor in a small town in Indiana";
   002 "And the steel he made still shaped how metal is cut for generations after him." (-11 pt);
   003 "At stake was who owned a heat treatment." (-21 pt);
   051 "And it was on sale to machine shops." (-10 pt);
   059 "That moment started a long argument with one question in it." (-23 pt), then
   "Over the next century, five materials gave five different answers." (-7 pt).
   Rule added: between 0:12 and 0:50 only concrete events, objects and numbers (pace_check.py "opening drift").
3. By 1:00 the best openings (002 72 %, 051 68 %) start on a strange concrete fact and a price; the worst
   (003 47 %, 059 54 %, 057 55 %) start on a court ruling, an exhibition scene or a series frame.
4. Mid-video "tempo drops" are not visible yet. After 2:00, stretches more than 60 s past the last open loop lose
   1.43 points a minute, the rest 1.41. So the 60 to 90 s re-hook rule (Murat's dopamine pack) is kept as a test,
   not as a proven fix; the weekly report will show whether the new videos (081 on) hold better after 2:00.
5. YouTube's relative score in the first 10 % is 0.32 to 0.58 (0.5 = typical for the length): 003 (0.32) and
   057 (0.38) are below typical at the start, 002 (0.58) above.

What to compare next: 081 and later videos (pace check, result-first opening, beats and punch-ins) against
these six on the same marks (0:30, 1:00, 2:00, loss per minute after 2:00).

## 2026-12-30: why 115 and 093 were watched only 15 and 19 percent

Data: YouTube Analytics by traffic source, lifetime to 29 Dec, and the curves in docs/retention.md.

1. Mostly the traffic mix. Home feed and subscription viewers (SUBSCRIBER) watch little of every video:
   001 71 s, 055 55 s, 002 42 s, 057 44 s, 059 37 s. Suggested viewers (RELATED_VIDEO) watch far longer:
   001 783 s, 002 695 s, 059 670 s, 055 383 s. 115 was about 90 percent and 093 about 70 percent Home, so
   their overall averages are not comparable with the older videos.
2. They are also weaker like for like. 115 held Home viewers 26 s (093 45 s on 37 views) and suggested viewers
   159 s on 45 views. Share of viewers at 0:30: 115 49 percent, 093 47 percent, the other ten videos 64 to 87.
3. The loss is in the opening. 115: 91 percent at 0:15, 49 at 0:30, on the consequence line and the list
   "Trapped carbon, a blue blade, alloy steel...". 093: 74 to 47 between 0:15 and 0:30, on "Hit the water too
   hard..." and "the answer was a spinning drum, two lamps and a hand-held triangle". Both had text cards there.
   After 5:00 the curves are flat.
4. Cause in our prompts: packaging-review.md still asked for a line listing the steps of the answer, although
   the explainer rule (PR 76) forbade it. Fixed, plus a pace_check mark and no words/title cards before 40 s.
5. Not shown by the data: localized titles (115 already averaged 60 s on its first day, before they were added;
   the country split is mostly hidden), voice or narration speed. Card effect is a hypothesis (two videos).
6. Judge new videos by seconds watched per traffic source (now in docs/reach.md), not by the overall average.

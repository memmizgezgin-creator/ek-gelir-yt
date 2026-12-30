# Title tests (2026-12-18, impossibility + "So how?" rule)

Why: Ask Studio compared us with the channel that broke out (715K, 620K and 124K views on riddle titles). Ours: CTR 2.0 to 2.4 percent on long videos, but the viewers who click stay (001: 9:37 average, 49 percent; 059: 7:05, 39 percent). The problem is the click, so the title changes, not the film. The new rule is in prompts/script-gen.md (title rule, thumbnail rule), enforced by pipeline/title_check.py.

## Retitled videos

| Video | Old title | New title | Alternatives (Test & Compare) | Title changed |
|---|---|---|---|---|
| 001 (WDf2hU5lk54) | The Alloy That Cuts Steel While Glowing Red Hot | Steel Tools Go Soft When Red Hot. So How Did One Keep Cutting? | Why Did a Glowing Red Tool Keep Cutting Steel? / Why Did One Alloy Stay Hard While Glowing Red? | not yet, after merge run engage.yml with ids=001 |
| 059 (8Vr3nF9TPQM) | Why a Red-Hot Cutting Edge Stopped Meaning Failure | Red-Hot Steel Is Soft. So How Can a Red-Hot Edge Cut Steel? | Why Does a Glowing Edge Keep Cutting Instead of Failing? / You Can't Cut With an Edge That Glows. So How Do Modern Tools? | not yet, after merge run engage.yml with ids=059 |

## Baseline for the CTR comparison (docs/reach.md of 2026-12-17, 28 days)

| Video | Impressions | CTR 28d | CTR 7d | Avg % viewed |
|---|---|---|---|---|
| 001 | 2,435 | 2.96% | 2.22% | 48.2 |
| 059 | 2,514 | 2.39% | 2.50% | 39.1 |

Compare on 2026-12-25 and 2027-01-01 using the daily CTR table in docs/reach.md: the 7 days after the title date against the 7 days before (fill in the exact change date here when engage.yml has run). Impressions are small (about 60 to 110 a day each), so read a change below 0.7 points as noise. The thumbnails stay as they are, so a CTR change belongs to the title. Fix the date of the change here:

- 001 changed on: 2026-12-18
- 059 changed on: 2026-12-18

## Result (measured 2026-12-30, data through 2026-12-28)

7 days before (11 to 17 Dec) against 7 days after (19 to 25 Dec), change day excluded.

| Video | Before: impressions, CTR | After: impressions, CTR | Reading |
|---|---|---|---|
| 001 | 261, 3.1% | 109, 0.0% | inconclusive: about 3 clicks expected, 0 seen |
| 059 | 480, 1.9% | 25, 0.0% | inconclusive: too few impressions |

The drop is larger than 0.7 points on paper, but the samples are too small to judge the titles. Impressions fell sharply after the change week; this table cannot say why. The titles stay.

## Priority topics

topics.json now has "priority": true, which next.py puts ahead of the category mix: 069 (tungsten runs out in a war, from the Short with 1,359 views) and 115 (why one alloy stays hard when steel goes soft, from the Short with 121 percent average viewed). 115 is a mechanism episode, not a second Stellite biography, because 001 and 059 already cover the history and the ranking.

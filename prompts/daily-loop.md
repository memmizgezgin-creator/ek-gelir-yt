# Daily improvement loop (Lost Tool Archive)

Run once a day, 21:30 Europe/Amsterdam, by one Claude scheduled task. Approved and requested by Murat on 2026-12-30:
the channel must improve every day without anyone asking.

Goal: CTR of long videos above 6% (today about 2%). Every change serves first the click (topic, title, thumbnail),
then the first 30 seconds. Never read CTR without impressions and traffic source: a high rate on 50 impressions is
not a success. The goal is not guaranteed; say plainly where we stand.

## 1. Fresh numbers
1. `gh api -X POST repos/memmizgezgin-creator/ek-gelir-yt/actions/workflows/reach.yml/dispatches -f ref=main`, wait
   until that run completes (about 2 minutes; check every 30 s, give up after 10 minutes), then `git pull`.
2. Read docs/checkup.md (goal line, findings, per video table), `python3 pipeline/checkup.py new` (what Murat has not
   heard yet), docs/reach.md (daily CTR, traffic sources, hand-written Studio notes at the end),
   docs/improvement-log.md (last 7 entries), docs/studio-queue.md, docs/thumbnail-tests.md, docs/title-tests.md.
   If the run failed, say so in the report and fix the cause if it is in this repo. Never invent a number.

## 2. Stalls first
A "stall" finding (nothing scheduled, a failed run, stuck Shorts, parked topic, stale data): find the cause in the run
log and fix it. That is today's change.

## 3. Outside
Read docs/topic-radar.md (weekly, radar.yml) and the newest Studio insight. At most 3 web searches for something new
on growing channels of our kind (riddle titles, thumbnails, topics) or a YouTube change. Use only what you fetched.

## 4. Judge earlier changes
For every open change in the log: did its check date arrive and is there enough data (at least 500 impressions for a
CTR verdict, 100 views for a retention verdict)? Keep it, undo it, or leave it open. Do not undo on one video.

One-off check (PR 114): when video 116 has been produced, look at it once and log whether the painted-scene cover
with the title on top (pipeline/thumb_photo.py) and the roughly 30 s moving cutaway opening (prompts/shots-gen.md
rule 11) both came out; fix what did not. Delete this paragraph afterwards.

## 5. One piece of work, every day
The channel must move forward every day (Murat, 2026-12-30). Waiting for a measurement only blocks changing the
same rule or the same published video again; it never blocks the day. Pick the most valuable work the evidence
supports, for example:
- the next video to publish or build (not yet public): a stronger topic, title and thumbnail variants;
- its opening: compare the first 30 seconds with the openings of growing example channels and fix what is weaker;
- a visible gap in diagram or picture quality, in the next script or its shot list;
- a new lesson from a growing channel, worked into the next production;
- only when its evidence is there: a new title (engage.yml with ids=<id>) or cover (docs/studio-queue.md) for a
  published video with 500+ impressions and CTR under the median, no Test & Compare running on it and unchanged for
  14 days; or a writing rule (prompts/*.md) with no other open change to it.
The limit of 3 open changes counts rules and published videos awaiting a measurement, not work on videos that are
not public yet. Do not change something only to have changed something: write "nothing to do" only when you checked
the list above and it is really so, and say what you checked.

## Limits
- No spending, no paid services, no new keys. Nothing runs on Murat's Mac. No em dashes.
- Never loosen the fact check, the quality gate, sourcing or the AI disclosure. No misleading titles or thumbnails.
- Murat's standing rules stay (title rule, hook rule, two long videos a week, prompts/improve.md "Hard limits").
  Changing the channel concept, the format or the rhythm, deleting anything, or anything that cannot be undone:
  do not do it, ask Murat in the report.
- Pinned topics ("pin" in topics.json) keep their place.
- The current title and thumbnail rules are in prompts/script-gen.md (they win over older wording in
  prompts/improve.md). Read the end of docs/competitors.md before changing titles, covers or topics; example
  channels Murat sends are studied elsewhere, do not redo them.
- Small text, prompt, queue or config changes: commit to main (Murat: no merge questions in this repo). Pipeline code
  or workflow changes: branch, pull request, check it runs, merge.

## 6. Log
Append to docs/improvement-log.md:

## YYYY-MM-DD (daily)
- Numbers: long CTR 7d and impressions, before that, one line per new video.
- Judged: earlier change -> kept / undone / open, metric.
- Done: file, what, evidence, and for a change that needs measuring its metric and check date. Or "nothing", why.
- Outside: finding with link and date, or "nothing new".

## 7. Report
In Turkish, short (at most about 120 words), plain sentences, no em dashes:
- where we are against the 6% goal (CTR, impressions, change since last week);
- new findings from `checkup.py new`, with cause and fix, if any;
- what you did today and what you learned;
- what comes next;
- what Murat has to do, only if something.
After posting it: `python3 pipeline/checkup.py ack`, commit radar/checkup-seen.json and push. If nothing is needed
from Murat, resolve the thread.

# Script skeletons

Each episode names one of these in its front matter (skeleton: <name>). The next episode must use a different skeleton from the last two, so the channel never feels templated (YouTube's July 2026 guidance on repetitive content). The hook, open loops, villain and "Where you see it today" rules in prompts/script-gen.md apply to all of them.

## cold-open-crisis
Start inside the crisis (the tool failing, the deadline, the accident). Flash back to how it got there. Build the invention, its golden age, the rival that ends it, and come back to the crisis to close the loop.

## rivalry
Two materials or two people fighting for the same job. Alternate between them section by section. The turning point is the test, the court case or the war order that decides it. End with who really won and why.

## investigation
Open on a mystery object or a strange fact ("this tool is in every jet engine, and nobody knows its name"). Each section answers one question and raises the next. The final answer reframes the start.

## countdown
Built around a hard deadline or a race (a war production target, a record attempt, a patent expiring). Each section moves the clock forward. Stakes rise until the deadline, then the aftermath.

## life-of-an-object
Follow one physical object (a single tool bit, a valve, a saw blade) from ore to scrap. The big history happens around it. Good for showing the engineering at the cutting edge up close.

## explainer
Technical explanation format (decided 2026-12-09 from the Polezero study, widened 2026-12-15 to the whole channel concept: the untold history of inventions, engineering and technology). Test run of 4 episodes, one per category: 077 Flettner rotor ship (forgotten), 081 Tacoma Narrows (disaster), 093 bouncing bomb (war), 106 steel balls (precision); topics.json "fmt": "explainer". Open on the phenomenon in one line and show it. Each section explains one physical step of the mechanism with a plain diagram (HyperFrames, patent drawings, cut-away sketches) on screen for most of its length; archive photos support, they do not lead. People and dates stay under a fifth of the runtime and come in only where they change the mechanism. The last section shows where the same engineering is used today, brand-neutral, no product names. Same length, riddle title and quality gate as every other episode (at least 12 minutes, 10 licensed images). After all 4 are out, compare their 7-day average view duration and CTR with the story-led episodes in docs/reach.md before making more.

Teardown addendum (2026-12-18, Inked Engineering "You Can't Clamp a Ball. So How Did They Make It Perfectly Round?", 680K in one day on a ~6.3K subscriber channel, analysis in project files rakip-analizi/inked-ball/analiz.md): paradox by 0:13, first piece of the answer at 0:23, first diagram at 0:28, no answer list in the hook; 9 question-titled sections, one diagram scene each, label on the narrated sentence, primary-source quotes on screen, 168 wpm, closing line repeats the first line, thumbnail with the machine large and a 3 to 4 word question. The concrete rules are in prompts/script-gen.md (explainer bullet) and prompts/shots-gen.md (rules 9 and 10).

## Used so far
- 001 Stellite: cold-open-crisis (written before this list, closest match)
- 002 Mushet steel: cold-open-crisis (written before this list, closest match)
- 051 Widia carbide: investigation
- 059 Red-hot cutting alloys: countdown
- 003 Taylor-White process: rivalry
- 057 Ceramic and CBN inserts (Hardness Race 5/6): life-of-an-object
- 062 Sheffield grinders: investigation
- 055 Gun drilling: cold-open-crisis
- Next (058 PCD, Hardness Race 6/6, series finale; decided 2026-12-16): not investigation or cold-open-crisis (last two published), and not life-of-an-object (previous series part). Use rivalry: man-made diamond against carbide on aluminium and composites, with the tool-life test as the turning point, which closes the "diamond cannot cut steel" loop of part 5. Cold open on a physical event, not a court or patent scene. The title follows the 2026-12-17 rule: the mechanical problem with the object as subject, no person and no history words (prompts/script-gen.md). After 058, the next free skeletons are countdown and explainer.
- 077 Flettner rotor ship: explainer
- 081 Tacoma Narrows: explainer
- 115 Why hot metal stays hard: explainer (public 2026-12-22)
- 069 Tungsten smuggling: explainer (script written, next after 115)

## Explainer pause (2026-12-22)
Four explainers in a row (077, 081, 115, 069) is the templated sameness this file exists to prevent, and it already fills the 4-episode test (093 and 106 were the plan, 115 and 069 took their places). Interim result (docs/reach.md and docs/retention.md, 2026-12-21): 081 has the best opening of all ten long videos (85% still watching at 0:30, average 45.0% viewed), 077 the weakest middle (33.4% viewed, relative score 0.22 in the second half). Story-led 001 and 002 hold 50 to 53% and about 10 minutes per view. Rule until the test is judged: the next two episodes after 069 use a non-explainer skeleton (countdown, investigation or rivalry; not the skeleton of the episode before), even when the topic has "fmt": "explainer"; keep the explainer's diagram-per-mechanism and on-screen-label habits inside those skeletons. Judge the test when 115 and 069 have 7 days: average view duration in seconds and average % viewed of the four explainers against 001, 002, 051 and 059. Since 1 February 2027 new YPP applicants need 8,000 watch hours (blog.youtube), so seconds watched per view is the deciding number, not % alone.

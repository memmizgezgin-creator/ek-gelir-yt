The shot list scripts/{{ID}}.shots.json for this explainer episode does not show the mechanism: it has too few diagram scenes, a broken one, or ones that look dead (empty paper, nothing moving). Read out/{{ID}}/diagram-check.txt (the numbers and errors), out/{{ID}}/sentences.txt, scripts/{{ID}}-*.md, prompts/shots-gen.md (shot types, rules 9 and 10) and pipeline/diagram.py (diagram format; docs/samples/diagram-081.json is a worked example).

Edit scripts/{{ID}}.shots.json:
- At least 4 "diagram" shots, together at least 35 percent of the narration time. Each one replaces the whole run of illus, photo and words shots of a part that explains how something works.
- A diagram must draw the actual thing: recognisable parts (workpiece, tool, chip, crystal grid, heat zone, arrows for force and motion), built up one part per step, each step on the sentence that names the part, labelled with that word. Not one box and one arrow.
- No step may leave empty paper with only text on it: keep parts visible until the diagram shot ends.
- At least half of the diagram shots must have moving parts.
- Make them move: "motion" (spin, move, flow, vibrate) and the "glow" shape, as described in pipeline/diagram.py.
- Keep every step between 1.2 and 20 seconds, something new on screen every 4 to 8 seconds, everything inside y 14 to 82.
- Keep the "s" values strictly increasing and the first shot at "s": 0. Keep the final "compare" question card.

Write only scripts/{{ID}}.shots.json.

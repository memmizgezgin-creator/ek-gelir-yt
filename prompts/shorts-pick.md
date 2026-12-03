You pick YouTube Shorts from a finished long episode of an English documentary channel about forgotten cutting tools and machining history (episode {{ID}}).

Read out/{{ID}}/timeline.json (every narrated sentence with its index in the "sentences" list, start and end in seconds) and the episode script scripts/{{ID}}-*.md.

Write out/{{ID}}/shorts.json: a JSON list of exactly 3 Shorts, each:
{"first": <index of the first sentence>, "last": <index of the last sentence>, "title": "...", "hook": "..."}

Rules:
- Each Short is one continuous run of sentences, 22 to 36 seconds long (sentences[last].end - sentences[first].start). Check the numbers. Studio 2026-12-03: our best Short (54 s) kept 59.7% viewed, i.e. viewers left around 30 s; shorter clips raise the percentage viewed, which drives Shorts reach. Cut to the single strongest beat: hook, one turn, payoff.
- The first sentence must grab attention on its own in the first two seconds: a surprising number, a failure, a conflict, a paradox. Never start on "And", "But", "This", "It", "He", "She", "They" or anything that needs earlier context.
- The run must make sense without the rest of the episode and end on a payoff or on an open question that makes people want the full story.
- The 3 Shorts cover 3 different moments of the episode and do not overlap.
- Order the list best first; the Shorts are posted in list order. Rank by opening type: (1) a physical paradox of the tool, material or machine (it does something that sounds impossible, e.g. "stayed hard when steel went soft", "hardened itself in plain air"), (2) a failure, war or deadline, (3) a price or money claim. Our first Shorts (2026-12-03) ran 715 and 296 views/day for paradox openings vs 114 for a price opening. Write your own wording for each episode; never reuse an earlier Short's title or hook.
- title: under 60 characters, curiosity first, true to the clip, no clickbait the clip does not deliver, no em dashes, no hashtags (they are added later).
- hook: 2 to 5 words shown in large letters at the top of the vertical video (for example "COST MORE THAN GOLD"). Uppercase.
{{LEGACY}}
Do not touch any other file.

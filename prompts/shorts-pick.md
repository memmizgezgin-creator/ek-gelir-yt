You pick YouTube Shorts from a finished long episode of an English documentary channel about forgotten cutting tools and machining history (episode {{ID}}).

Read out/{{ID}}/timeline.json (every narrated sentence with its index in the "sentences" list, start and end in seconds) and the episode script scripts/{{ID}}-*.md.

Write out/{{ID}}/shorts.json: a JSON list of exactly 3 Shorts, each:
{"first": <index of the first sentence>, "last": <index of the last sentence>, "title": "...", "hook": "..."}

Rules:
- Each Short is one continuous run of sentences, 47 to 55 seconds long (sentences[last].end - sentences[first].start). Check the numbers. Our own Studio data (2026-12-03, first 8 h): 55 s Short 66.9% average viewed and 50.9% stayed to watch (best), 50 s 72.4% / 34.7%, 40 s 59.5% / 38.2%. Retention flattens after about 20 s, so length is not the problem; the first seconds are.
- The first sentence decides "stayed to watch" (viewers who do not swipe away). It must be the single most striking fact or paradox of the whole clip, said in under 3 seconds, with no setup before it. If the strongest line sits later in the episode, start the run there. Avoid runs with a slow or recap sentence in the middle.
- The first sentence must grab attention on its own in the first two seconds: a surprising number, a failure, a conflict, a paradox. Never start on "And", "But", "This", "It", "He", "She", "They" or anything that needs earlier context.
- The run must make sense without the rest of the episode and end on a payoff or on an open question that makes people want the full story.
- The 3 Shorts cover 3 different moments of the episode and do not overlap.
- Order the list best first; the Shorts are posted in list order. Rank by opening type: (1) a physical paradox of the tool, material or machine (it does something that sounds impossible, e.g. "stayed hard when steel went soft", "hardened itself in plain air"), (2) a failure, war or deadline, (3) a price or money claim. Our first Shorts (2026-12-03) ran 715 and 296 views/day for paradox openings vs 114 for a price opening. Write your own wording for each episode; never reuse an earlier Short's title or hook.
- Opener types (Studio data 2026-12-12, replaces the older mix rule): concrete visual or physical claims win ("The Tool That Glowed Red and Kept Cutting" 73% stayed, "alloy that stayed hard when steel went soft" 64%, "country that ran out of tungsten in a war" 64%). Abstract irony or ideas lose ("The irony that killed Stellite" 27%). All 3 Shorts must open on something a viewer can picture in 2 seconds (a glowing tool, a price, a country running out of a metal, a physical failure). Never pick an opener that is a conclusion, an irony or an abstract idea. Rotate between a physical paradox, a war or price stake and a failure you can picture.
- title: under 60 characters, a human-story curiosity title (permanent rule, Murat 2026-12-03): a person, a decision or a twist first, leaving a question the clip answers, e.g. "Why He Kept This Steel a Secret", "He Made Steel Harden in Air, Then Died Broke", "The Metal That Kept Cutting While Red Hot". True to the clip, no clickbait the clip does not deliver, no em or en dashes, no hashtags (they are added later).
- hook: 2 to 5 words shown in large letters at the top of the vertical video (for example "COST MORE THAN GOLD"). Uppercase.
- Studio data 2026-12-12: 80% of our traffic comes from the Shorts feed but only 1 of 1,287 long-video views came from a Short. End each run on the open question or the payoff teaser that makes the viewer ask for the full story, because the end card (WATCH THE FULL STORY), the description link and the pinned comment point to the long video.
{{LEGACY}}
Do not touch any other file.


## Retention rules from Studio analysis (2026-12-08)
- Our Shorts lose most viewers between seconds 4 and 8. Seconds 4 to 8 must add a second hook or visual tension (a number, a stake, a physical event), never an abstract definition or a general-problem sentence.
- Never give the payoff early. Hold the twist for the last 10 seconds.
- Put the concrete physical scene (a tool glowing red and still cutting) by second 15 at the latest; the viewer stops leaving once the concrete scene starts.
- Every Short links the matching long video (Related video, set in Studio) and its description starts with "Full story:" plus the long video URL.

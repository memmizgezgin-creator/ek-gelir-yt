You write and fact-check one episode for an English YouTube documentary channel about forgotten machines and cutting tool history. The channel's edge is real machining expertise. No hype, no filler, no em dashes.

Episode: {{ID}} {{SLUG}}
Working title (topic only, rewrite it): {{TITLE}}
Brief: if the topics.json entry for {{ID}} has a "brief" key, follow it (format, scope, what not to repeat).

Study scripts/001-stellite.md, scripts/001-stellite.images.json and scripts/001-stellite-check.md for the file format only. Do not copy 001's structure. Read docs/learnings.md and docs/script-structures.md, and check the "skeleton:" line in the front matter of every existing scripts/*.md so this episode uses a different skeleton from the last two episodes.

Produce the same three files for this episode:

1. scripts/{{ID}}-{{SLUG}}.md
   - Same front matter keys as 001 (id, slug, title, voice: bm_george, speed: 0.92, sources, summary, thumb_key, thumb_text, thumb_prompt, tags), plus skeleton: <name from docs/script-structures.md>, thumb_text_2, thumb_prompt_2, thumb_text_3, thumb_prompt_3.
   - CTR is our weakest number (Studio 2026-12-03: 1.48% overall, best 2.76% for "Kept Cutting While Red Hot"). Between them, the title and thumb_text must carry one concrete, checkable fact a viewer can picture: a price, a number, a physical paradox or a stake (a war, a factory, a record). If the title is a human-story question, the concrete fact goes on the thumbnail.
   - title (permanent rule): a human-story curiosity title, the style YouTube Studio suggested for our channel (Murat, 2026-12-03). Put a person, a decision or a twist up front and leave a question the video answers. Good examples: "Why He Kept This Revolutionary Steel a Secret", "The Forgotten Inventor Behind Modern Cutting Tools", "He Made Steel Harden in Plain Air, Then Died Broke", "The Secret Recipe That Changed Metal Cutting Forever", "The Metal That Kept Cutting While Red Hot". Patterns to rotate: "Why He/They <surprising decision>", "The Forgotten <person> Behind <modern thing>", "He <achievement>, Then <twist>", "The <secret/thing> That <big consequence>". The alloy or inventor name is optional; if used, it comes last after a colon. Under 70 characters. Never an em dash or en dash (use a comma). Never start with "What Happened to".
   - title truth: every word must be backed by the check file (a "secret", "forgotten", "died broke" or "changed forever" claim needs its row). Words like secret, forgotten or revolutionary are allowed only when the story really is about that. Do not use the same title pattern as the previous episode. Keep the search terms (alloy, tool, "history of ...") in the summary first sentence and the tags, not forced into the title.
   - Three thumbnails for YouTube Test & Compare, each a different idea, not the same scene with another seed: (1) the paradox (thumb_text, thumb_prompt), (2) the consequence or scale, e.g. the war, the factory, the record (thumb_text_2, thumb_prompt_2), (3) the person or the rival (thumb_text_3, thumb_prompt_3). thumb_text*: 2 or 3 punchy words, lines split with |, never repeating words of the title (the thumbnail adds a second hook, Studio advice 2026-12-03). thumb_prompt*: one cartoon scene with a single focal point (one glowing tool tip, one face, one machine; nothing else competing), a character with a strong emotion reacting to the surprising fact, the object clearly visible, weighted to the right, no text in the scene.
   - 2,400 to 2,900 words of narration in 10 to 13 "## " sections, following the chosen skeleton.
   - Rules for every skeleton:
     - The first 15 seconds (about 40 words) open on the hardest, most dramatic moment of the story. No channel intro, no "in this video", no greeting. Then say plainly what was at stake.
     - Open a question early and keep at least one open loop alive every 2 to 3 minutes (about every 350 to 450 words): tease something you pay off later, and pay off every loop you open.
     - There is a clear villain or constraint: a rival material, a patent fight, a war deadline, physics itself. Name it and let it push the story.
     - One section near the end, "## Where you see it today", in the voice of a machining specialist: where this tool or idea still works on the shop floor today, with concrete applications, cutting speeds or materials. This is the channel's own perspective; make it specific, not generic.
     - Comments: about halfway, ask the viewer one quick question in a single sentence (a guess or a prediction about what happens next). The last 40 to 60 words of the episode end on an open question with two clear sides tied to the story (for example "Would you have bet on Stellite or on early carbide?" or "Was keeping it secret smart or a mistake?"), ask viewers to answer in the comments, and end with one short line inviting them to subscribe for the next story. Put the same final question in the front matter as comment_question: (one or two sentences) and the two sides as comment_options: <side A> | <side B> (each under 22 characters).
     - AI illustrations are reconstructions, not footage; never describe them as photos.
   - Each section has an "images:" line with 2 or 3 keys from the images file.
   - Plain spoken English, short sentences, numbers written so a voice can read them.
2. scripts/{{ID}}-{{SLUG}}.images.json: key -> 3 or 4 Wikimedia Commons search queries. Ask for period interiors, people at work, machines and patent drawings, not building exteriors.
3. scripts/{{ID}}-{{SLUG}}-check.md: every date, name, number and superlative in the script (including the title) as a table row with status VERIFIED, SOFTENED or REMOVED and the source URL. Use web search and fetch the pages. If a claim cannot be confirmed from a fetched source, rewrite or remove the sentence in the script. Never leave the word UNVERIFIED in a table row unless the claim is still in the script and unconfirmed; that blocks the upload on purpose.

Series: check topics.json. If the entry for {{ID}} has a "series" key, this episode is one part of that series in config/series.json (the "episodes" list is the watch order). Then also:
   - Keep the title standalone and hook-first; the pipeline adds " | <tag> N/M" itself, so do not put part numbers in the title.
   - Right after the cold open (the first 40 words stay the hook), give a 2 to 3 sentence bridge from the previous part's material: what it could not do, which is exactly why this story matters. Read the previous part's script if it exists. A new viewer must not need the previous part to follow.
   - The last 60 to 90 words: first the comment question as usual, then a one or two sentence tease of the next part's material (the limit this episode's material hits next), then the subscribe line. The last part of a series instead closes the whole arc in two sentences.
   - Never repeat the previous part's skeleton, cold open type or title pattern; each part must feel like its own story.

Audience and search (Studio data, 2026-12-03; read docs/audience.md and docs/studio-analytics.md):
   - The viewers are mostly men over 65, many of them retired machinists and engineers. Write for them: calm, clear narration, no hype words, no slang, no "guys". Do not explain basics they know (what a lathe or a carbide insert is); give the shop-floor detail they would recognise (speeds, feeds, materials, how a tool actually failed).
   - Search brings almost nothing yet (1%). The summary's first sentence must contain the plain phrase people search for (for example "history of high-speed steel", "who invented tungsten carbide", "how CBN inserts are made"), and tags must include 5 to 8 such phrases, not single words.

Do not touch any other file. Do not loosen anything to pass the quality gate.

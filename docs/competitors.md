# Competitor study: industrial history channels (2026-12-04)

Measured, not guessed: transcripts read from YouTube's transcript panel, cut rate measured by sampling the video every 0.5 s in the browser and counting frame jumps, audio level measured with the Web Audio API, channel lists read from the Videos tab.

## The channels

| Channel | Subs | Videos | Upload rate | Median views | Top video | Length |
|---|---|---|---|---|---|---|
| Mr Ambitious (@MrAmbitiousYT) | 7.2K | 114 in ~3 months | about 1 a day | ~4K | Body Men 325K, Machinists 305K, Electricians 165K, Before CNC 151K | 25 to 27 min |
| Construction Legends | 72.5K | 170 in ~7 months | about 1 a day | ~33K | World Trade Center machines 1M, Diesel Engine 484K | 33 to 38 min |
| Dustrialize | 7.8K | 48 in ~4 months | about 3 a week | ~21K | Bessemer Converter 368K, Shot Tower 259K | 25 to 28 min |
| Retro Mechanics | 16 | 7 in 2 weeks | | ~400 | 2.2K | 50 to 57 min (too long, not working) |
| Lost Tool Archive (us) | 8 | 4 long | Mon/Wed/Fri | ~100 | Stellite 176 | 18 to 19 min |

All three winners are AI-assisted and carry YouTube's "altered or synthetic content" label. None of the top 20 comments under the Machinists video mention AI, the voice or errors. The label does not stop a video from reaching 300K+.

## Side by side: one breakout video vs ours

| | Machinists (Mr Ambitious) | Diesel (Construction Legends) | Stellite (us) |
|---|---|---|---|
| Narration pace | ~169 wpm (4,336 words / 25.7 min) | ~153 wpm | ~131 wpm (2,573 words / 19.6 min, Kokoro speed 0.92) |
| Visual changes, first 2 min | 27 (one every 4.4 s) | 39 (one every 3.1 s) | 14 (first change at 19 s) |
| Motion inside a shot (mean frame change per 0.5 s) | 24 (real movement) | 11 | 13 (slow zoom on stills) |
| Picture source | photoreal AI video clips: people at work, faces, sweat, sparks | real archive film (British Pathé) with colour grade, grain and frame overlays | archive stills with blurred pillarbox, cartoon illustrations |
| Music under voice | almost none (pauses fall to about -54 dB) | bed about 12 dB under voice | bed about 15 dB under voice |
| Multi-language | 21 audio/caption languages (YouTube auto-dubbing, most likely) | 1 | 1 (+ our own es/fr/pt dubs) |
| End | "the video on screen right now goes deeper... Click it." | | comment question + subscribe |

Music is not the difference. Picture motion, cut rate, pace and the hook are.

## Hooks that worked (first 30 seconds)

- Machinists: "In 1769, a Scottish inventor named James Watt filed a patent for a steam engine that could change the world... There was just one problem. Nobody on the planet could actually build the thing." Named person, year, impossible problem, then the unexpected hero (a cannon maker).
- Diesel: "It is the early 1890s in a laboratory in Berlin and Rudolf Diesel is bent over a high-pressure engine when it explodes... 20 years later, it kills him. This is the story of the machine that killed its inventor. Think about that name for a moment. Diesel. You have said it a thousand times at a fuel pump."
- Ours (Stellite): "At the start of the twentieth century, every machine shop in the world had the same problem." Abstract, no person, no year, no danger in the first sentence.

Formula: named person + year + place, in the action -> impossible problem or danger -> time-jump twist -> "This is the story of..." -> bridge to the viewer's own life or trade.

## Titles and topics that broke out

- Trade history wins: "The History of <trade>, The Trade That <human twist>": Body Men (filled dents with molten lead) 325K, Machinists 305K, Electricians (killed its own) 165K, Welders 104K. The audience is the trade itself: the top comments are "I was a machinist for 40 years", "27-year journeyman tool and die maker".
- "Before X: How Did <workers> Actually <task>?": Before CNC 151K.
- Product history: WD-40 52K, Marvel Mystery Oil 103K.
- "The Machine That <stake>": Diesel 484K, Machines That Built the WTC 1M.
- Material or alloy names alone (our current core) are not in any top list.

Their titles use an em dash between search phrase and twist. We keep the search phrase first but use a colon or comma (channel rule: no dashes).

## Thumbnails

All three winners use one template per channel, which makes the channel recognisable in the sidebar. Mr Ambitious and Construction Legends / Dustrialize: monochrome sepia, photoreal scene of a worker with hands on a machine, title top right in two tiers: small italic serif "History of" above a big bold condensed serif word ("SEA FOAM", "STEEL", "Diesel Engine"). Two or three words, no faces staring at the camera, no arrows, no colour.
Ours: colourful cartoon characters with yellow/white sans text. Off-genre for this sidebar. Passed to the thumbnail A/B thread as a variant to test.

## Ranked changes for Lost Tool Archive

1. Picture motion and cut rate. APPLIED: shots every 3 to 5 s, 2 to 3.5 s in the first 30 s, renderer reframes long shots (pipeline/shots.py, verify.py, prompts/shots-gen.md). NEXT: real moving footage. US government WWII machine-shop training films and Prelinger industrial films on archive.org are public domain and show exactly our subject; a few image-to-video hero shots per episode on top.
2. Hook formula. APPLIED in prompts/script-gen.md.
3. Topic and title angle: the trade and its people. APPLIED: "The History of <trade>: ..." added to the title patterns, five radar topics (062 to 066: Sheffield grinders, file cutters, Before Carbide, cutting oil, drill sharpening) in proven formats.
4. Thumbnail template: sepia photoreal + two-tier serif title. Owned by the thumbnail A/B thread.
5. Pace and length: Kokoro speed 0.92 -> 1.0 (about 143 wpm), 2,900 to 3,300 words (about 22 min). APPLIED (prompts/script-gen.md, pipeline/tts.py default). The voice thread may change the voice; keep the pace target at 140 to 160 wpm.
6. YouTube auto-dubbing: Mr Ambitious serves 21 languages. One Studio setting (Settings > Upload defaults > Advanced > Allow automatic dubbing) if available on the channel. Free.
7. Spoken end-screen pointer in the last line. APPLIED in prompts/script-gen.md.
8. Cadence: winners post daily. Do not raise ours until 1 to 5 hold quality; volume with weak packaging only multiplies 100-view videos.

# Competitor study 2: Inked Engineering (2026-12-14)

Read in the browser on 2026-12-14: channel tabs, watch pages, descriptions and transcripts. A new channel in our exact niche (@InkedEngineering, "calm films about how people solved impossible problems before modern machines"): 3.4K subscribers, 6 long videos and 9 Shorts in about two weeks, AI voice, AI engravings plus mechanisms drawn in code.

| Views | Age | Length | Title |
|---|---|---|---|
| 576K | 2 weeks | 13:32 | To Cut an Accurate Screw, You Need an Accurate Screw. So How? |
| 320K | 19 hours | 12:42 | Why Does Squeezing a Solid Steel Bar Make a Hole in the Middle? |
| 172K | 2 weeks | 12:20 | How Did They Dig the Brooklyn Bridge's Foundations Without Drowning? |
| 127K | 7 days | 13:56 | To Cut an Accurate Gear, You Need an Accurate Gear. So How? |
| 64K | 3 days | 12:50 | Why Did James Watt's Steam Engine Wait 11 Years for a Hole? |
| 7.1K | 10 days | 12:09 | How a Box of Steel Blocks Settled the Length of the Inch |

Shorts: best 3.1K, most under 1K. Their growth is long-form browse and suggested traffic, not Shorts.

What they do that we did not:
1. The product is a mechanism, not a biography. Each film answers one physical riddle and draws the machine working (patent figure, arrows, forces). People and dates carry the riddle.
2. Titles are riddles the viewer cannot answer. The one statement title without a riddle (the inch blocks) has 1 to 2 percent of the views of the others.
3. Hook: the phenomenon first, no name, no year ("Squeeze a solid bar of red-hot steel... it opens up in the middle. It sounds impossible. It wasn't."), the brothers and 1885 only at about 20 s, then a list in concrete nouns of what the film will show. The last line repeats the first sentence and answers it.
4. Length 12 to 14 min, about 2,000 words at about 155 wpm, sentences about 13 words.
5. Chapters are questions ("Why not drill through solid steel?", "Why does the middle open?"); the description lists primary sources (patents, Rowland 1882, Holtzapffel, Nasmyth).
6. Thumbnails: light cream or sepia, 2 to 4 big words with one accent-coloured word, same template on every video. They rotate Test & Compare variants: the screw video showed a plain diagram and later a photoreal scene, so the diagram is a variant, not a proven winner.
7. Captions uploaded in about 38 languages.
8. A long video every 2 to 3 days, not daily.

Their topics overlap our queue (053 Watt boring, 067 screw thread, 068 gear cutting, 070 Johansson blocks, 052 and 105 Maudslay, 021 Whitworth): those are on hold in topics.json.

Applied (PR, 2026-12-14): riddle title rule, phenomenon-first hook, question chapters and a closing that answers the opening line, 1,900 to 2,300 words, light thumbnail template with a public-domain patent drawing as variant 3 (pipeline/thumb_photo.py, no Cloudflare neurons), a "precision" category at 40 percent of the queue with riddle working titles (pipeline/next.py, topics.json). Not applied: cadence (Murat's call), uploaded multi-language captions.

## Inked Engineering teardown (2026-12-18)
"You Can't Clamp a Ball. So How Did They Make It Perfectly Round?" 13:27, 680K views in one day, ~6.3K subscribers. Murat: what makes it watchable is the diagram-by-diagram analysis of how the machine works. Numbers: 2,262 words (168 wpm) vs 081 at 1,955 (143 wpm); one hard cut between 0:27 and 4:00 vs 081 at 215 shots, 3.85 s average; mechanism diagrams almost absent in 081. Rules taken over: prompts/script-gen.md (explainer bullet), prompts/shots-gen.md (rules 9 and 10, long hold is an A/B). Full notes: project files rakip-analizi/inked-ball/analiz.md.

## 2026-12-30: Studio Research, Ask Studio and two breakout channels

Studio Research, "outliers in your niche" (subs, views, multiple): Trestle "How Vending Machines Caught Fake Coins Without Electricity" (8.4K, 453K, 21x), Full Chrome "Why the Navy's PT Boats Needed a Luxury Carmaker's V12s" (5.7K, 584K, 59x).
- [Trestle](https://www.youtube.com/@TrestleEngineering/videos): 3D cutaways, about 10 min, several videos at 150K to 500K. One familiar object per film. Thumbnail: that object filling the frame, bright, one or two labels on the mechanism. [Vending machine opening](https://youtu.be/tFHfRLxHoWA): "Drop a real 5-cent nickel and a solid copper disc into a 1950s vending machine", the answer mechanism at 0:13, no year, no roadmap; the object stays on screen.
- [Full Chrome](https://youtu.be/1fgR5CADbPA): real moving archive footage from second 1, a famous name (Packard), the question at 0:30.
- Ours: small, dark or unrecognisable object on a paper panel, long CTR 1.75 to 3.75 percent (docs/reach.md). Ask Studio: 115 lost 99 to 46 percent by 0:23 on a list of terms; 4Aaql9Gb_NA lost half by 0:22 on weights and measures. Its advice: a concrete known subject in the title, one focal object on the cover, fewer numbers and dates in the first 60 s.
- Audience (28 days): 99.5 percent men, 25 percent over 65, TV 66 percent of watch time.

Changed: full-frame bright first cover for new videos, form (d) title and familiar-object rule, topic queue pins 116, 086, 117, 102, 118, 106.

### Channels Murat sent (30 Dec)

| channel | opened | videos | what |
|---|---|---|---|
| Factory Riddles | 28 Dec | 1 | 104K views in 11 h, 202 subs, youtu.be/C3_nCUNPE-U |
| Sepia Engeneering | 7 Dec | 3 | needle video 4.8M, youtu.be/OGVoVYqNNYE |
| Copperplate Engineering | 26 Dec | 3 | belt video 407K at 1.1K subs, youtu.be/_N9wAFxYOQQ |
| Story Grain | 30 Nov | 18 | 4.9M views, 3.9M of them one Chernobyl video; real photos |
| The Universe Disagrees | - | 57 | one 1M video, most others under 3K |

The first three: painted workshop cover with a huge object, two surprised workers and a 3 to 5 word question on top;
"<impossible fact>. So why/how?" titles (ours already); first 30 s an animated cutaway of the object on cream paper,
question at 8 to 20 s, no name or year before about 45 s. Our 055 (same subject as Factory Riddles): cover does not
show the hole, no diagram scene at all. Changed: live cover = painted scene with headline, opening cutaway rule.

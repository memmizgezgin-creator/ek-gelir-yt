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

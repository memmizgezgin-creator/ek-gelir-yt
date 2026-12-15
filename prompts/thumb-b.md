Pick archive photos for the YouTube thumbnail of episode {{ID}} of a documentary channel about the untold history of inventions, engineering and technology.

Read the episode script scripts/{{ID}}-*.md (title, thumb_text, thumb_text_2, thumb_text_3) and look at every contact sheet image in out/{{ID}}/thumb-candidates/ (sheet-*.jpg; each tile has a yellow number). out/{{ID}}/thumb-candidates/index.json maps numbers to files.

The thumbnail is shown at phone size, about 160 pixels wide. The words sit on the left 45 percent; the photo shows on the right. A good photo:
- shows ONE clear subject, big in the frame: the machine, device or part the title asks about (a single machine, a mechanism, a tool, a bar of glowing steel, a patent drawing). A viewer who has never been in a workshop must see in one glance what it is. Second best: one person clearly working a machine.
- is sharp with strong contrast, so it still reads in sepia at thumbnail size.
- is directly about the story in the title, not a building, a street, a crowd, a document page or a busy factory hall.

Write out/{{ID}}/thumb-b.json: a JSON list of the 3 best different photos, best first:
[{"photo": <tile number>, "focus": [x, y], "text": "LINE ONE|LINE TWO", "why": "one short line"}]
- focus: where the subject sits in that photo, as fractions of width and height (0 to 1), so the crop keeps it.
- text: 2 to 4 punchy words split with |, true to the episode and asking the same question as the title. You may reuse thumb_text, thumb_text_2 or thumb_text_3.
If fewer than 3 photos are good, list only the good ones. Do not touch any other file.

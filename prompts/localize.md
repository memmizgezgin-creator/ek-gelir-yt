Translate the YouTube title and summary of episode {{ID}} of Lost Tool Archive (English documentary channel about the untold history of inventions, engineering and technology) for viewers who watch YouTube's automatic dub in their own language.

Read the front matter of the script file for episode {{ID}} in scripts/ (title and summary).

Write out/{{ID}}/localizations.json as:
{"es": {"title": "...", "summary": "..."}, "pt": {...}, ...}
for these languages: es, pt, fr, de, it, nl, pl, ru, ja, ko, hi, id, ar.

Rules:
- Natural, click-worthy titles a native speaker would search for, not word for word. Keep the consequence-first idea. Max 95 characters.
- Keep names and alloy names (Stellite, Mushet, Widia) as they are; use the standard everyday local term for technical words (high-speed steel, carbide, lathe), the one a general viewer would search for.
- Summary: 1 to 3 sentences, same facts as the English summary, nothing added.
- No em dashes.

Write only that file.

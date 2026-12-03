# Series

Config: config/series.json (episodes = topic ids in watch order; never reorder published parts, only append).

- next.py: series parts are produced first, in watch order.
- prompts/script-gen.md: bridge from the previous part after the cold open, next-part tease at the end; title stays standalone.
- upload.py / set_title.py: title gets " | <tag> N/M" when it fits in 100 chars; description gets the series block (part N of M, previous/next published part, playlist).
- localize.py: localized titles get " (N/M)".
- shorts.py: Short description says "Part N of M of <series>" with the playlist link.
- series.py sync (after every upload in produce.yml, and weekly in series.yml): creates the public series playlist once, orders published parts, refreshes titles/descriptions (and localized ones) so part N links to part N+1 as soon as it is live, appends a "next part is live" line to our first comment.
- End screens: the nightly Studio task points each part to the next published part.
- After YPP: Studio > Content > Playlists > Add show features > Serial (YPP only, no API).

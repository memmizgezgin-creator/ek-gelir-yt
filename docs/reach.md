# Reach: thumbnail CTR and retention, 2026-12-14

From the YouTube Reporting API (impressions, CTR) and Analytics API (retention, traffic sources). CTR is clicks / thumbnail impressions, weighted over the window. Data lags about 2 days.

No reach reports yet. The reporting job exists; YouTube delivers the first days within about 2 days.

## Studio insight 2026-12-14

Source: Ask Studio answers in YouTube Studio (Murat asked, 2026-12-14), data 2026-11-27 to 2026-12-13 (17 days, early sample).

CTR
- Channel CTR 2.01% on 15,143 impressions; long videos 2.01% on 14,484 impressions, 1,415 views.
- Suggested is 72.06% of impressions at 1.23% CTR (10,437 impressions). Browse (Home, Subscriptions) is 24.47% at 3.78% CTR (3,544 impressions, 786 views). The low average is mostly where the impressions come from.
- Most impressions, lowest CTR: 002 "He Invented Self-Hardening Steel and Kept the Recipe Secret", 4,663 impressions, 1.42%. Best CTR: 001 "The Alloy That Cuts Steel While Glowing Red Hot", 2.94% on 2,414 impressions.
- Ask Studio advice: titles with a concrete picture and action ("Glowing Red Hot", "Cuts Steel"), not "He ..." plus an abstract secret. Thumbnails built for the small Suggested slot: one high-contrast subject, 2 to 4 words that add curiosity and do not repeat the title.

Shorts to long video
- Shorts are 83.15% of views (6,966), long 16.89% (1,415). Shorts feed plus related Shorts sent 3 views to long videos.
- Ask Studio reasons: swipe feed versus 18 to 20 minute videos; Shorts tell the complete story in 45 to 55 s, so there is no reason to click.
- Ask Studio advice: Related video on every Short (done daily by the Studio task since 2026-12-14), end Shorts on an open loop at the turning point and point to the Related video, the Short's hook must promise the same mystery the long video pays off.

What changed from this
- prompts/shorts-pick.md and pipeline/shorts.py: Shorts end on an open question before the payoff (answer_at must lie after the run), the end card shows that question with "THE ANSWER IS IN THE FULL VIDEO" and "tap the linked video on this Short", pinned comment "The answer is in the full story".
- Long video length already moved to 13 to 16 minutes (PR 59), titles to the riddle rule (PR 59), which matches the CTR advice.
- Open: new title for 002 (Murat decides), thumbnail test on 002 runs since 2026-12-13.
- 002 title changed 2026-12-15 (Murat): "How Did a Steel Bar Harden Itself Without Water or Oil?" (was "He Invented Self-Hardening Steel and Kept the Recipe Secret", 1.42% CTR). Localized titles updated too. Compare CTR from 2026-12-17 on.

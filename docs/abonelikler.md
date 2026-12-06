# Subscriptions and paid services

Rule: no paid service beyond the Claude Max subscription. Remaining prepaid credits may be used (no auto top-up, no new plans). Thumbnails are the only place credit is spent, because they decide the click. Every service that costs or could cost money is listed here.

| Service | Used for | Cost to this project | Status |
|---|---|---|---|
| Claude Max (existing) | Script writing and fact check in GitHub Actions via `CLAUDE_CODE_OAUTH_TOKEN` | Included in Max | Active once the token secret is set |
| GitHub (existing account) | Public repo, Actions runs, issues as failure alerts | Free: Actions minutes are unlimited on public repos | Production |
| Hetzner server (existing) | Not used: IPv6-only, cannot reach github.com; IPv4 would cost about 0.50 EUR/month | 0 | Off |
| Kokoro TTS | Narration fallback | Free, open source (Apache-2.0), runs on the Actions runner | Fallback only |
| DeepInfra Chatterbox TTS | Narration (default since 2026-12-04) | Pay per character, about 0.02-0.05 USD per episode, paid from the existing DeepInfra balance, no auto top-up. Voice = our own synthetic male reference (voice_id ajzg7ev6da8zgmz2ckd8) | Active |
| Wikimedia Commons API | Images with license records | Free | Active |
| YouTube Data API v3 | Upload, thumbnail, captions | Free quota (10,000 units a day, one upload is about 1,600 + 50 + 400) | Needs one-time OAuth |
| Google Cloud project | Only to hold the OAuth client for YouTube | Free. No billing account needed for the YouTube Data API | Needs creation |
| Google Cloud TTS | Not used | Not used. Kokoro replaced it, so the 300 USD trial credit stays untouched | Off |
| DeepInfra (9.52 USD prepaid, no auto top-up) | FLUX-1-dev: in-video illustrations (max 82 per episode) and 3 thumbnail variants | About 0.009 USD per image, about 0.5 to 0.8 USD per episode, so roughly 10 more episodes from the balance. Every call is logged in out/<id>/costs.json | Needs DEEPINFRA_API_KEY secret |
| fal.ai (4.83 USD left, prepaid) | Thumbnail fallback if DeepInfra fails | About 0.025 USD per image | Optional FAL_KEY secret |
| RunPod (prepaid credit, auto-reload OFF; account set up by Murat 2026-12-04) | GPU pods for AI image-to-video (LTX-Video), created and deleted per run by tools/motion/runpod_run.py | A40 about 0.59 USD/h; about 0.3-0.5 USD for the 10-scene test, about 1-2 USD per full episode (estimate). Hard cap 20 USD/month in code (docs/runpod-spend.json ledger) plus the prepaid balance; pods self-delete after 60 min | Key: RUNPOD_API_KEY GitHub Actions secret in ek-gelir-yt (Bitwarden login failed 2026-12-04; move to Bitwarden later) |
| Cloudflare Workers Paid (5 USD/month, existing) | Not used by this project (it runs the CuttingToolsAI workers) | Not charged to this project | n/a |
| Anthropic Console API credit | Not used | Removed from the plan: Console credit is separate pay-as-you-go API billing, not part of Max | Off |

Auto top-up and paid plans: none enabled anywhere. Do not enable.

## Müzik
Kevin MacLeod (incompetech.com) parçaları, CC BY 4.0, ücretsiz. Kredi satırı her video açıklamasına otomatik eklenir. Liste: music/tracks.json.

# Sources

Every video in this folder is made up. The channels, people, products, models, benchmarks and sponsors in them do not exist, and any resemblance to a real video is an accident. The captions and SponsorBlock files have the same shape as real ones: WebVTT captions as yt-dlp saves them, and SponsorBlock segments as its `skipSegments` API returns them.

`generate.py` builds them from the scripts in `scripts/` with a fixed seed, so `python3 corpus/generate.py` always writes the same files. `planted.json` lists what was planted on purpose in each video: every claim with its label, every exact string, every stretch where something is only on screen, and the seconds SponsorBlock marks. Tests can check a digest against it.

| Video | Captions | SponsorBlock |
| --- | --- | --- |
| I tested every AI coding agent so you don't have to | `i-tested-every-ai-coding-agent.en.vtt` | `i-tested-every-ai-coding-agent.sponsorblock.json` |
| Atlas 5 just dropped and it changes EVERYTHING | `atlas-5-changes-everything.en.vtt` | `atlas-5-changes-everything.sponsorblock.json` |
| Give your coding agent a test runner it can't argue with | `test-runner-your-agent-cannot-argue-with.en.vtt` | `test-runner-your-agent-cannot-argue-with.sponsorblock.json` |
| Agents in production: what actually broke (ep. 112) | `agents-in-production-ep-112.en.vtt` | none: nobody has submitted segments, and SponsorBlock answers 404 |
| Why AI benchmark scores lie (and which ones don't) | `why-benchmark-scores-lie.en.vtt` | `why-benchmark-scores-lie.sponsorblock.json` |

Put videos you download yourself in `data/`, which git ignores. If you fork this repository and keep real downloads in it, make the fork private: captions are someone else's words, and a public fork republishes them.

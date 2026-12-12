# 0002: Chaff comes from SponsorBlock only, and is cut before anything reads the captions

## Choice

- Chaff is what SponsorBlock segments mark. watchworthy does not guess chaff from the captions.
- The chaff ratio is the share of the runtime that SponsorBlock segments cover. If SponsorBlock has no segments for the video (for example, it answers 404), the digest shows the chaff ratio as **unknown**, never 0%.
- SponsorBlock segments are cut out of the captions first. Every later step reads the cut captions, so a sponsor read can never become a claim, an exact string or part of the TL;DR.

## Rejected

- **Having the model detect sponsor reads, intros and filler in the captions.** It would cover every video, but the chaff ratio would become a guess shown as a measurement.
- **Showing 0% when there is no data.** That states the video has no chaff, which nobody knows.
- **Labelling sponsor reads as claims instead of cutting them.** The reader would still have to wade through them, and sponsor copy would sit beside real content.

## Why it is hard to undo

The order of the steps (cut first, then read) decides what every later step can see. Tests against `corpus/planted.json` depend on it: its `sponsorblock_seconds` gives the expected chaff.

## Known gap

A video with no SponsorBlock segments keeps its chaff in the captions. Ep. 112 in the corpus is one, and its sponsor read for Tollgate is planted as a claim labelled Promotional.

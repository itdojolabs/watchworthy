# 0006: Intake is local files, one video per run

## Choice

- The command is `watchworthy digest <captions file>`. The captions file is WebVTT as yt-dlp saves it, named `<name>.en.vtt`.
- watchworthy finds the SponsorBlock file beside it by name, `<name>.sponsorblock.json`, the way `corpus/` names them. If there is no such file, the chaff ratio is unknown (0002).
- One video per run.
- Intake uses no network: watchworthy does not fetch captions, SponsorBlock segments or anything from a link. The model call still goes over the network; it is the only thing that does.

## Rejected

- **Taking a link and fetching the captions and SponsorBlock segments** ("Fetching the captions myself" in the backlog). This is real pain, but it adds network failures, rate limits and yt-dlp to the first version, and makes tests depend on the internet. It waits.
- **Passing the SponsorBlock file as a second argument.** Finding it by name matches `corpus/`, and there is one less thing to get wrong.
- **A playlist or many files per run** ("A whole playlist at once"). It waits.
- **No network at all, including for the model.** That would rule out a hosted model.

## Why it is hard to undo

The command line and the naming convention are what users and scripts type. Tests run offline against `corpus/` because intake reads files only.

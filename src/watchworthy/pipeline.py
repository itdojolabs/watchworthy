"""Putting the parts together: captions in, digest out."""

from watchworthy import captions, sponsorblock
from watchworthy.digest import Digest, build_digest


def make_digest(captions_path, adapter) -> Digest:
    name = captions.video_name(captions_path)
    cues = captions.parse_vtt(captions_path)
    sb = sponsorblock.load_sponsorblock(captions_path)
    cut_cues = sponsorblock.cut(cues, sb)
    response = adapter.run(name, captions.captions_text(cut_cues))
    return build_digest(name, response, cut_cues, sponsorblock.chaff_ratio(sb))

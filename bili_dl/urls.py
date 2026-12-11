"""Helpers for parsing Bilibili URLs and part selections."""
from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

BV_RE = re.compile(r"(BV[0-9A-Za-z]{10})")


def parse_bilibili_url(url: str) -> tuple[str, int | None]:
    """Return (BV id, part number or None) from any Bilibili video URL.

    Works with links like
    https://www.bilibili.com/zh-Hans/video/BV1CYqMBpEFg/?p=2&spm_id_from=...
    or a bare BV id.
    """
    m = BV_RE.search(url)
    if not m:
        raise ValueError(f"No BV id found in: {url}")
    bvid = m.group(1)
    part = None
    qs = parse_qs(urlparse(url).query)
    if "p" in qs:
        try:
            part = int(qs["p"][0])
        except ValueError:
            part = None
    return bvid, part


def canonical_url(bvid: str) -> str:
    """Clean video URL without tracking params or language prefix."""
    return f"https://www.bilibili.com/video/{bvid}/"


def normalize_parts(spec: str) -> str:
    """Validate a part spec like '2', '1,3', '2-5', '1,4-6' and return it tidy.

    The result is passed to yt-dlp's playlist_items option.
    """
    spec = spec.replace(" ", "")
    if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", spec):
        raise ValueError(f"Bad part spec '{spec}'. Use e.g. 2  or  1,3  or  2-5")
    for chunk in spec.split(","):
        if "-" in chunk:
            a, b = map(int, chunk.split("-"))
            if a < 1 or b < a:
                raise ValueError(f"Bad range '{chunk}'")
        elif int(chunk) < 1:
            raise ValueError("Parts start at 1")
    return spec

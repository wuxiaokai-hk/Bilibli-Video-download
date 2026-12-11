"""Command-line entry point:  bili-dl <url> [options]"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from .downloader import QUALITY_FORMATS, Options, download, list_parts
from .urls import canonical_url, normalize_parts, parse_bilibili_url


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="bili-dl",
        description="Download Bilibili videos (single parts or whole series) with yt-dlp.",
    )
    p.add_argument("url", help="Bilibili video URL or BV id")
    sel = p.add_mutually_exclusive_group()
    sel.add_argument("-p", "--parts", help="Parts to get, e.g. 2  or  1,3  or  2-5")
    sel.add_argument("-a", "--all", action="store_true",
                     help="Download every part (ignores ?p= in the URL)")
    p.add_argument("-l", "--list", action="store_true", help="List parts and exit")
    p.add_argument("-q", "--quality", choices=list(QUALITY_FORMATS), default="1080",
                   help="Max resolution, or 'audio' for audio only (default 1080)")
    p.add_argument("-b", "--browser",
                   help="Read login cookies from this browser (chrome, safari, firefox, edge). "
                        "Needed for 1080p and AI subtitles.")
    p.add_argument("--cookies", type=Path, help="Path to a cookies.txt file instead of --browser")
    p.add_argument("-o", "--out", type=Path, default=Path("downloads"),
                   help="Output folder (default ./downloads)")
    p.add_argument("--subs", action="store_true", help="Also save subtitles")
    p.add_argument("--subs-only", action="store_true", help="Save subtitles only, no video")
    p.add_argument("--dry-run", action="store_true", help="Show what would happen, download nothing")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        bvid, url_part = parse_bilibili_url(args.url)
        if args.all:
            parts = None
        elif args.parts:
            parts = normalize_parts(args.parts)
        else:
            parts = str(url_part) if url_part else None
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    if not args.subs_only and args.quality != "audio" and shutil.which("ffmpeg") is None:
        print("Warning: ffmpeg not found. Bilibili sends video and audio separately, "
              "so without ffmpeg they can't be merged. Install it: brew install ffmpeg",
              file=sys.stderr)

    opts = Options(
        out_dir=args.out, parts=parts, quality=args.quality, browser=args.browser,
        cookies_file=args.cookies, subs=args.subs, subs_only=args.subs_only,
        dry_run=args.dry_run,
    )
    url = canonical_url(bvid)

    if args.list:
        for n, title in list_parts(url, opts):
            print(f"P{n:>3}  {title}")
        return 0

    what = f"part(s) {parts}" if parts else "all parts"
    print(f"{bvid}: downloading {what} at '{args.quality}' into {args.out.expanduser()}/")
    if not (args.browser or args.cookies) and args.quality in ("best", "1080"):
        print("Tip: not logged in, so Bilibili will cap quality (~480p). "
              "Add  -b chrome  for 1080p.")
    return download(url, opts)


if __name__ == "__main__":
    sys.exit(main())

"""Thin wrapper around the yt-dlp Python API for Bilibili."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yt_dlp

QUALITY_FORMATS = {
    "best": "bv*+ba/b",
    "1080": "bv*[height<=1080]+ba/b[height<=1080]/b",
    "720": "bv*[height<=720]+ba/b[height<=720]/b",
    "480": "bv*[height<=480]+ba/b[height<=480]/b",
    "audio": "ba/b",
}


@dataclass
class Options:
    out_dir: Path = Path("downloads")
    parts: str | None = None          # e.g. "2" or "1-5"; None = everything
    quality: str = "1080"
    browser: str | None = None        # "chrome", "safari", "firefox", "edge" ...
    cookies_file: Path | None = None  # Netscape cookies.txt alternative
    subs: bool = False                # also save subtitles
    subs_only: bool = False           # only save subtitles, no video
    dry_run: bool = False


def build_ydl_opts(o: Options) -> dict:
    out_dir = Path(o.out_dir).expanduser()
    opts: dict = {
        # downloads/<series title>/<part title> [BVid].mp4
        "outtmpl": str(out_dir / "%(playlist_title,title)s" / "%(title)s [%(id)s].%(ext)s"),
        "format": QUALITY_FORMATS[o.quality],
        "merge_output_format": "mp4",
        # remember finished parts so re-runs skip them
        "download_archive": str(out_dir / ".downloaded.txt"),
        "retries": 10,
        "fragment_retries": 10,
        "concurrent_fragment_downloads": 4,
        "noplaylist": False,
        "ignoreerrors": "only_download",
        "windowsfilenames": True,
        # Prefer H.264 (avc) over AV1/HEVC: Bilibili's AV1 streams often 403 on
        # download, and H.264 plays in QuickTime on every Mac.
        "format_sort": ["vcodec:h264", "res", "acodec:aac"],
        # Bilibili's CDN answers 403 without a Referer ...
        "http_headers": {"Referer": "https://www.bilibili.com/"},
        # ... and HTTP 567 to any request without a Range header. Downloading in
        # chunks makes yt-dlp send "Range: bytes=start-end" on every request.
        "http_chunk_size": 10 * 1024 * 1024,
    }
    if o.quality == "audio":
        opts["merge_output_format"] = None
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}
        ]
    if o.parts:
        opts["playlist_items"] = o.parts
    if o.browser:
        opts["cookiesfrombrowser"] = (o.browser,)
    if o.cookies_file:
        opts["cookiefile"] = str(Path(o.cookies_file).expanduser())
    if o.subs or o.subs_only:
        opts.update(
            writesubtitles=True,
            writeautomaticsub=True,
            subtitleslangs=["all", "-danmaku"],  # skip the bullet-comment track
            subtitlesformat="srt/best",
        )
    if o.subs_only:
        opts["skip_download"] = True
        opts.pop("download_archive", None)
    if o.dry_run:
        opts["simulate"] = True
        opts.pop("download_archive", None)
    return opts


def list_parts(url: str, o: Options) -> list[tuple[int, str]]:
    """Return [(part number, title), ...] without downloading anything."""
    opts = build_ydl_opts(o)
    opts.update(quiet=True, extract_flat="in_playlist", skip_download=True)
    opts.pop("playlist_items", None)
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    entries = info.get("entries")
    if not entries:
        return [(1, info.get("title", "?"))]
    return [(i, (e or {}).get("title", "?")) for i, e in enumerate(entries, 1)]


def download(url: str, o: Options) -> int:
    """Download; returns yt-dlp's exit code (0 = success)."""
    Path(o.out_dir).expanduser().mkdir(parents=True, exist_ok=True)
    with yt_dlp.YoutubeDL(build_ydl_opts(o)) as ydl:
        return ydl.download([url])

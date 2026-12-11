from pathlib import Path

import pytest

from bili_dl.cli import build_parser
from bili_dl.downloader import Options, build_ydl_opts
from bili_dl.urls import canonical_url, normalize_parts, parse_bilibili_url

URL = ("https://www.bilibili.com/zh-Hans/video/BV1CYqMBpEFg/"
       "?p=2&spm_id_from=333.788.videopod.episodes")


def test_parse_url_with_part():
    assert parse_bilibili_url(URL) == ("BV1CYqMBpEFg", 2)


def test_parse_bare_bvid():
    assert parse_bilibili_url("BV1CYqMBpEFg") == ("BV1CYqMBpEFg", None)


def test_parse_bad_url():
    with pytest.raises(ValueError):
        parse_bilibili_url("https://example.com/video")


def test_canonical():
    assert canonical_url("BV1CYqMBpEFg") == "https://www.bilibili.com/video/BV1CYqMBpEFg/"


@pytest.mark.parametrize("spec", ["2", "1,3", "2-5", "1, 4-6"])
def test_parts_ok(spec):
    assert normalize_parts(spec) == spec.replace(" ", "")


@pytest.mark.parametrize("spec", ["0", "5-2", "a", "1-", ""])
def test_parts_bad(spec):
    with pytest.raises(ValueError):
        normalize_parts(spec)


def test_opts_default():
    o = build_ydl_opts(Options(parts="2"))
    assert o["playlist_items"] == "2"
    assert "height<=1080" in o["format"]
    assert o["merge_output_format"] == "mp4"
    assert "cookiesfrombrowser" not in o
    # Bilibili CDN needs Referer + Range (chunked) requests
    assert o["http_headers"] == {"Referer": "https://www.bilibili.com/"}
    assert o["http_chunk_size"] > 0


def test_opts_browser_and_subs_only():
    o = build_ydl_opts(Options(browser="chrome", subs_only=True))
    assert o["cookiesfrombrowser"] == ("chrome",)
    assert o["skip_download"] is True
    assert o["writesubtitles"] is True


def test_cli_parses():
    a = build_parser().parse_args([URL, "-b", "chrome", "-q", "720", "-o", "~/Movies/bili"])
    assert a.browser == "chrome" and a.quality == "720" and a.out == Path("~/Movies/bili")

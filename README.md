# bili-dl

A small command-line tool for downloading Bilibili videos, either single parts (`?p=2`) or a whole multi-part series. It is built on [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Install (macOS)

```bash
# ffmpeg merges Bilibili's separate video and audio streams
brew install ffmpeg
git clone https://github.com/wuxiaokai-hk/bilibli-video-download
cd bilibli-video-download
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

## Use

```bash
# Part 2 only (taken from ?p=2 in the link), 1080p using your Chrome login
bili-dl "https://www.bilibili.com/zh-Hans/video/BV1CYqMBpEFg/?p=2" -b chrome

# See which parts the series has
bili-dl BV1CYqMBpEFg --list

# Whole series / a range of parts
bili-dl BV1CYqMBpEFg --all -b chrome
bili-dl BV1CYqMBpEFg -p 2-5 -b chrome

# Subtitles only (e.g. for notes); AI subtitles need login
bili-dl BV1CYqMBpEFg -p 2 --subs-only -b chrome

# Audio only, custom folder
bili-dl BV1CYqMBpEFg --all -q audio -o ~/Music/bili
```

| Option | Meaning |
|---|---|
| `-p 2` / `1,3` / `2-5` | which parts (default: the `?p=` in the URL, else all) |
| `-a, --all` | every part |
| `-l, --list` | list parts, download nothing |
| `-q best/1080/720/480/audio` | max quality (default 1080) |
| `-b chrome` | use the browser's Bilibili login (needed above ~480p) |
| `--cookies cookies.txt` | cookies file instead of `-b` |
| `-o DIR` | output folder (default `./downloads`) |
| `--subs` / `--subs-only` | also / only save subtitles |
| `--dry-run` | simulate |

Files are saved as `downloads/<series title>/<part title> [BVid].mp4`. Finished parts are recorded in `downloads/.downloaded.txt`, so re-running the command skips them and resumes the rest.

## Notes

- **Login:** `-b chrome` reads cookies from Chrome, and macOS will ask for Keychain access the first time. For Safari, give Terminal Full Disk Access. 4K and high-frame-rate formats also need a 大会员 (premium) account.
- **HTTP 403 / 567 errors:** Bilibili's video servers reject requests without a `Referer` (403) or without a `Range` header (567). The tool sends both: it downloads in 10 MB chunks. If errors return, run `pip install -U yt-dlp`.
- **If it breaks:** run `pip install -U yt-dlp`. Bilibili changes its site often.
- **Use responsibly:** this is for personal offline viewing. Don't re-upload or redistribute other creators' videos.

## Tests

```bash
pytest
```

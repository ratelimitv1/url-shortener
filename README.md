# URL Shortener

CLI tool to shorten URLs using free APIs. Supports multiple providers with automatic fallback, bulk mode from file, and local history tracking. Copies result to clipboard on Windows.

---

## Features

- Single URL or bulk shortening from file
- Multiple providers: TinyURL, is.gd, v.gd
- Automatic fallback if one provider fails
- Local history saved as JSON
- Auto-copies short URL to clipboard (Windows)
- Rate-limited bulk mode to avoid bans
- View past shortened URLs

---

## Requirements

- Python 3.8+
- requests
- colorama

---

## Installation

```bash
git clone https://github.com/yourusername/url-shortener.git
cd url-shortener
pip install -r requirements.txt
```

---

## Usage

```bash
python main.py
```

Interactive prompts:

```
  Modes:
  1 - Single URL
  2 - Bulk from file
  3 - View history

[?] Select mode:
[?] Provider (Default: tinyurl, options: tinyurl, is.gd, v.gd):
```

---

## Modes

### Mode 1 - Single URL

```
[?] Enter URL: https://github.com/ratelimitv1

12:04:31  COP  Short URL | https://tinyurl.com/abc123
12:04:31  INF  Provider | tinyurl
12:04:31  INF  Copied to clipboard
```

### Mode 2 - Bulk from file

Create `urls.txt` with one URL per line:

```
https://github.com
https://stackoverflow.com
https://python.org
```

```
12:04:31  INF  Loaded 3 URLs

12:04:32  COP  https://tinyurl.com/abc123 | https://github.com
12:04:33  COP  https://tinyurl.com/def456 | https://stackoverflow.com
12:04:34  COP  https://tinyurl.com/ghi789 | https://python.org

12:04:34  COP  Success | 3
12:04:34  DBG  Failed | 0
12:04:34  INF  History saved | history.json
```

### Mode 3 - View history

Shows last 20 shortened URLs from local history.

```
12:04:31  INF  History | 12 entries

12:04:31  COP  https://tinyurl.com/abc123  | https://github.com | 2026-05-19
```

---

## Providers

| Provider | Domain       | Rate Limit     |
|----------|--------------|----------------|
| tinyurl  | tinyurl.com  | Generous       |
| is.gd    | is.gd        | Moderate       |
| v.gd     | v.gd         | Moderate       |

If the selected provider fails, the tool automatically tries the others.

---

## File Structure

```
url-shortener/
  main.py            - Main script
  urls.txt           - Input URLs for bulk mode (create manually)
  history.json       - Local history (auto-created)
  requirements.txt   - Dependencies
  README.md          - This file
```

---

## License

MIT

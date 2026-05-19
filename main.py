"""
URL Shortener - Shorten URLs from the command line using free APIs.
Supports multiple providers with fallback.
"""

import os
import sys
import json
import time
import threading
from datetime import datetime
from pathlib import Path

try:
    import requests
except ImportError:
    print("Install requests: pip install requests")
    sys.exit(1)

from colorama import Fore, Style, init
init()

# ─────────────────────────────────────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────────────────────────────────────
HISTORY_FILE = "history.json"
PROVIDERS = {
    "tinyurl": {
        "url": "https://tinyurl.com/api-create.php",
        "method": "get",
        "params_key": "url",
    },
    "is.gd": {
        "url": "https://is.gd/create.php",
        "method": "get",
        "params": {"format": "simple"},
        "params_key": "url",
    },
    "v.gd": {
        "url": "https://v.gd/create.php",
        "method": "get",
        "params": {"format": "simple"},
        "params_key": "url",
    },
}

DEFAULT_PROVIDER = "tinyurl"

# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def get_timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")

def log(log_type: str, message: str):
    timestamp = get_timestamp()
    if log_type == "COP":
        tag = f"{Fore.GREEN}COP{Style.RESET_ALL}"
    elif log_type == "DBG":
        tag = f"{Fore.RED}DBG{Style.RESET_ALL}"
    elif log_type == "WAR":
        tag = f"{Fore.YELLOW}WAR{Style.RESET_ALL}"
    elif log_type == "INF":
        tag = f"{Fore.BLUE}INF{Style.RESET_ALL}"
    elif log_type == "SYS":
        tag = f"{Fore.MAGENTA}SYS{Style.RESET_ALL}"
    else:
        tag = f"{Fore.WHITE}{log_type}{Style.RESET_ALL}"
    print(f"{Fore.WHITE}{timestamp}{Style.RESET_ALL}  {tag}  {Fore.WHITE}{message}{Style.RESET_ALL}")

def load_history() -> list:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_history(history: list):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)

def is_valid_url(url: str) -> bool:
    return url.startswith("http://") or url.startswith("https://")

# ─────────────────────────────────────────────────────────────────────────────
#  SHORTENER
# ─────────────────────────────────────────────────────────────────────────────
def shorten_url(long_url: str, provider_name: str = DEFAULT_PROVIDER) -> dict:
    """Shorten a URL using the specified provider."""
    provider = PROVIDERS.get(provider_name)
    if not provider:
        return {"success": False, "error": f"Unknown provider: {provider_name}"}

    try:
        params = provider.get("params", {}).copy()
        params[provider["params_key"]] = long_url

        if provider["method"] == "get":
            resp = requests.get(provider["url"], params=params, timeout=10)
        else:
            resp = requests.post(provider["url"], data=params, timeout=10)

        if resp.status_code == 200 and resp.text.startswith("http"):
            short_url = resp.text.strip()
            return {"success": True, "short_url": short_url, "provider": provider_name}
        else:
            return {"success": False, "error": f"Status {resp.status_code}"}

    except requests.Timeout:
        return {"success": False, "error": "Timeout"}
    except Exception as e:
        return {"success": False, "error": str(e)[:50]}

def shorten_with_fallback(long_url: str) -> dict:
    """Try all providers until one works."""
    for name in PROVIDERS.keys():
        result = shorten_url(long_url, name)
        if result["success"]:
            return result
    return {"success": False, "error": "All providers failed"}

# ─────────────────────────────────────────────────────────────────────────────
#  BULK MODE
# ─────────────────────────────────────────────────────────────────────────────
def bulk_shorten(input_file: str, provider_name: str):
    """Shorten multiple URLs from a file."""
    if not os.path.exists(input_file):
        log("DBG", f"File not found | {input_file}")
        return

    with open(input_file, "r", encoding="utf-8") as f:
        urls = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]

    if not urls:
        log("DBG", "No URLs found in file")
        return

    log("INF", f"Loaded {len(urls)} URLs")
    print("")

    history = load_history()
    success_count = 0
    fail_count = 0

    for url in urls:
        if not is_valid_url(url):
            log("WAR", f"Invalid URL | {url[:50]}")
            fail_count += 1
            continue

        result = shorten_url(url, provider_name)
        if not result["success"]:
            result = shorten_with_fallback(url)

        if result["success"]:
            success_count += 1
            log("COP", f"{result['short_url']} | {url[:40]}")
            history.append({
                "original": url,
                "short": result["short_url"],
                "provider": result["provider"],
                "date": datetime.now().isoformat()
            })
        else:
            fail_count += 1
            log("DBG", f"Failed | {url[:40]} | {result['error']}")

        time.sleep(0.5)  # rate limit respect

    save_history(history)
    print("")
    log("COP", f"Success | {success_count}")
    log("DBG", f"Failed | {fail_count}")
    log("INF", f"History saved | {HISTORY_FILE}")

# ─────────────────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    if os.name == "nt":
        os.system("")

    os.system('cls' if os.name == 'nt' else 'clear')
    print("")

    log("SYS", "URL Shortener")
    log("SYS", f"Providers | {', '.join(PROVIDERS.keys())}")
    print("")

    # Mode
    print(f"{Fore.LIGHTBLACK_EX}  Modes:{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  1 - Single URL{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  2 - Bulk from file{Style.RESET_ALL}")
    print(f"{Fore.WHITE}  3 - View history{Style.RESET_ALL}")
    print("")

    mode = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Select mode: ").strip()

    # Provider selection
    if mode in ("1", "2"):
        provider_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Provider (Default: {DEFAULT_PROVIDER}, options: {', '.join(PROVIDERS.keys())}): ").strip()
        provider = provider_input if provider_input in PROVIDERS else DEFAULT_PROVIDER
        print("")

    if mode == "1":
        url = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Enter URL: ").strip()

        if not url:
            log("DBG", "No URL provided")
            return

        if not is_valid_url(url):
            # Auto-prepend https
            url = "https://" + url
            log("INF", f"Added https:// | {url}")

        print("")
        result = shorten_url(url, provider)

        if not result["success"]:
            log("WAR", f"{provider} failed, trying fallback...")
            result = shorten_with_fallback(url)

        if result["success"]:
            log("COP", f"Short URL | {result['short_url']}")
            log("INF", f"Provider | {result['provider']}")

            # Save to history
            history = load_history()
            history.append({
                "original": url,
                "short": result["short_url"],
                "provider": result["provider"],
                "date": datetime.now().isoformat()
            })
            save_history(history)

            # Copy to clipboard on Windows
            try:
                import subprocess
                subprocess.run(["clip"], input=result["short_url"].encode(), check=True)
                log("INF", "Copied to clipboard")
            except Exception:
                pass
        else:
            log("DBG", f"Failed | {result['error']}")

    elif mode == "2":
        file_input = input(f"{Fore.LIGHTBLACK_EX}[{Fore.WHITE}?{Fore.LIGHTBLACK_EX}]{Style.RESET_ALL} Input file (Default: urls.txt): ").strip()
        input_file = file_input if file_input else "urls.txt"
        print("")
        bulk_shorten(input_file, provider)

    elif mode == "3":
        history = load_history()
        if not history:
            log("INF", "No history yet")
            return

        print("")
        log("INF", f"History | {len(history)} entries")
        print("")
        for entry in history[-20:]:  # show last 20
            date = entry.get("date", "")[:10]
            log("COP", f"{entry['short']:<30} | {entry['original'][:40]} | {date}")

    else:
        log("DBG", "Invalid mode")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("")
        log("WAR", "Interrupted")

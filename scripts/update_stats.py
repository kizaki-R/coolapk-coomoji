#!/usr/bin/env python3
"""從公開的 Abacus 計數器抓取所有表情的下載／複製次數，寫入 stats.json。

GitHub Actions 會定期執行這個腳本，讓靜態的畫廊頁面能顯示排行榜。
計數器命名：
    namespace: kizaki-r-coolapk-coomoji
    key:       dl_<set>_<name> / cp_<set>_<name>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "https://abacus.jasoncameron.dev"
NAMESPACE = "kizaki-r-coolapk-coomoji"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_PATH = os.path.join(ROOT, "index.html")
OUT_PATH = os.path.join(ROOT, "stats.json")
KEY_RE = re.compile(r"^[A-Za-z0-9_.-]{3,64}$")
EMOJIS_RE = re.compile(r"const EMOJIS = (\[.*?\]);\nconst SET_LABEL", re.S)


def load_emojis() -> list[dict]:
    with open(INDEX_PATH, encoding="utf-8") as f:
        html = f.read()
    m = EMOJIS_RE.search(html)
    if not m:
        raise SystemExit("Could not find the EMOJIS array in index.html")
    return json.loads(m.group(1))


def counter_key(set_name: str, name: str, kind: str) -> str:
    key = f"{kind}_{set_name}_{name}"
    if not KEY_RE.match(key):
        raise SystemExit(
            f"Invalid Abacus counter key {key!r}: keys must match {KEY_RE.pattern} "
            f"(emoji name {name!r} may contain unsupported characters)"
        )
    return key


class Pacer:
    """Abacus 允許每個 IP 每 10 秒 30 次請求；依回應標頭主動等待視窗重置。"""

    def __init__(self, min_interval: float = 0.12) -> None:
        self.min_interval = min_interval
        self.last_request = 0.0
        self.next_allowed = 0.0
        self.rate_limited_waits = 0

    def wait(self) -> None:
        now = time.time()
        target = max(self.next_allowed, self.last_request + self.min_interval)
        if target > now:
            time.sleep(target - now)
        self.last_request = time.time()

    def observe(self, headers) -> None:
        if not headers:
            return
        remaining = headers.get("RateLimit-Remaining")
        reset = headers.get("RateLimit-Reset")
        try:
            remaining_i = int(remaining) if remaining is not None else None
            reset_f = float(reset) if reset is not None else None
        except (TypeError, ValueError):
            return
        if remaining_i is not None and reset_f is not None and remaining_i <= 3:
            self.next_allowed = max(self.next_allowed, reset_f + 1.0)


def fetch_count(pacer: Pacer, key: str, retries: int = 5) -> int:
    url = f"{BASE_URL}/get/{NAMESPACE}/{key}"
    for attempt in range(retries):
        pacer.wait()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "coolapk-coomoji-stats/1.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                headers = resp.headers
                value = int(json.load(resp).get("value", 0))
                pacer.observe(headers)
                return value
        except urllib.error.HTTPError as exc:
            pacer.observe(exc.headers)
            if exc.code == 404:  # counter has not been created yet
                return 0
            if exc.code == 429:
                reset = exc.headers.get("RateLimit-Reset")
                retry_after = exc.headers.get("Retry-After")
                wait = 10.0
                try:
                    if reset:
                        wait = max(1.0, float(reset) - time.time() + 1.0)
                    elif retry_after:
                        wait = max(1.0, float(retry_after))
                except ValueError:
                    pass
                wait = min(wait, 30.0)
                pacer.rate_limited_waits += 1
                pacer.next_allowed = max(pacer.next_allowed, time.time() + wait)
                print(f"  rate limited on {key}; waiting {wait:.1f}s", flush=True)
                continue
            print(f"  HTTP {exc.code} on {key}", flush=True)
        except Exception as exc:  # network hiccup, TLS error, timeout...
            print(f"  {type(exc).__name__} on {key}: {exc}", flush=True)
        time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"Failed to fetch counter {key} after {retries} attempts")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=OUT_PATH, help="output stats.json path")
    parser.add_argument("--delay", type=float, default=0.12,
                        help="minimum delay between requests in seconds (Abacus allows 30 per 10s per IP)")
    args = parser.parse_args()

    pacer = Pacer(args.delay)
    emojis = load_emojis()
    items: dict[str, dict[str, int]] = {}
    total_dl = total_cp = 0

    for i, emoji in enumerate(emojis, 1):
        dl_key = counter_key(emoji["set"], emoji["name"], "dl")
        cp_key = counter_key(emoji["set"], emoji["name"], "cp")
        dl = fetch_count(pacer, dl_key)
        cp = fetch_count(pacer, cp_key)
        items[f"{emoji['set']}/{emoji['name']}"] = {"dl": dl, "cp": cp}
        total_dl += dl
        total_cp += cp
        if i % 20 == 0 or i == len(emojis):
            print(f"fetched {i}/{len(emojis)}", flush=True)

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    snapshot = {
        "updated_at": now,
        "namespace": NAMESPACE,
        "items": items,
        "totals": {"dl": total_dl, "cp": total_cp},
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(
        f"wrote {args.output}: {len(items)} items, totals dl={total_dl} cp={total_cp}, "
        f"rate-limit waits={pacer.rate_limited_waits}",
        flush=True,
    )


if __name__ == "__main__":
    main()

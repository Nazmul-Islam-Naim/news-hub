#!/usr/bin/env python3
"""Fetch recent RSS items and send a compact topic-wise digest to Telegram."""
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
import feedparser

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "rss" / "feeds.json").read_text(encoding="utf-8"))
BOT_TOKEN = (os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
CHAT_ID = (os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
if not BOT_TOKEN or not CHAT_ID:
    raise SystemExit("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID environment secret.")

def clean(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()

def entry_date(entry):
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if parsed:
        return datetime.fromtimestamp(time.mktime(parsed), tz=timezone.utc)
    raw = entry.get("published") or entry.get("updated")
    if raw:
        try:
            dt = parsedate_to_datetime(raw)
            return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
        except (TypeError, ValueError, OverflowError):
            pass
    return None

def fetch_feed(feed):
    request = urllib.request.Request(feed["url"], headers={"User-Agent": "NewsHubRSSDigest/1.0"})
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = response.read(3_000_000)
    parsed = feedparser.parse(payload)
    if parsed.bozo and not parsed.entries:
        raise RuntimeError("Could not parse feed: " + feed["url"])
    return parsed.entries

def telegram_send(message):
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": message, "parse_mode": "HTML", "disable_web_page_preview": "true"}).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Telegram's response body is safe to log; never print the bot token.
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Telegram sendMessage failed (HTTP {exc.code}): {detail}") from None
    if not result.get("ok"):
        raise RuntimeError(f"Telegram API rejected the message: {result.get('description', 'unknown error')}")

def main():
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=int(CONFIG.get("hours_lookback", 24)))
    per_topic = int(CONFIG.get("items_per_topic", 2))
    sent, errors = 0, []
    for topic in CONFIG["topics"]:
        candidates = []
        for feed in topic["feeds"]:
            try:
                for entry in fetch_feed(feed):
                    published = entry_date(entry)
                    if not published or published < cutoff or published > now + timedelta(minutes=10):
                        continue
                    link = (entry.get("link") or "").strip()
                    title = clean(entry.get("title", ""))
                    if not title or not link.startswith(("https://", "http://")):
                        continue
                    summary = clean(entry.get("summary", ""))[:260]
                    candidates.append((published, title, summary, link, feed["name"]))
            except Exception as exc:
                errors.append(feed["name"] + ": " + str(exc))
        unique = {}
        for item in sorted(candidates, key=lambda row: row[0], reverse=True):
            key = re.sub(r"\W+", "", item[1].lower())
            unique.setdefault(key, item)
        selected = list(unique.values())[:per_topic]
        if not selected:
            continue
        lines = ["<b>" + html.escape(topic["name"]) + "</b> — RSS digest"]
        for index, (_, title, summary, link, source) in enumerate(selected, 1):
            lines.append("\n" + str(index) + ". <b>" + html.escape(title) + "</b>\n" +
                         html.escape(summary) + "\n<a href=\"" + html.escape(link, quote=True) +
                         "\">" + html.escape(source) + " · Read source</a>")
        message = "\n".join(lines)
        if len(message) > 3900:
            message = message[:3850] + "\n…"
        telegram_send(message)
        sent += 1
    print("Sent " + str(sent) + " topic messages.")
    for error in errors:
        print("Feed error: " + error)
    if sent == 0:
        print("No recent RSS items found; no Telegram messages sent.")

if __name__ == "__main__":
    main()

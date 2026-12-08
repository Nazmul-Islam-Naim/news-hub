"""Build Claude skills + one paste-able file for ChatGPT/Gemini from shared/*.md."""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
fmt = (root / "shared/format.md").read_text(encoding="utf-8").strip()
src = (root / "shared/sources.md").read_text(encoding="utf-8")
topics = re.findall(r"^## (\S+) — ([^\n]+)\n(.*?)(?=^## |\Z)", src, re.S | re.M)

def skill(slug, title, desc, body):
    d = root / "skills" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {slug}\ndescription: {desc}\n---\n\n{fmt}\n\n{body}\n", encoding="utf-8")

for slug, title, body in topics:
    desc = re.search(r"^Use when (.+)$", body, re.M).group(1)
    skill(slug, title, f"Daily {title} briefing. Use when {desc}", f"Topic: {title}\n{body.strip()}")

allsrc = "\n\n".join(f"### {t} ({s})\n{b.strip()}" for s, t, b in topics)
skill("daily-briefing", "ডেইলি ব্রিফিং",
      "Daily briefing across all topics (tech, Hacker News, AI, finance, sports, entertainment). Use when the user asks for today's news, morning briefing, or 'everything'.",
      "Topic: all topics. Give 2 bullets per topic instead of 5, one section per topic, in this order: "
      "tech, Hacker News, AI, finance, sports, entertainment.\n\n" + allsrc)
(root / "universal").mkdir(exist_ok=True)
(root / "universal/news-hub.md").write_text(
    f"{fmt}\n\nThe user names a topic (or asks for a daily briefing = 2 bullets per topic, all topics). "
    f"Use the matching section below.\n\n{allsrc}\n", encoding="utf-8")
print("built", len(topics) + 1, "skills + universal/news-hub.md")

# Prompt for a Claude scheduled task: daily briefing -> Telegram (token/chat id come from env vars)
deliver = """
## Delivery (scheduled run)
Produce the daily briefing now (all topics, 2 bullets each). Then send it to Telegram, one message per topic
(Telegram limit is 4096 chars per message), using the shell:

curl -s "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
  --data-urlencode "chat_id=$TELEGRAM_CHAT_ID" --data-urlencode "parse_mode=Markdown" \
  --data-urlencode "disable_web_page_preview=true" --data-urlencode "text=<one topic section>"

Read TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from environment variables; never print them.
If a send fails, retry once without parse_mode. Finish with one line: how many messages were sent.
"""
(root / "delivery").mkdir(exist_ok=True)
(root / "delivery/routine-prompt.md").write_text(
    (root / "universal/news-hub.md").read_text(encoding="utf-8") + deliver, encoding="utf-8")

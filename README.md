# News Hub

চ্যাটে চাইলে বাংলায় আজকের খবর: Tech, Hacker News, AI, Finance, Sports, Entertainment, আর সব মিলিয়ে Daily Briefing।

## কীভাবে বদলাবেন
`shared/format.md` (ফরম্যাট) বা `shared/sources.md` (উৎস/নতুন বিষয়) বদলে চালান:

```
python universal/build.py
```

এতে `skills/*/SKILL.md` ও `universal/news-hub.md` নতুন করে তৈরি হয়। সরাসরি ওই দুটো ফাইল এডিট করবেন না।

## Claude
- Claude Code: এই ফোল্ডারটা প্লাগইন হিসেবে লোড করুন (`claude --plugin-dir f:\naim\news-hub`)।
- তারপর লিখুন: "আজকের AI নিউজ দাও" বা "daily briefing"।

## ChatGPT
1. Explore GPTs → Create। Instructions ঘরে `universal/news-hub.md`-এর পুরো লেখা পেস্ট করুন।
2. Capabilities-এ **Web Search** চালু করুন।
3. লিখুন: "আজকের finance নিউজ"।

## Gemini
1. Gem Manager → New Gem। Instructions ঘরে `universal/news-hub.md` পেস্ট করুন।
2. লিখুন: "আজকের sports নিউজ"।

## পরে যোগ করা যাবে
ইমেইল ডেলিভারি, RSS স্ক্রিপ্ট, বাংলাদেশের খবর, লাইভ ক্রিকেট স্কোর।

## অটো-ডেলিভারি (Telegram, প্রতিদিন সকাল ৭:০০ BST)
Claude Pro/Max-এর scheduled task ব্যবহার হয়, আলাদা খরচ নেই। বন্ধ করতে চাইলে task-টা disable/delete করুন।

1. Telegram-এ `@BotFather` → `/newbot` → bot token পাবেন।
2. আপনার নতুন bot-কে একটা মেসেজ পাঠান, তারপর `https://api.telegram.org/bot<TOKEN>/getUpdates` খুলে `chat.id` দেখুন।
3. Claude-এ `/schedule` দিয়ে daily task বানান: সময় সকাল ৭:০০ (Asia/Dhaka), প্রম্পট = `delivery/routine-prompt.md`-এর পুরো লেখা।
4. Task-এর environment-এ `TELEGRAM_BOT_TOKEN` ও `TELEGRAM_CHAT_ID` সেট করুন (প্রম্পটে সরাসরি লিখবেন না)।
5. একবার "Run now" দিয়ে টেস্ট করুন। মেসেজ না এলে সম্ভবত cloud environment থেকে `api.telegram.org` ব্লক।

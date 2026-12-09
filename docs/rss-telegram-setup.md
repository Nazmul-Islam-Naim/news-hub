# RSS + Telegram Daily Digest

This repository includes an optional GitHub Actions workflow that reads RSS feeds and sends a topic-wise digest to Telegram.

## What it does
- Reads feeds configured in \`rss/feeds.json\`.
- Selects items published within the last 24 hours.
- Sends up to two recent items per topic, with title, short feed summary, and a source link.
- Runs daily at 07:00 Bangladesh time (01:00 UTC), and can also be started manually from GitHub Actions.
- Skips a topic when no recent feed items are available.

This is an RSS headline digest, not an AI-generated summary. The ChatGPT News Hub skill separately uses live web research for contextual Bangla briefings.

## 1. Create a Telegram bot
1. Open Telegram and message \`@BotFather\`.
2. Send \`/newbot\` and follow the prompts.
3. Copy the bot token. Keep it private.
4. Open your new bot and send it \`/start\` (or any message).

## 2. Find your Telegram chat ID
Open this URL in a browser, replacing \`<TOKEN>\` with your bot token:
\`https://api.telegram.org/bot<TOKEN>/getUpdates\`
Find \`message.chat.id\` in the response. For a group, add the bot to the group and send a message there first.
Never paste the token into source code, issues, or chat messages.

## 3. Add GitHub Actions secrets
In the GitHub repository:
1. Go to **Settings → Secrets and variables → Actions**.
2. Choose **New repository secret**.
3. Add \`TELEGRAM_BOT_TOKEN\` with the token from BotFather.
4. Add \`TELEGRAM_CHAT_ID\` with your numeric chat ID.

The workflow will not send anything until both secrets are configured.

## 4. Run a test
1. Open the **Actions** tab.
2. Select **Daily RSS to Telegram**.
3. Click **Run workflow**.
4. Open the run and inspect its logs.

The workflow prints feed errors and the number of Telegram messages sent. It never prints the bot token or chat ID.

## 5. Customize RSS feeds
Edit \`rss/feeds.json\`. Each topic contains a list of feed names and RSS/Atom URLs. Add a feed like:
\`{"name": "Publisher", "url": "https://example.com/feed.xml"}\`
You can change \`hours_lookback\` and \`items_per_topic\`.

## Security
- Store credentials only as GitHub Actions secrets.
- Never commit \`.env\` files or bot tokens.
- Anyone with the bot token can control the bot; regenerate it with BotFather if exposed.
- The workflow has read-only repository permissions and sends messages only to the configured chat ID.

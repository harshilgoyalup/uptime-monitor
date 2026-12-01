# Uptime Monitor (GitHub Actions)

Checks your websites every 30 minutes for free on GitHub Actions.

- ✅ Site up/down + HTTP status
- 🐢 Slow response warning (> 5 s)
- 🔒 SSL certificate expiring within 14 days
- 🚨 Opens a GitHub Issue when something breaks (GitHub emails you), then auto-closes it when the problem is fixed

No secrets, no API keys, no pip installs.

## Deploy (2 minutes)

```bash
git init && git add . && git commit -m "uptime monitor"
gh repo create uptime-monitor --private --source=. --push
```
(Or create an empty repo on github.com and push to it.)

Then open the **Actions** tab, click **Uptime Monitor**, and click **Run workflow** to test it.

## Customize
- **Sites:** edit `sites.txt`, one URL per line.
- **Frequency:** change the `cron` line in `.github/workflows/uptime.yml`. GitHub's minimum is every 5 minutes.
- **Thresholds:** change `SLOW_MS` / `SSL_WARN_DAYS` at the top of `check.py`.

Note: make sure your GitHub notification settings send emails for issues in your own repos (the default).

---

# Daily Reel Idea (Instagram)

`.github/workflows/daily-reel.yml` sends a ready-to-shoot reel idea for Ganpati Furnitures every day at **8 AM IST**: hook line, shot list, caption and hashtags. It arrives as a GitHub Issue, which emails you. Yesterday's issue closes automatically.

- **No setup:** it rotates through 42 ideas in `reels/ideas.json`. Edit or add your own anytime.
- **Fresh AI ideas every day (free):** get a key at https://aistudio.google.com/apikey, then go to repo **Settings → Secrets and variables → Actions → New repository secret** and add it with the name `GEMINI_API_KEY`.
- **Get it on your phone via Telegram:** message @BotFather on Telegram → `/newbot` → copy the token. Send any message to your new bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `chat.id`. Add the secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

Run it now: **Actions** tab → **Daily Reel Idea** → **Run workflow**.

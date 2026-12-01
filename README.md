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

# Weekly Speed & SEO Report

`.github/workflows/lighthouse.yml` runs Google Lighthouse (the tool behind PageSpeed Insights) on every site in `sites.txt` every **Monday at 9 AM IST**. It posts a scorecard issue with Speed, SEO, Accessibility and Best-practice scores plus the top speed fixes. The full HTML reports are attached to each run as **lighthouse-reports**.

Run it now: **Actions** tab → **Weekly Speed & SEO Report** → **Run workflow**.

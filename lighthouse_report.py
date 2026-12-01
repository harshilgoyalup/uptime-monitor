"""Turns Lighthouse JSON results in ./lh/ into a markdown scorecard (report.md)."""
import glob
import json
import os


def badge(score):
    if score is None:
        return "–"
    s = round(score * 100)
    icon = "🟢" if s >= 90 else "🟠" if s >= 50 else "🔴"
    return f"{icon} {s}"


rows, tips = [], []
for path in sorted(glob.glob("lh/*.json")):
    with open(path) as f:
        data = json.load(f)
    url = data.get("finalDisplayedUrl") or data.get("requestedUrl")
    if data.get("runtimeError"):
        rows.append(f"| {url} | ❌ | ❌ | ❌ | ❌ | {data['runtimeError'].get('code')} |")
        continue
    c = data["categories"]
    a = data["audits"]
    lcp = a.get("largest-contentful-paint", {}).get("displayValue", "–")
    rows.append(
        f"| {url} | {badge(c['performance']['score'])} | {badge(c['seo']['score'])} | "
        f"{badge(c['accessibility']['score'])} | {badge(c['best-practices']['score'])} | {lcp} |"
    )
    # Top 3 speed fixes for this site
    opps = [
        x for x in a.values()
        if x.get("details", {}).get("type") == "opportunity"
        and (x.get("details", {}).get("overallSavingsMs") or 0) > 300
    ]
    opps.sort(key=lambda x: x["details"]["overallSavingsMs"], reverse=True)
    if opps:
        tips.append(f"**{url}**")
        for x in opps[:3]:
            tips.append(f"- {x['title']} (saves ~{x['details']['overallSavingsMs'] / 1000:.1f}s)")

for path in glob.glob("lh/*.failed"):
    rows.append(f"| {open(path).read().strip()} | ❌ | ❌ | ❌ | ❌ | Lighthouse could not load the page |")

report = (
    "Mobile scores (out of 100). 🟢 90+ good · 🟠 50–89 needs work · 🔴 below 50 poor\n\n"
    "| Site | Speed | SEO | Accessibility | Best practices | Main content loads in |\n"
    "|---|---|---|---|---|---|\n" + "\n".join(rows)
)
if tips:
    report += "\n\n### Biggest speed fixes\n" + "\n".join(tips)
report += f"\n\nFull HTML reports: download **lighthouse-reports** from [this run]({os.environ.get('RUN_URL', '')})."

with open("report.md", "w") as f:
    f.write(report + "\n")
print(report)

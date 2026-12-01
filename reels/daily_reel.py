"""Picks (or AI-generates) today's Instagram reel idea and writes it to reel.md.

- No secrets needed: rotates through reels/ideas.json, a new idea every day.
- Optional GEMINI_API_KEY secret: writes a brand-new idea every day with Gemini (free tier).
- Optional TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID secrets: also sends it to your phone.
"""
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
IST = timezone(timedelta(hours=5, minutes=30))
today = datetime.now(IST)

BRAND = (
    "Ganpati Furnitures, a classic/traditional furniture showroom in Ludhiana, Punjab. "
    "Custom furniture, modular kitchens & wardrobes, full home projects, and the ONLY La-Z-Boy "
    "recliner dealer in Ludhiana. Owner Harshil (20) is the on-camera face. Goal: attract premium "
    "clients (VIPs, influencers), interior designers & architects, and grow recliner sales. "
    "Phones: 9915262622 / 9814779792. Instagram: @ganpatifurnitures."
)


def post_json(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def from_bank():
    with open(os.path.join(HERE, "ideas.json")) as f:
        ideas = json.load(f)
    return ideas[today.toordinal() % len(ideas)], "idea bank"


def from_gemini(key):
    model = os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"
    prompt = (
        f"You are an Instagram Reels strategist for: {BRAND}\n"
        f"Today is {today:%A, %d %B %Y}. If an Indian/Punjabi festival or season is near, use it.\n"
        "Give ONE fresh, specific, easy-to-shoot reel idea (15–30 sec, filmed on a phone in the showroom/workshop). "
        "Return ONLY JSON with keys: type, title, hook (first spoken line in Hinglish, under 15 words), "
        "shots (list of 3–5 short shot descriptions), caption (English, 1–2 lines + call to action), "
        "tags (comma-separated, 3–5 hashtag words without #)."
    )
    data = post_json(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}",
        {"contents": [{"parts": [{"text": prompt}]}],
         "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0}},
    )
    idea = json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
    return idea, f"Gemini ({model})"


def get_idea():
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        try:
            return from_gemini(key)
        except Exception as e:
            print(f"Gemini failed ({e}); using idea bank instead.")
    return from_bank()


idea, source = get_idea()
base_tags = ["ganpatifurnitures", "ludhiana", "furniture", "punjab", "interiordesign"]
tags = [t.strip().lstrip("#") for t in str(idea.get("tags", "")).split(",") if t.strip()]
hashtags = " ".join("#" + t for t in dict.fromkeys(tags + base_tags))
shots = "\n".join(f"{i}. {s}" for i, s in enumerate(idea["shots"], 1))

md = f"""## 🎬 {idea['title']}
*Category: {idea.get('type', '-')}*

### 🎤 Hook (first 3 seconds — say this to camera)
> {idea['hook']}

### 📹 Shots
{shots}

### ✍️ Caption (copy-paste)
```
{idea['caption']}

{hashtags}
```

### ✅ Posting checklist
- Vertical 9:16, shoot in good light (showroom lights ON)
- Hook text on screen in the first second
- Trending audio at low volume under your voice
- Best time to post: 7–9 PM
- Reply to every comment in the first hour

<sub>Source: {source}</sub>
"""
with open("reel.md", "w") as f:
    f.write(md)
with open("title.txt", "w") as f:
    f.write(f"🎬 Reel for {today:%a %d %b}: {idea['title']}")
print(md)

# Optional Telegram delivery
tg_token, tg_chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
if tg_token and tg_chat:
    text = (f"🎬 Today's reel: {idea['title']}\n\n🎤 Hook:\n{idea['hook']}\n\n📹 Shots:\n{shots}"
            f"\n\n✍️ Caption:\n{idea['caption']}\n\n{hashtags}")
    try:
        post_json(f"https://api.telegram.org/bot{tg_token}/sendMessage", {"chat_id": tg_chat, "text": text})
        print("Sent to Telegram ✅")
    except Exception as e:
        print(f"Telegram failed: {e}")

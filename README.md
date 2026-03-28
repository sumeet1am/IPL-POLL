# 🏏 IPL 2026 Live Poll

Real-time voting app built with Python FastAPI. No Firebase. No database. Just a JSON file.

## Features
- 5 IPL match winner polls
- 20 special predictions (batting, bowling, season, moments)
- Live bar charts updating on vote
- Stats tab: leaderboard, team support breakdown
- One vote per poll per browser (localStorage)
- Works on Render (free) or Vercel

---

## 🚀 Deploy on Render (Recommended — free & persistent)

1. Push this folder to a GitHub repo
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Add a Disk** (in Advanced): mount path = `/opt/render/project/src`, size = 1 GB
5. Click Deploy — done!

> ⚠️ The disk is important on Render so votes survive restarts. Without it, votes reset on each deploy.

---

## 🚀 Deploy on Vercel

> Note: Vercel's serverless functions don't persist files between calls, so votes will reset.
> Use Render for persistent votes, or swap the JSON store for a free DB like PlanetScale/Supabase.

1. Push to GitHub
2. Go to [vercel.com](https://vercel.com) → Import project
3. Framework: Other
4. Deploy — done!

---

## 🏃 Run Locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
# Open http://localhost:8000
```

---

## ✏️ Customize Matches

Edit the `DEFAULT_DATA["matches"]` dict in `main.py`:

```python
"m1": {"team1": "MI", "team2": "CSK", "label": "Match 1 – Apr 5, Wankhede", "t1": 0, "t2": 0},
```

Edit `MATCHES` in the HTML to update team configs.

---

## 📁 File Structure

```
ipl-poll/
├── main.py            # FastAPI app + all routes
├── requirements.txt
├── vercel.json        # Vercel config
├── render.yaml        # Render config
├── poll_data.json     # Auto-created on first run
└── templates/
    └── index.html     # Full UI
```

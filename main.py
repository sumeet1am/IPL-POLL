from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json, os, httpx
from pathlib import Path

app = FastAPI(title="IPL 2026 Live Poll")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

BASE_DIR = Path(__file__).parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# ── Upstash Redis config ─────────────────────────────────────────────────────
REDIS_URL   = os.environ.get("UPSTASH_REDIS_REST_URL")
REDIS_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN")
REDIS_KEY   = "ipl2026_poll_data"

DEFAULT_DATA = {
    "matches": {
        "m1": {"team1": "RCB",  "team2": "SRH", "label": "Match 1 – Mar 28, Chinnaswamy",   "t1": 0, "t2": 0},
        "m2": {"team1": "MI",   "team2": "KKR", "label": "Match 2 – Mar 29, Wankhede",      "t1": 0, "t2": 0},
        "m3": {"team1": "RR",   "team2": "CSK", "label": "Match 3 – Mar 30, Guwahati",      "t1": 0, "t2": 0},
        "m4": {"team1": "PBKS", "team2": "GT",  "label": "Match 4 – Apr 1, New Chandigarh", "t1": 0, "t2": 0},
        "m5": {"team1": "LSG",  "team2": "DC",  "label": "Match 5 – Apr 2, Lucknow",        "t1": 0, "t2": 0},
    },
    "special": {
        "s01": {"label": "Virat Kohli scores 50+",             "category": "batting", "yes": 0, "no": 0},
        "s02": {"label": "Rohit Sharma hits a six first ball", "category": "batting", "yes": 0, "no": 0},
        "s03": {"label": "A team scores 180+ in Match 1",      "category": "batting", "yes": 0, "no": 0},
        "s04": {"label": "Any player scores a century",        "category": "batting", "yes": 0, "no": 0},
        "s05": {"label": "MS Dhoni finishes the match",        "category": "batting", "yes": 0, "no": 0},
        "s06": {"label": "A score of 200+ in any match",       "category": "batting", "yes": 0, "no": 0},
        "s07": {"label": "Jasprit Bumrah takes 3+ wickets",    "category": "bowling", "yes": 0, "no": 0},
        "s08": {"label": "A hat-trick in first 5 matches",     "category": "bowling", "yes": 0, "no": 0},
        "s09": {"label": "Spinner takes most wickets in a match","category":"bowling", "yes": 0, "no": 0},
        "s10": {"label": "Any bowler concedes 50+ in 4 overs", "category": "bowling", "yes": 0, "no": 0},
        "s11": {"label": "CSK wins IPL 2026",                  "category": "season",  "yes": 0, "no": 0},
        "s12": {"label": "MI wins IPL 2026",                   "category": "season",  "yes": 0, "no": 0},
        "s13": {"label": "RCB finally wins IPL",               "category": "season",  "yes": 0, "no": 0},
        "s14": {"label": "KKR defends the title",              "category": "season",  "yes": 0, "no": 0},
        "s15": {"label": "Orange Cap goes to a South Indian player","category":"season","yes":0,"no":0},
        "s16": {"label": "Purple Cap goes to a spinner",       "category": "season",  "yes": 0, "no": 0},
        "s17": {"label": "A Super Over in first 5 matches",    "category": "moments", "yes": 0, "no": 0},
        "s18": {"label": "DLS method used at least once",      "category": "moments", "yes": 0, "no": 0},
        "s19": {"label": "Last over finish in Match 1",        "category": "moments", "yes": 0, "no": 0},
        "s20": {"label": "An overseas batter top-scores",      "category": "moments", "yes": 0, "no": 0},
    },
    "stats": {"total_votes": 0, "match_votes": 0, "special_votes": 0}
}

# ── Redis helpers ─────────────────────────────────────────────────────────────
def redis_headers():
    return {"Authorization": f"Bearer {REDIS_TOKEN}", "Content-Type": "application/json"}

async def redis_get(key: str):
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{REDIS_URL}/get/{key}", headers=redis_headers())
        result = r.json().get("result")
        if result:
            return json.loads(result)
    return None

async def redis_set(key: str, value: dict):
    async with httpx.AsyncClient() as client:
        await client.post(
            f"{REDIS_URL}/set/{key}",
            headers=redis_headers(),
            json=json.dumps(value)
        )

async def load_data() -> dict:
    data = await redis_get(REDIS_KEY)
    if data is None:
        await redis_set(REDIS_KEY, DEFAULT_DATA)
        return DEFAULT_DATA
    return data

async def save_data(data: dict):
    await redis_set(REDIS_KEY, data)

# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/data")
async def get_data():
    return JSONResponse(await load_data())

@app.post("/api/vote/match/{match_id}/{team}")
async def vote_match(match_id: str, team: str):
    data = await load_data()
    m = data["matches"].get(match_id)
    if not m:
        return JSONResponse({"error": "Match not found"}, status_code=404)
    if team == "t1":
        m["t1"] += 1
    elif team == "t2":
        m["t2"] += 1
    else:
        return JSONResponse({"error": "Invalid team"}, status_code=400)
    data["stats"]["total_votes"] += 1
    data["stats"]["match_votes"] += 1
    await save_data(data)
    t1, t2 = m["t1"], m["t2"]
    total = t1 + t2
    return JSONResponse({
        "t1": t1, "t2": t2, "total": total,
        "pct1": round(t1/total*100) if total else 50,
        "pct2": round(t2/total*100) if total else 50,
    })

@app.post("/api/vote/special/{poll_id}/{choice}")
async def vote_special(poll_id: str, choice: str):
    data = await load_data()
    p = data["special"].get(poll_id)
    if not p:
        return JSONResponse({"error": "Poll not found"}, status_code=404)
    if choice == "yes":
        p["yes"] += 1
    elif choice == "no":
        p["no"] += 1
    else:
        return JSONResponse({"error": "Invalid choice"}, status_code=400)
    data["stats"]["total_votes"] += 1
    data["stats"]["special_votes"] += 1
    await save_data(data)
    yes, no = p["yes"], p["no"]
    total = yes + no
    return JSONResponse({
        "yes": yes, "no": no, "total": total,
        "pct_yes": round(yes/total*100) if total else 50,
        "pct_no": round(no/total*100) if total else 50,
    })

@app.get("/api/stats")
async def get_stats():
    data = await load_data()
    matches = data["matches"]
    top_match = max(matches.items(), key=lambda x: x[1]["t1"]+x[1]["t2"], default=None)
    specials = data["special"]
    top_special = max(specials.items(), key=lambda x: x[1]["yes"]+x[1]["no"], default=None)
    return JSONResponse({
        "stats": data["stats"],
        "top_match": top_match[1]["label"] if top_match else None,
        "top_special": top_special[1]["label"] if top_special else None,
    })
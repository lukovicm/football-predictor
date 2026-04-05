"""
Football Predictor – FastAPI Backend
Uses API-Football (api-sports.io) free tier.
"""

import os
import json
import hashlib
import asyncio
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ─── Config ─────────────────────────────────────────────────────────────────
API_KEY = os.getenv("API_FOOTBALL_KEY", "")
API_BASE = "https://v3.football.api-sports.io"
CACHE_DIR = Path("/app/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

SUPPORTED_LEAGUES = {
    39:  "Premier League",
    140: "La Liga",
    78:  "Bundesliga",
    106: "Ekstraklasa",
    2:   "Champions League",
    61:  "Ligue 1",
    135: "Serie A",
}

app = FastAPI(title="Football Predictor API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Cache helpers ───────────────────────────────────────────────────────────
def cache_key(url: str, params: dict) -> str:
    raw = url + json.dumps(params, sort_keys=True)
    return hashlib.md5(raw.encode()).hexdigest()

def read_cache(key: str, ttl_hours: int = 6) -> Optional[dict]:
    path = CACHE_DIR / f"{key}.json"
    if not path.exists():
        return None
    import time
    if time.time() - path.stat().st_mtime > ttl_hours * 3600:
        return None
    return json.loads(path.read_text())

def write_cache(key: str, data: dict):
    path = CACHE_DIR / f"{key}.json"
    path.write_text(json.dumps(data))

# ─── API Client ──────────────────────────────────────────────────────────────
async def api_get(endpoint: str, params: dict = {}) -> dict:
    if not API_KEY or API_KEY == "YOUR_API_KEY_HERE":
        raise HTTPException(status_code=503, detail="API key not configured. Set API_FOOTBALL_KEY in .env")

    ck = cache_key(endpoint, params)
    cached = read_cache(ck)
    if cached:
        return cached

    headers = {"x-apisports-key": API_KEY}
    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.get(f"{API_BASE}/{endpoint}", headers=headers, params=params)
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=f"API-Football error: {resp.text}")
        data = resp.json()

    write_cache(ck, data)
    return data

# ─── Prediction Engine ───────────────────────────────────────────────────────
def calculate_predictions(fixture: dict, h2h: list, home_stats: dict, away_stats: dict) -> dict:
    """
    Calculate probability estimates for various events.
    Uses simple Bayesian-like weighted averages from recent form + head-to-head.
    """
    predictions = {}

    # ── Win/Draw/Loss ──────────────────────────────────────────────
    home_w = home_d = home_l = 0
    away_w = away_d = away_l = 0

    for m in h2h[-10:]:
        goals_home = m["goals"]["home"] or 0
        goals_away = m["goals"]["away"] or 0
        fh = m["teams"]["home"]["id"]
        fix_home_id = fixture["teams"]["home"]["id"]
        if fh == fix_home_id:
            if goals_home > goals_away: home_w += 1
            elif goals_home == goals_away: home_d += 1
            else: home_l += 1
        else:
            if goals_away > goals_home: home_w += 1
            elif goals_away == goals_home: home_d += 1
            else: home_l += 1

    total_h2h = home_w + home_d + home_l or 1
    base_home_win = home_w / total_h2h
    base_draw = home_d / total_h2h
    base_away_win = home_l / total_h2h

    # Blend with 50/50 prior if little data
    weight = min(total_h2h / 10, 1.0)
    hw = 0.45 * weight + base_home_win * (1 - weight)
    dw = 0.25 * weight + base_draw * (1 - weight)
    aw = 0.30 * weight + base_away_win * (1 - weight)

    total = hw + dw + aw
    predictions["win_probabilities"] = {
        "home": round(hw / total * 100, 1),
        "draw": round(dw / total * 100, 1),
        "away": round(aw / total * 100, 1),
        "home_team": fixture["teams"]["home"]["name"],
        "away_team": fixture["teams"]["away"]["name"],
    }

    # ── Goals ──────────────────────────────────────────────────────
    total_goals = []
    btts_yes = 0
    for m in h2h[-10:]:
        gh = m["goals"]["home"] or 0
        ga = m["goals"]["away"] or 0
        total_goals.append(gh + ga)
        if gh > 0 and ga > 0:
            btts_yes += 1

    avg_goals = sum(total_goals) / len(total_goals) if total_goals else 2.6

    # Over/under probabilities using Poisson approximation
    import math
    def poisson_prob_over(lam, threshold):
        prob_under = sum(math.exp(-lam) * lam**k / math.factorial(k) for k in range(int(threshold) + 1))
        return round((1 - prob_under) * 100, 1)

    predictions["goals"] = {
        "avg_expected": round(avg_goals, 2),
        "over_1_5": poisson_prob_over(avg_goals, 1),
        "over_2_5": poisson_prob_over(avg_goals, 2),
        "over_3_5": poisson_prob_over(avg_goals, 3),
        "under_2_5": round(100 - poisson_prob_over(avg_goals, 2), 1),
        "btts_yes": round(btts_yes / len(h2h[-10:]) * 100, 1) if h2h else 50.0,
        "btts_no": round((1 - btts_yes / len(h2h[-10:])) * 100, 1) if h2h else 50.0,
    }

    # ── Corners ────────────────────────────────────────────────────
    home_corners = _safe_stat(home_stats, "Corners Total", 5.0)
    away_corners = _safe_stat(away_stats, "Corners Total", 4.5)
    avg_corners = home_corners + away_corners
    predictions["corners"] = {
        "avg_expected": round(avg_corners, 1),
        "over_8_5": poisson_prob_over(avg_corners, 8),
        "over_10_5": poisson_prob_over(avg_corners, 10),
        "over_12_5": poisson_prob_over(avg_corners, 12),
    }

    # ── Cards ──────────────────────────────────────────────────────
    home_cards = _safe_stat(home_stats, "Yellow Cards", 1.8)
    away_cards = _safe_stat(away_stats, "Yellow Cards", 1.9)
    avg_cards = home_cards + away_cards
    predictions["cards"] = {
        "avg_yellow_expected": round(avg_cards, 1),
        "over_2_5": poisson_prob_over(avg_cards, 2),
        "over_3_5": poisson_prob_over(avg_cards, 3),
        "over_4_5": poisson_prob_over(avg_cards, 4),
    }

    # ── Shots on target ────────────────────────────────────────────
    home_shots = _safe_stat(home_stats, "Shots on Goal", 4.0)
    away_shots = _safe_stat(away_stats, "Shots on Goal", 3.5)
    predictions["shots"] = {
        "home_avg": round(home_shots, 1),
        "away_avg": round(away_shots, 1),
        "total_avg": round(home_shots + away_shots, 1),
    }

    # ── Most likely single event ───────────────────────────────────
    events = [
        ("Wygrana " + fixture["teams"]["home"]["name"], predictions["win_probabilities"]["home"]),
        ("Remis", predictions["win_probabilities"]["draw"]),
        ("Wygrana " + fixture["teams"]["away"]["name"], predictions["win_probabilities"]["away"]),
        ("Over 2.5 goli", predictions["goals"]["over_2_5"]),
        ("Under 2.5 goli", predictions["goals"]["under_2_5"]),
        ("Obie strzelą (BTTS)", predictions["goals"]["btts_yes"]),
    ]
    best = max(events, key=lambda x: x[1])
    predictions["top_prediction"] = {"label": best[0], "probability": best[1]}

    return predictions


def _safe_stat(stats: dict, stat_name: str, default: float) -> float:
    if not stats:
        return default
    for s in stats.get("response", [{}])[0].get("statistics", []):
        if s["type"] == stat_name:
            val = s["value"]
            if val is None:
                return default
            if isinstance(val, str) and val.endswith("%"):
                return float(val.rstrip("%"))
            try:
                return float(val)
            except (TypeError, ValueError):
                return default
    return default

# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {"status": "ok", "api_key_set": bool(API_KEY and API_KEY != "YOUR_API_KEY_HERE")}

@app.get("/api/leagues")
def leagues():
    return [{"id": k, "name": v} for k, v in SUPPORTED_LEAGUES.items()]

@app.get("/api/fixtures")
async def get_fixtures(
    date_from: str = Query(..., description="YYYY-MM-DD"),
    date_to: str = Query(..., description="YYYY-MM-DD"),
    league_ids: str = Query("39,140,78,106,2,61,135", description="Comma-separated league IDs"),
):
    try:
        d_from = date.fromisoformat(date_from)
        d_to = date.fromisoformat(date_to)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    if (d_to - d_from).days > 14:
        raise HTTPException(status_code=400, detail="Date range max 14 days")

    league_list = [int(x) for x in league_ids.split(",") if x.strip().isdigit()]
    results = []

    current = d_from
    while current <= d_to:
        tasks = [
            api_get("fixtures", {"date": str(current), "league": lid, "season": current.year})
            for lid in league_list
        ]
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        for resp in responses:
            if isinstance(resp, Exception):
                continue
            for fix in resp.get("response", []):
                results.append(fix)
        current += timedelta(days=1)

    # Sort by date
    results.sort(key=lambda f: f["fixture"]["date"])
    return {"fixtures": results, "total": len(results)}


@app.get("/api/predictions/{fixture_id}")
async def get_predictions(fixture_id: int):
    # Fetch fixture details
    fix_data = await api_get("fixtures", {"id": fixture_id})
    if not fix_data.get("response"):
        raise HTTPException(status_code=404, detail="Fixture not found")

    fixture = fix_data["response"][0]
    home_id = fixture["teams"]["home"]["id"]
    away_id = fixture["teams"]["away"]["id"]
    league_id = fixture["league"]["id"]
    season = fixture["league"]["season"]

    # Fetch H2H, home stats, away stats in parallel
    h2h_data, home_stats, away_stats = await asyncio.gather(
        api_get("fixtures/headtohead", {"h2h": f"{home_id}-{away_id}", "last": 10}),
        api_get("teams/statistics", {"team": home_id, "league": league_id, "season": season}),
        api_get("teams/statistics", {"team": away_id, "league": league_id, "season": season}),
        return_exceptions=True,
    )

    h2h_list = h2h_data.get("response", []) if isinstance(h2h_data, dict) else []
    hs = home_stats if isinstance(home_stats, dict) else {}
    as_ = away_stats if isinstance(away_stats, dict) else {}

    preds = calculate_predictions(fixture, h2h_list, hs, as_)

    return {
        "fixture": fixture,
        "predictions": preds,
        "h2h_count": len(h2h_list),
    }


@app.get("/api/standings/{league_id}")
async def get_standings(league_id: int, season: int = date.today().year):
    data = await api_get("standings", {"league": league_id, "season": season})
    return data.get("response", [])

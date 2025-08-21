import asyncio
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from playwright.async_api import async_playwright
from sqlalchemy import create_engine, text

AUTH_DIR = Path(".auth")
AUTH_DIR.mkdir(exist_ok=True, parents=True)
STATE_PATH = AUTH_DIR / "state.json"
DB_URL = "sqlite:///db.sqlite"

engine = create_engine(DB_URL, future=True)

def init_db():
    with engine.begin() as conn:
        conn.exec_driver_sql("""
        CREATE TABLE IF NOT EXISTS bets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT,
            game TEXT,
            outcome TEXT,
            bet_size REAL,
            payout REAL,
            net REAL,
            notes TEXT
        );
        """)
        conn.exec_driver_sql("""
        CREATE TABLE IF NOT EXISTS chat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT,
            username TEXT,
            message TEXT,
            room TEXT
        );
        """)

async def launch_browser():
    p = await async_playwright().start()
    browser = await p.chromium.launch(headless=False)
    context = await browser.new_context(storage_state=str(STATE_PATH) if STATE_PATH.exists() else None)
    page = await context.new_page()
    return p, browser, context, page

async def save_storage_state(context):
    await context.storage_state(path=str(STATE_PATH))

async def goto_stake(page, url="https://stake.com/"):
    await page.goto(url, wait_until="domcontentloaded")

async def scrape_recent_bets(page, limit: int = 50) -> List[Dict[str, Any]]:
    """
    Heuristic DOM scraping. Adjust selectors as the site changes.
    """
    await goto_stake(page, "https://stake.com/sports/bets")
    await page.wait_for_timeout(2000)
    items = []
    cards = await page.query_selector_all("div:has-text('Bet')")
    for i, card in enumerate(cards[:limit]):
        txt = (await card.inner_text()).strip().splitlines()
        row = {
            "ts": datetime.utcnow().isoformat(),
            "game": "sports",
            "outcome": "unknown",
            "bet_size": None,
            "payout": None,
            "net": None,
            "notes": " | ".join(txt[:4]) if txt else "",
        }
        items.append(row)
    return items

async def scrape_chat(page, room: str = "main", limit: int = 100) -> List[Dict[str, Any]]:
    await goto_stake(page, "https://stake.com/")
    await page.wait_for_timeout(2000)
    messages = await page.query_selector_all("div[role='log'] div")
    out = []
    for m in messages[-limit:]:
        t = (await m.inner_text()).strip()
        if not t:
            continue
        out.append({
            "ts": datetime.utcnow().isoformat(),
            "username": None,
            "message": t,
            "room": room
        })
    return out

def persist_bets(rows: List[Dict[str, Any]]):
    if not rows:
        return 0
    with engine.begin() as conn:
        for r in rows:
            conn.execute(text("""
                INSERT INTO bets(ts, game, outcome, bet_size, payout, net, notes)
                VALUES (:ts,:game,:outcome,:bet_size,:payout,:net,:notes)
            """), r)
    return len(rows)

def persist_chat(rows: List[Dict[str, Any]]):
    if not rows:
        return 0
    with engine.begin() as conn:
        for r in rows:
            conn.execute(text("""
                INSERT INTO chat(ts, username, message, room)
                VALUES (:ts,:username,:message,:room)
            """), r)
    with open("chat_history.jsonl", "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows)

async def main():
    init_db()
    p, browser, context, page = await launch_browser()
    try:
        await goto_stake(page)
        print("Please log in within the opened browser if not already.")
        await page.wait_for_timeout(15000)
        await save_storage_state(context)
        print("Session saved.")
    finally:
        await browser.close()
        await p.stop()

if __name__ == "__main__":
    asyncio.run(main())

# Stake Probability Bot (Local, No API Keys)

A local tool to explore probabilities for common casino game mechanics, manage your own bet history,
and (optionally) scrape your **own** Stake session in a controlled browser to pull recent bets and chat
into a local database. Everything runs locally. No API keys required.

## Features
- Streamlit UI (single command to run).
- Probability calculators: binomial events, streak odds, time-to-hit (geometric), Kelly fraction, bankroll risk.
- Game helpers: Dice (over/under), Crash (multiplier hit chance), Roulette (e.g., red/black, dozens), Plinko (row-based binomial model).
- Import CSV/JSON of bets; visualize win/loss streaks and EV over time.
- Optional Playwright scraper: open a real browser, you log in directly on Stake, then the app scrapes **your visible** bets/chat DOM.
  - Storage state is kept locally (`.auth/state.json`) so you don't have to log in every time (until it expires).
- Local persistence: SQLite for chat & bets, plus JSONL for chat transcripts.

> Use this only with your own account and in accordance with the website's Terms and your local laws.
> The tool does not bypass security and cannot place bets.

## Quickstart
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install
streamlit run app.py
```

## Scraper usage
- In the sidebar, open **Scraper**.
- Click **Launch Controlled Browser** (instructions shown).
- Log in to Stake in that window. Then save session and fetch data.
- Data stays local (`db.sqlite`, `chat_history.jsonl`).


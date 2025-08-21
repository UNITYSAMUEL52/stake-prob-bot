import json
from pathlib import Path
from datetime import datetime

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from models import (
    dice_over_under_prob, crash_hit_probability, roulette_event_probability,
    plinko_row_probability, n_trials_at_least_k_success
)
from utils import kelly_fraction, prob_at_least_one_hit, streak_probability, bankroll_risk_of_ruin

st.set_page_config(page_title="Stake Probability Bot", page_icon="🎲", layout="wide")

st.title("🎲 Stake Probability Bot (Local)")
st.caption("Local analysis, calculators, and optional scraping of your own session.")

tab_calc, tab_history, tab_scraper, tab_chat = st.tabs(["Calculators", "Bet History", "Scraper", "Chat"])

with tab_calc:
    st.header("Generic Probability Tools")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("Binomial: At least k successes")
        p = st.number_input("Single-trial win probability p (0-1)", value=0.495, min_value=0.0, max_value=1.0, step=0.005, format="%.3f")
        n = st.number_input("n trials", value=100, min_value=1, step=1)
        k = st.number_input("k successes", value=1, min_value=1, step=1)
        res = n_trials_at_least_k_success(p, int(n), int(k))
        st.metric("P(X ≥ k)", f"{res:.6f}")

    with col2:
        st.subheader("Streak probability")
        p2 = st.number_input("Single-trial success p (0-1)", value=0.5, min_value=0.0, max_value=1.0, step=0.01, format="%.2f")
        n2 = st.number_input("Trials (n)", value=200, min_value=1, step=1)
        k2 = st.number_input("Streak length (k)", value=5, min_value=1, step=1)
        res2 = streak_probability(p2, int(n2), int(k2))
        st.metric("P(at least one streak)", f"{res2:.6f}")

    with col3:
        st.subheader("Bankroll & Kelly")
        edge = st.number_input("Estimated edge per unit (negative if house edge)", value=-0.01, step=0.005, format="%.3f")
        odds = st.number_input("Decimal odds (e.g., 2.0 for even)", value=2.0, step=0.05, format="%.2f")
        kelly = kelly_fraction(edge, odds)
        st.metric("Kelly fraction", f"{kelly:.4f}")
        bankroll = st.number_input("Bankroll", value=100.0, min_value=0.0, step=1.0)
        unit = st.number_input("Unit size", value=1.0, min_value=0.0, step=0.5)
        trials = st.number_input("Trials", value=100, min_value=1, step=1)
        ruin = bankroll_risk_of_ruin(max(p,1e-9), odds, 1.0, bankroll, unit, int(trials))
        st.metric("Risk of ruin (rough)", f"{ruin:.4f}")

    st.divider()
    st.header("Game Helpers")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.subheader("Dice Over/Under")
        thresh = st.number_input("Target win %", value=49.5, step=0.1)
        st.metric("Win prob", f"{dice_over_under_prob(thresh):.4f}")

    with c2:
        st.subheader("Crash")
        m = st.number_input("Cashout multiplier", value=2.00, step=0.05, format="%.2f")
        he = st.number_input("House edge (0-1)", value=0.01, step=0.005, format="%.3f")
        st.metric("Hit probability", f"{crash_hit_probability(m, he):.6f}")

    with c3:
        st.subheader("Roulette")
        kind = st.selectbox("Event", ["red","black","even","odd","dozen","single"])
        st.metric("Probability", f"{roulette_event_probability(kind):.6f}")

    with c4:
        st.subheader("Plinko (binomial)")
        rows = st.number_input("Rows", value=16, min_value=1, max_value=32, step=1)
        bias = st.slider("Left bias p", min_value=0.05, max_value=0.95, value=0.5, step=0.05)
        probs = plinko_row_probability(int(rows), bias)
        st.json({str(k): round(v,6) for k,v in probs.items()})

with tab_history:
    st.header("Your Bet History")
    st.caption("Import CSV with columns timestamp,game,outcome,bet_size,payout,net,notes (see sample).")
    sample = Path("data/sample_bets.csv")
    if sample.exists():
        st.download_button("Download sample_bets.csv", data=sample.read_bytes(), file_name="sample_bets.csv")

    uploaded = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded:
        df = pd.read_csv(uploaded, parse_dates=["timestamp"], infer_datetime_format=True)
        st.dataframe(df, use_container_width=True)
        st.subheader("Summary")
        st.write(df.describe(include="all"))
        st.subheader("Net over time")
        df2 = df.copy()
        df2["cum_net"] = df2["net"].cumsum()
        fig = plt.figure()
        df2.plot(x="timestamp", y="cum_net")
        st.pyplot(fig)

with tab_scraper:
    st.header("Optional Scraper (Playwright)")
    st.caption("Opens a local controlled browser you log into. Then you can fetch visible recent bets or chat.")
    st.warning("Selectors are heuristic; adjust in stake_scraper.py if Stake changes DOM.")
    st.write("**Launch Controlled Browser (run in terminal):**")
    st.code("python stake_scraper.py", language="bash")
    st.write("**Persist session auth state (run in terminal):**")
    st.code('python -c "import asyncio; import stake_scraper as s; asyncio.run(s.main())"')
    st.write("**Programmatic fetch example (run in terminal):**")
    st.code(r"""
python - << 'PY'
import asyncio, stake_scraper as s
async def run():
    s.init_db()
    p, browser, ctx, page = await s.launch_browser()
    try:
        await s.goto_stake(page)
        bets = await s.scrape_recent_bets(page, limit=50)
        n = s.persist_bets(bets)
        print("Persisted bets:", n)
    finally:
        await browser.close()
        await p.stop()
asyncio.run(run())
PY
""", language="bash")

with tab_chat:
    st.header("Local Chat Log")
    st.caption("Scrape visible chat to local JSONL/SQLite, then view or export here.")
    chat_path = Path("chat_history.jsonl")
    if chat_path.exists():
        rows = [json.loads(x) for x in chat_path.read_text(encoding="utf-8").splitlines() if x.strip()]
        st.write(f"Loaded {len(rows)} messages.")
        if rows:
            import pandas as pd
            df = pd.DataFrame(rows)
            st.dataframe(df.tail(200), use_container_width=True)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download chat.csv", data=csv, file_name="chat.csv")
    else:
        st.info("No chat_history.jsonl found yet. Use the Scraper section to grab chat first.")

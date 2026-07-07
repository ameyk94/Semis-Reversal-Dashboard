
import streamlit as st
import pandas as pd
from utils import TICKERS, load_price_data, compute_indicators, reversal_score

st.set_page_config(page_title="AI Chip Reversal Dashboard", layout="wide")

st.title("AI / Semiconductor Reversal Dashboard")
st.caption("Daily check: is it time to buy ITM calls? Use the sidebar to open each ticker\'s own page, or check the Glossary for definitions.")

st.markdown("""
Use the **sidebar** to navigate:
- Each ticker (TSM, AVGO, AMD, NVDA, RKLB, MRVL, CRWV, ASTS) has its own dedicated page with price/MA chart, RSI, MACD, reversal score, and an options snapshot.
- The **Glossary & Definitions** page explains every metric used in this dashboard (Moving Averages, RSI, MACD, Implied Volatility, Put/Call Ratio, ITM Calls, Delta, etc.) and how to interpret each one.
""")

st.header("Today\'s Summary — All Tickers")
period = st.selectbox("Price history period", ["3mo", "6mo", "1y"], index=1)

summary_rows = []
for ticker in TICKERS:
    df = load_price_data(ticker, period)
    if df.empty or len(df) < 60:
        continue
    df = compute_indicators(df)
    score, signals = reversal_score(df)
    summary_rows.append({
        "Ticker": ticker,
        "Price": round(df["Close"].iloc[-1], 2),
        "RSI": round(df["RSI"].iloc[-1], 1),
        "Reversal Score (0-5)": score,
        "Above MA50": signals["Price above 50-day MA"],
        "MACD Cross": signals["MACD bullish crossover"],
    })

if summary_rows:
    summary_df = pd.DataFrame(summary_rows).sort_values("Reversal Score (0-5)", ascending=False)
    st.dataframe(summary_df, use_container_width=True)
    st.caption("Reversal Score (0-5): RSI exiting oversold, MACD bullish crossover, price above 50-day MA, volume-confirmed up move, 50-day MA turning up. Score of 3+ suggests a reversal is more credible; below that, treat rallies as bounces within a downtrend.")

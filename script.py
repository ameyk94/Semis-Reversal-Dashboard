import os
os.makedirs('output', exist_ok=True)

app_code = '''
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(page_title="AI Chip Reversal Dashboard", layout="wide")

TICKERS = ["TSM", "AVGO", "AMD", "NVDA", "RKLB", "MRVL", "CRWV", "ASTS"]

st.title("AI / Semiconductor Reversal Dashboard")
st.caption("Daily check: is it time to buy ITM calls? Tracks moving averages, RSI, MACD, volume, and options signals.")

@st.cache_data(ttl=3600)
def load_price_data(ticker, period="6mo"):
    df = yf.download(ticker, period=period, interval="1d", progress=False, auto_adjust=True)
    if df.empty:
        return df
    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    return df

def compute_indicators(df):
    df = df.copy()
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()
    df["MA200"] = df["Close"].rolling(200).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))

    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["MACD_signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_hist"] = df["MACD"] - df["MACD_signal"]

    df["Vol_MA20"] = df["Volume"].rolling(20).mean()
    return df

def reversal_score(df):
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    score = 0
    signals = {}

    rsi_exit = (prev["RSI"] < 30) and (latest["RSI"] >= 30)
    signals["RSI exiting oversold"] = rsi_exit
    score += 1 if rsi_exit else 0

    macd_cross = (prev["MACD"] < prev["MACD_signal"]) and (latest["MACD"] >= latest["MACD_signal"])
    signals["MACD bullish crossover"] = macd_cross
    score += 1 if macd_cross else 0

    above_50 = latest["Close"] > latest["MA50"]
    signals["Price above 50-day MA"] = above_50
    score += 1 if above_50 else 0

    vol_confirm = latest["Volume"] > latest["Vol_MA20"] and latest["Close"] > prev["Close"]
    signals["Volume-confirmed up move"] = vol_confirm
    score += 1 if vol_confirm else 0

    ma_trend = latest["MA50"] > df["MA50"].iloc[-5]
    signals["50-day MA turning up"] = ma_trend
    score += 1 if ma_trend else 0

    return score, signals

@st.cache_data(ttl=3600)
def load_options_summary(ticker):
    try:
        tk = yf.Ticker(ticker)
        exps = tk.options
        if not exps:
            return None
        exp = exps[min(2, len(exps)-1)]
        chain = tk.option_chain(exp)
        calls = chain.calls
        puts = chain.puts
        spot = tk.history(period="1d")["Close"].iloc[-1]

        calls["moneyness"] = calls["strike"] / spot
        itm_calls = calls[calls["strike"] < spot].sort_values("strike", ascending=False).head(5)

        total_call_oi = calls["openInterest"].sum()
        total_put_oi = puts["openInterest"].sum()
        pc_ratio = total_put_oi / total_call_oi if total_call_oi > 0 else np.nan

        atm_call = calls.iloc[(calls["strike"] - spot).abs().argsort()[:1]]
        atm_iv = atm_call["impliedVolatility"].values[0] if len(atm_call) else np.nan

        return {
            "expiration": exp,
            "spot": spot,
            "put_call_oi_ratio": pc_ratio,
            "atm_iv": atm_iv,
            "itm_calls": itm_calls[["strike", "lastPrice", "bid", "ask", "impliedVolatility", "openInterest", "volume"]],
            "all_calls": calls,
            "all_puts": puts,
        }
    except Exception as e:
        return None

selected = st.multiselect("Select tickers", TICKERS, default=TICKERS)
period = st.selectbox("Price history period", ["3mo", "6mo", "1y"], index=1)

summary_rows = []

for ticker in selected:
    df = load_price_data(ticker, period)
    if df.empty or len(df) < 60:
        st.warning(f"No data for {ticker}")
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

    st.header(ticker)
    col1, col2 = st.columns([3, 1])

    with col1:
        fig = make_subplots(
            rows=3, cols=1, shared_xaxes=True,
            row_heights=[0.5, 0.25, 0.25],
            vertical_spacing=0.03,
            subplot_titles=(f"{ticker} Price & Moving Averages", "RSI (14)", "MACD")
        )
        fig.add_trace(go.Candlestick(x=df.index, open=df["Open"], high=df["High"],
                                      low=df["Low"], close=df["Close"], name="Price"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["MA20"], name="MA20", line=dict(width=1)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["MA50"], name="MA50", line=dict(width=1)), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["MA200"], name="MA200", line=dict(width=1)), row=1, col=1)

        fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI", line=dict(color="purple")), row=2, col=1)
        fig.add_hline(y=70, line_dash="dot", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dot", line_color="green", row=2, col=1)

        fig.add_trace(go.Bar(x=df.index, y=df["MACD_hist"], name="MACD Hist"), row=3, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["MACD"], name="MACD", line=dict(color="blue")), row=3, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["MACD_signal"], name="Signal", line=dict(color="orange")), row=3, col=1)

        fig.update_layout(height=700, showlegend=True, xaxis_rangeslider_visible=False,
                           margin=dict(t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.metric("Reversal Score", f"{score}/5")
        for k, v in signals.items():
            st.write(("✅ " if v else "❌ ") + k)

    opts = load_options_summary(ticker)
    if opts:
        st.subheader(f"Options Snapshot ({opts['expiration']})")
        oc1, oc2, oc3 = st.columns(3)
        oc1.metric("Spot Price", f"${opts['spot']:.2f}")
        oc2.metric("Put/Call OI Ratio", f"{opts['put_call_oi_ratio']:.2f}" if not np.isnan(opts['put_call_oi_ratio']) else "N/A")
        oc3.metric("ATM Implied Vol", f"{opts['atm_iv']*100:.1f}%" if not np.isnan(opts['atm_iv']) else "N/A")

        st.write("Top ITM Call candidates (closest strikes below spot):")
        st.dataframe(opts["itm_calls"], use_container_width=True)

        calls = opts["all_calls"]
        fig_iv = go.Figure()
        fig_iv.add_trace(go.Scatter(x=calls["strike"], y=calls["impliedVolatility"]*100,
                                     mode="lines+markers", name="Call IV %"))
        fig_iv.add_vline(x=opts["spot"], line_dash="dash", line_color="red")
        fig_iv.update_layout(title=f"{ticker} Call IV Skew (Spot = red line)",
                              xaxis_title="Strike", yaxis_title="Implied Vol (%)", height=350)
        st.plotly_chart(fig_iv, use_container_width=True)
    else:
        st.info("Options data unavailable for this ticker.")

    st.divider()

if summary_rows:
    st.header("Daily Buy-Signal Summary")
    summary_df = pd.DataFrame(summary_rows).sort_values("Reversal Score (0-5)", ascending=False)
    st.dataframe(summary_df, use_container_width=True)
    st.caption("Reversal Score criteria: RSI exiting oversold, MACD bullish crossover, price above 50-day MA, volume-confirmed up move, 50-day MA turning up. Score of 3+ suggests a reversal is more credible; below that, treat rallies as bounces within a downtrend.")
'''

with open('output/app.py', 'w') as f:
    f.write(app_code)

requirements = """streamlit
yfinance
pandas
numpy
plotly
"""
with open('output/requirements.txt', 'w') as f:
    f.write(requirements)

readme = """# AI/Semiconductor Reversal Dashboard

## What this does
Daily dashboard to check whether chip/AI stocks (TSM, AVGO, AMD, NVDA, RKLB, MRVL, CRWV, ASTS) are showing signs of a technical reversal, with a "Reversal Score" (0-5) based on:
1. RSI exiting oversold (<30 to >=30)
2. MACD bullish crossover
3. Price above 50-day moving average
4. Volume-confirmed up move
5. 50-day MA turning up

Also includes an options snapshot per ticker: spot price, put/call open interest ratio, ATM implied volatility, top ITM call candidates, and a call IV skew chart.

## How to run locally
1. pip install -r requirements.txt
2. streamlit run app.py

## How to deploy (free, Streamlit Community Cloud)
1. Push app.py and requirements.txt to a public GitHub repo.
2. Go to share.streamlit.io, sign in with GitHub.
3. Click "New app", select the repo/branch/app.py.
4. Deploy. You'll get a public URL to check daily.

## Notes
- Data comes from Yahoo Finance via yfinance (free, no API key needed, may occasionally rate-limit).
- Options data quality depends on Yahoo's chain availability; illiquid tickers may show "unavailable".
- Edit the TICKERS list in app.py to add/remove symbols (e.g., add SOXL, though leveraged ETF options chains are often thin).
"""
with open('output/README.md', 'w') as f:
    f.write(readme)

print("done")
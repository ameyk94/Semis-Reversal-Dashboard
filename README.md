# AI/Semiconductor Reversal Dashboard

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

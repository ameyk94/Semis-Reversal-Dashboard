# AI/Semiconductor Reversal Dashboard — Project Instructions

## Purpose
A multi-page Streamlit dashboard to monitor daily whether AI/semiconductor stocks
(TSM, AVGO, AMD, NVDA, RKLB, MRVL, CRWV, ASTS) are showing signs of a technical
reversal, using moving averages, RSI, MACD, volume, and an options chain snapshot
(implied volatility, put/call ratio, ITM call candidates).

## File structure
```
Home.py                # Landing page: summary table across all tickers
utils.py               # Shared logic: data loading, indicators, reversal scoring, options
requirements.txt       # streamlit, yfinance, pandas, numpy, plotly
README.md              # Setup & deployment instructions
pages/
  00_Glossary.py        # Definitions: RSI, MACD, MA, IV, put/call ratio, ITM/delta, DTE
  01_TSM.py .. 08_ASTS.py  # One page per ticker, each calls render_ticker_page() from utils.py
```

Streamlit auto-generates sidebar navigation from files in `pages/`; the numeric
prefixes only control sidebar order and are not displayed.

## How to run
```
pip install -r requirements.txt
streamlit run Home.py
```

## Known issues / things to check or improve
- Data comes from yfinance (free, unauthenticated Yahoo Finance scraper) — it can
  intermittently rate-limit or return empty frames. Consider adding retry logic or
  an alternative data source (e.g., Alpha Vantage, Polygon.io) as a fallback.
- Options data quality depends on Yahoo's option_chain() availability; smaller/newer
  tickers (CRWV, ASTS) may have thin or missing chains on a given day.
- The Reversal Score in utils.py (reversal_score function) is a simple 0-5 rule-based
  score (RSI oversold exit, MACD bullish crossover, price > MA50, volume-confirmed
  up move, MA50 turning up). This is a heuristic, not a backtested signal — treat any
  changes to thresholds or weights as a hypothesis to validate, not ground truth.
- Ticker list is hardcoded in TICKERS (utils.py). To add/remove tickers, update the
  list and add/remove a corresponding file in pages/.
- No caching invalidation beyond Streamlit's default ttl=3600 (1 hour) on
  load_price_data and load_options_summary — adjust ttl if more/less freshness is needed.

## Suggested next steps for Claude Code
1. Verify the app runs cleanly with `streamlit run Home.py` and fix any import/runtime errors.
2. Add error handling/retries around yfinance calls (network flakiness is common).
3. Add unit tests for the indicator functions in utils.py (compute_indicators, reversal_score).
4. Optionally add a backtest mode: apply reversal_score historically and evaluate
   forward returns after score >= 3 triggers, to validate the heuristic.
5. Optionally add alerting (email/Slack webhook) when a ticker's score crosses a threshold.

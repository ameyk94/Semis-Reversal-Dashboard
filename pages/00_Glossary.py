
import streamlit as st

st.set_page_config(page_title="Glossary & Definitions", layout="wide")
st.title("Glossary & Definitions")
st.caption("What every metric on this dashboard means, and how to interpret it.")

st.header("Relative Strength Index (RSI)")
st.markdown("""
**Definition:** RSI is a momentum oscillator measuring the speed and magnitude of recent price
changes, scaled from 0 to 100.

**Formula:** RSI = 100 - (100 / (1 + Average Gain / Average Loss)), typically over a 14-day lookback.

**How to interpret it:**
- Above 70: overbought, potentially due for a pullback.
- Below 30: oversold, potentially due for a bounce.
- Around 50: neutral momentum.
- A move from below 30 back above 30 is treated as an early signal that oversold selling pressure is fading.

**Why it matters:** RSI works like a speedometer — it shows how fast and far price has already moved,
not where it will go next. It performs best in ranging markets and can stay pinned at extremes during
strong trends, so it should not be used alone.
""")

st.header("Moving Average Convergence Divergence (MACD)")
st.markdown("""
**Definition:** MACD is a trend-following momentum indicator built from the relationship between two
exponential moving averages (EMAs) of price.

**Components:**
- MACD line: 12-day EMA minus 26-day EMA.
- Signal line: 9-day EMA of the MACD line.
- Histogram: the gap between the MACD line and the signal line.

**How to interpret it:**
- Bullish crossover: MACD line crosses above the signal line — momentum building upward.
- Bearish crossover: MACD line crosses below the signal line — momentum building downward.
- Above zero: overall trend is bullish. Below zero: overall trend is bearish.
- Growing histogram bars: momentum accelerating. Shrinking bars: momentum fading, often ahead of a crossover.

**Why it matters:** MACD acts like an engine gauge, revealing whether a trend is gaining or losing power
beneath the surface before price visibly reverses. It performs best in trending markets and is slightly
slower to confirm shifts than RSI.
""")

st.header("Moving Averages (MA20 / MA50 / MA200)")
st.markdown("""
**Definition:** A moving average smooths out daily price noise by averaging closing prices over a fixed
window (20, 50, or 200 days).

**How to interpret it:**
- Price above a moving average: uptrend relative to that timeframe.
- Price below a moving average: downtrend relative to that timeframe.
- A shorter MA (20-day) crossing above a longer MA (50-day or 200-day) is a classic bullish signal
  (a "golden cross"); the reverse is a bearish "death cross."
- A flattening or upturning 50-day MA after a decline is often an early sign that a downtrend is losing force.

**Why it matters:** Moving averages define the underlying trend context that RSI and MACD signals should
be read against — a MACD bullish crossover carries more weight when it happens alongside price reclaiming
its 50-day MA.
""")

st.header("Volume and Volume Moving Average")
st.markdown("""
**Definition:** Volume is the number of shares traded in a period; the 20-day volume moving average
shows the recent average trading activity.

**How to interpret it:**
- Rising price on volume above its 20-day average: a "volume-confirmed" move, considered more reliable.
- Rising price on below-average volume: a weaker move, more likely to fail or reverse quickly.

**Why it matters:** Volume shows conviction behind a price move. A bounce off a low on light volume is
often profit-taking or short covering rather than a genuine trend change.
""")

st.header("Reversal Score (0-5)")
st.markdown("""
**Definition:** A composite score built from five reversal-confirmation checks used across this dashboard:

1. RSI exiting oversold (crossing back above 30).
2. MACD bullish crossover.
3. Price closing above the 50-day moving average.
4. A volume-confirmed up move (above-average volume on an up day).
5. The 50-day moving average turning up (higher than 5 days ago).

**How to interpret it:** A score of 3 or higher suggests a reversal is more credible. Below that, treat
any bounce as a move within the existing downtrend rather than a confirmed trend change.
""")

st.header("Implied Volatility (IV)")
st.markdown("""
**Definition:** Implied volatility is the options market's forecast of how much a stock's price is
expected to move, derived from current option prices.

**How to interpret it:**
- Higher IV: options are more expensive; the market expects larger price swings.
- Lower IV: options are cheaper; the market expects calmer price action.
- IV often spikes right after a selloff and compresses as the stock stabilizes.

**Why it matters:** Buying calls when IV is elevated means paying more for the same directional exposure.
Comparing current IV to its recent range (IV rank) tells you whether options are cheap or expensive
relative to their own history, not just in absolute terms.
""")

st.header("Put/Call Open Interest Ratio")
st.markdown("""
**Definition:** The ratio of total open put contracts to total open call contracts for a given expiration.

**How to interpret it:**
- A high ratio (more puts than calls): the market is positioned more defensively or bearishly.
- A low ratio (more calls than puts): the market is positioned more bullishly.
- Extreme readings in either direction are sometimes viewed as contrarian signals, since they can reflect
  crowded positioning.

**Why it matters:** This ratio gives a quick read on aggregate options-market sentiment for a stock,
complementing the price-based signals above.
""")

st.header("In-the-Money (ITM) Calls and Delta")
st.markdown("""
**Definition:** An ITM call option has a strike price below the current stock price, giving it intrinsic
value. Delta measures how much an option's price changes for a $1 move in the underlying stock.

**How to interpret it:**
- ITM calls typically have delta between 0.70 and 0.95, meaning they move closely with the stock.
- Higher delta means more stock-like exposure and less time-value risk from decay.
- Deep ITM calls near an ex-dividend date carry higher early-assignment risk.

**Why it matters:** ITM calls are often used as a stock-replacement strategy — capturing most of a stock's
upside for a fraction of the capital required to buy shares outright, while still carrying leveraged risk
if the thesis is wrong.
""")

st.header("Days to Expiration (DTE) and Theta Decay")
st.markdown("""
**Definition:** DTE is the number of calendar days remaining until an option expires. Theta is the rate
at which an option loses value each day, all else equal.

**How to interpret it:**
- Shorter DTE: cheaper premium but faster theta decay, and less time for a thesis to play out.
- Longer DTE (60-120 days for a recovery trade): more room for the trade to work, but higher upfront cost.

**Why it matters:** Even ITM options decay over time. Matching DTE to your expected timeline for a reversal
to materialize helps avoid paying for time you do not need, or running out of time before the thesis plays out.
""")

import pandas as pd
import pandas_ta as ta


def compute_signals(bars: list) -> dict:
    if len(bars) < 30:
        return {}

    df = pd.DataFrame(bars)
    df["close"] = df["close"].astype(float)
    df["high"] = df["high"].astype(float)
    df["low"] = df["low"].astype(float)
    df["volume"] = df["volume"].astype(float)

    # RSI
    rsi_series = ta.rsi(df["close"], length=14)
    rsi = round(float(rsi_series.iloc[-1]), 2) if rsi_series is not None else None

    # MACD
    macd_df = ta.macd(df["close"])
    macd = round(float(macd_df["MACD_12_26_9"].iloc[-1]), 4) if macd_df is not None else None
    macd_signal = round(float(macd_df["MACDs_12_26_9"].iloc[-1]), 4) if macd_df is not None else None

    # SMAs
    sma50 = ta.sma(df["close"], length=50)
    sma200 = ta.sma(df["close"], length=200)
    sma_50 = round(float(sma50.iloc[-1]), 2) if sma50 is not None and not sma50.empty else None
    sma_200 = round(float(sma200.iloc[-1]), 2) if sma200 is not None and not sma200.empty else None

    # Bollinger Bands
    bb = ta.bbands(df["close"], length=20)
    bb_upper = round(float(bb["BBU_20_2.0"].iloc[-1]), 2) if bb is not None else None
    bb_lower = round(float(bb["BBL_20_2.0"].iloc[-1]), 2) if bb is not None else None

    current_price = float(df["close"].iloc[-1])

    # Derived signals
    rsi_signal = "neutral"
    if rsi:
        if rsi > 70:
            rsi_signal = "overbought"
        elif rsi < 30:
            rsi_signal = "oversold"

    trend = "neutral"
    if sma_50 and sma_200:
        if current_price > sma_50 > sma_200:
            trend = "bullish"
        elif current_price < sma_50 < sma_200:
            trend = "bearish"

    return {
        "rsi": rsi,
        "macd": macd,
        "macd_signal": macd_signal,
        "sma_50": sma_50,
        "sma_200": sma_200,
        "bb_upper": bb_upper,
        "bb_lower": bb_lower,
        "trend": trend,
        "rsi_signal": rsi_signal,
    }

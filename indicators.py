from ta.momentum import RSIIndicator
import pandas as pd

def custom_rsi(df, rsi_period=14, sma_period=14, bb_std=3):
    close = df['close']
    rsi = RSIIndicator(close, window=35)
    RSI = rsi.rsi()
    rsi_sma = RSI.rolling(window=sma_period).mean()
    bb_upper = rsi_sma + bb_std * rsi_sma.rolling(window=sma_period).std()
    bb_lower = rsi_sma - bb_std * rsi_sma.rolling(window=sma_period).std()
    rsi_upper = pd.Series(67, index=df.index)
    rsi_middle = pd.Series(50, index=df.index)
    rsi_lower = pd.Series(33, index=df.index)
    return pd.DataFrame({
        'rsi': RSI,
        'rsi_sma': rsi_sma,
        'bb_upper': bb_upper,
        'bb_lower': bb_lower,
        'rsi_upper': rsi_upper,
        'rsi_middle': rsi_middle,
        'rsi_lower': rsi_lower
    }, index=df.index)

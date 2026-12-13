import datetime
import pandas as pd

def candle_1minute (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    return df, spotdata, exp, parsed_exp

def candle_5minute (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    
    df_5min = df.groupby('symbol').resample('5T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',         
        'oi': 'last'             
    }).dropna().reset_index()

    spot_5min = spotdata.groupby('symbol').resample('5T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
    }).dropna().reset_index()

    return df_5min, spot_5min, parsed_exp

def candle_10minute (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    
    df_10min = df.groupby('symbol').resample('10T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',         
        'oi': 'last'            
    }).dropna().reset_index()

    spot_10min = spotdata.groupby('symbol').resample('10T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
    }).dropna().reset_index()

    return df_10min, spot_10min, parsed_exp

def candle_15minute (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    
    df_15min = df.groupby('symbol').resample('15T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',         # add if you have volume
        'oi': 'last'             # add if you have open interest
    }).dropna().reset_index()

    spot_15min = spotdata.groupby('symbol').resample('15T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
    }).dropna().reset_index()

    return df_15min, spot_15min, parsed_exp

def candle_30minute (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    
    df_30min = df.groupby('symbol').resample('30T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',         # add if you have volume
        'oi': 'last'             # add if you have open interest
    }).dropna().reset_index()

    spot_30min = spotdata.groupby('symbol').resample('30T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
    }).dropna().reset_index()

    return df_30min, spot_30min, parsed_exp

def candle_1hour (ma, i, date):
     
    df = ma.get_data("nifty", date)
    df['datetime'] = df['date'] + " " + df['time']
    df['datetime'] = pd.to_datetime(df['datetime'])
    df = df.set_index(df['datetime'])
    df[['open', 'high', 'low', "close"]] = df[['open', 'high', 'low', "close"]].astype(float)
    spotdata = df[df['symbol'] == "NIFTY" ].copy()
    exp = df.iloc[0]['symbol'][5:12]
    parsed_exp = datetime.datetime.strptime(exp, "%d%b%y")  
    
    df_1hour = df.groupby('symbol').resample('60T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
        'volume': 'sum',         # add if you have volume
        'oi': 'last'             # add if you have open interest
    }).dropna().reset_index()

    spot_1hour = spotdata.groupby('symbol').resample('60T').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last',
    }).dropna().reset_index()

    return df_1hour, spot_1hour

def candle_1hour_with_history(ma, current_date_str, history_days=20):
    """
    Load current + past `history_days` to create continuous 1-hour candles for indicators.
    Returns full spot 1-hour data and the current day’s 1-hour candles.
    """
    current_date = datetime.datetime.strptime(current_date_str, "%Y%m%d").date()
    
    all_dates = sorted(ma.get_dates("nifty"))  # Ensure sorted
    current_str = current_date_str

    # Find index of current date in all_dates
    try:
        current_idx = all_dates.index(current_str)
    except ValueError:
        raise ValueError(f"{current_str} not found in available data dates")

    # Ensure we have enough back data
    if current_idx < history_days:
        raise ValueError(f"Not enough past trading days for history_days={history_days}")

    # Pick relevant trading dates
    relevant_dates = all_dates[current_idx - history_days : current_idx + 1]  # inclusive of current
    
    all_data = []
    for d in relevant_dates:
        df = ma.get_data("nifty", datetime.datetime.strptime(d, "%Y%m%d").date())
        df['datetime'] = pd.to_datetime(df['date'] + " " + df['time'])
        df = df.set_index('datetime')
        spotdata = df[df['symbol'] == "NIFTY"].copy()
        all_data.append(spotdata)

    spotdata = pd.concat(all_data)
    spotdata[['open', 'high', 'low', 'close']] = spotdata[['open', 'high', 'low', 'close']].astype(float)
    #print(spotdata.head(10))
    spot_1hour = spotdata.resample('60min', origin='start_day', offset='15min').agg({
        'open': 'first',
        'high': 'max',
        'low': 'min',
        'close': 'last'
    }).dropna()
    '''
    rolling_ohlc = pd.DataFrame(index=spotdata.index)
    
    rolling_ohlc['open']  = spotdata['open'].rolling(window=60, min_periods=60).apply(lambda x: x.iloc[0], raw=False)
    rolling_ohlc['high']  = spotdata['high'].rolling(window=60, min_periods=60).max()
    rolling_ohlc['low']   = spotdata['low'].rolling(window=60, min_periods=60).min()
    rolling_ohlc['close'] = spotdata['close'].rolling(window=60, min_periods=60).apply(lambda x: x.iloc[-1], raw=False)
    
    #print(rolling_ohlc.head(10))

    # Drop rows with incomplete rolling windows
    rolling_ohlc.dropna(inplace=True)
    '''
    return spot_1hour

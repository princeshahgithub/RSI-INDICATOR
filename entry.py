import re
import pandas as pd
from indicators import custom_rsi

def generate_rsi_signals(rsi_df):
    signals = pd.Series(index=rsi_df.index, dtype='object')
    flag = None
    for i in range(1, len(rsi_df) - 1):
        rsi = rsi_df['rsi'].iloc[i]
        rsi_prev = rsi_df['rsi'].iloc[i - 1]
        rsi_next = rsi_df['rsi'].iloc[i + 1]
        rsi_sma_prev = rsi_df['rsi_sma'].iloc[i-1]
        rsi_sma_next = rsi_df['rsi_sma'].iloc[i+1]
        rsi_sma = rsi_df['rsi_sma'].iloc[i]
        if rsi > 67:
            flag = "overbought"
        elif rsi < 33:
            flag = "oversold"
        if flag == "overbought" and rsi_prev >= rsi_sma_prev and rsi < rsi_sma:
            signals.iloc[i] = 'SELL_CALL_SPREAD'
            flag = None
        elif flag == "oversold" and rsi_prev <= rsi_sma_prev and rsi > rsi_sma:
            signals.iloc[i] = 'SELL_PUT_SPREAD'
            flag = None
    return signals.dropna()

def entry_signal (spot_1hour):
    rsi_df = custom_rsi(spot_1hour,35,35)
    rsi_signals = generate_rsi_signals(rsi_df)
    rsi_signals = rsi_signals.to_frame()
    rsi_signals = rsi_signals.rename(columns={0: 'signal'})
    return rsi_df, rsi_signals

def extract_strike(symbol):
    match = re.search(r"(\d{4,5})(?=CE|PE)", symbol)
    return int(match.group(1)) if match else None

def create_option_legs(opdata, currentcandle, cst, legs_config, option_type,include_exit_fields=True):
    entry_date = currentcandle.name.date()
    entry_time = currentcandle.name.time()
    trade_dict = {}
    net_premium = 0
    sl = 0
    entry_prices = {}
    for leg_name, config in legs_config.items():
        df_leg = opdata[leg_name]
        price_field = config.get("price_field", "open")
        lot_size = config.get("lot_size", 150)
        leg_operation = config.get("leg_operation", "buy")
        nearest_index = df_leg.index.get_indexer([currentcandle.name], method='nearest')[0]
        price_row = df_leg.iloc[nearest_index]
        entry_price = price_row[price_field]
        entry_prices[leg_name] = entry_price
        if leg_operation == "sell":
            net_premium += entry_price 
        else:
            net_premium -= entry_price 
    for leg_name, config in legs_config.items():
        df_leg = opdata[leg_name]
        lot_size = config.get("lot_size", 75)
        leg_operation = config.get("leg_operation", "buy")
        price_field = config.get("price_field", "open")
        nearest_index = df_leg.index.get_indexer([currentcandle.name], method='nearest')[0]
        price_row = df_leg.iloc[nearest_index]
        symbol = price_row["symbol"]
        strike = extract_strike(symbol)
        entry_price = entry_prices[leg_name]
        if leg_operation == "sell":
            target = entry_price * 0.2
            if option_type == "CE":
                sl = strike + net_premium
            else:
                sl = strike - net_premium
        trade_dict[leg_name] = {
            "symbol": symbol,
            "entrydate": entry_date,
            "entrytime": f"{entry_date} {entry_time}",
            "qty": lot_size,
            "entryprice": entry_price,
            "sl": sl,
            "target": target,
            "operation": leg_operation,
            "entryspot": cst,
            "pos": True,
        }
        if include_exit_fields:
            trade_dict[leg_name].update({
                "exitprice": None,
                "exitdate": None,
                "exittime": None,
                "exitspot": None,
            })
    return trade_dict

    
    
           
    
       
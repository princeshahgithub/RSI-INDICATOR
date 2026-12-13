cash_flow = lambda entry_price, exit_price, lot_size, leg_operation: (exit_price - entry_price) * lot_size if leg_operation == 'buy' else (entry_price - exit_price) * lot_size

create_option_legs_trade_dict = lambda opdata, currentcandle, cst, legs_config, include_exit_fields=True: {leg_name: {
    "symbol": price_row["symbol"],
    "entrydate": entry_date,
    "entrytime": f"{entry_date} {entry_time}",
    "qty": lot_size,
    "entryprice": price_row[price_field],
    "sl": price_row[price_field] * sl_pct,
    "target": price_row[price_field] * tar_pct,
    "operation": leg_operation,
    "pos": True,
    "entryspot": cst,
} for leg_name, config in legs_config.items() for df_leg in opdata.values() for price_row in [df_leg.iloc[df_leg.index.get_indexer([currentcandle.name], method='nearest')[0]]] for entry_date in [currentcandle.name.date()] for entry_time in [currentcandle.name.time()] for price_field in [config.get("price_field", "open")] for lot_size in [config.get("lot_size", 75)] for sl_pct in [config.get("sl_pct", 0)] for tar_pct in [config.get("tar_pct", 0)] for leg_operation in [config.get("leg_operation", "buy")] for nearest_index in [df_leg.index.get_indexer([currentcandle.name], method='nearest')[0]]}

def check_and_exit_leg(td, t, opdata, currentcandle, reason):
    if td[t]['pos']:
        td[t]['exitprice'] = opdata[t].loc[currentcandle.name]['open']
        td[t]['exittime'] = currentcandle.name.time()
        td[t]['exitdate'] = currentcandle.name.date()
        td[t]['exitspot'] = currentcandle['open']
        td[t]['reason'] = reason
        td[t]['pnl'] = cash_flow(td[t]['entryprice'], td[t]['exitprice'], td[t]['qty'], td[t]['operation'])
        td[t]['pos'] = False

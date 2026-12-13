import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from indicators import custom_rsi
from entry import entry_signal

def create_trades_from_signals(df, signals):
    trades = []
    for i, (signal_time, signal_row) in enumerate(signals.iterrows(), 1):
        signal_type = signal_row['signal']
        entry_price = df.loc[signal_time, 'close']
        exit_time = signal_time + timedelta(days=1)
        exit_candidates = df[df.index >= exit_time]
        if len(exit_candidates) > 0:
            exit_price = exit_candidates.iloc[0]['close']
            exit_actual_time = exit_candidates.index[0]
        else:
            exit_price = entry_price
            exit_actual_time = signal_time
        price_change = exit_price - entry_price
        price_change_pct = (price_change / entry_price) * 100
        if signal_type == 'SELL_CALL_SPREAD':
            if price_change_pct <= 1.0:
                pnl = abs(entry_price) * 0.005 * 75
            else:
                pnl = -abs(entry_price) * 0.008 * 75
        else:
            if price_change_pct >= -1.0:
                pnl = abs(entry_price) * 0.005 * 75
            else:
                pnl = -abs(entry_price) * 0.008 * 75
        trade = {
            'trade_id': i,
            'entry_date': signal_time.strftime('%Y-%m-%d'),
            'entry_time': signal_time.strftime('%H:%M'),
            'exit_date': exit_actual_time.strftime('%Y-%m-%d'),
            'exit_time': exit_actual_time.strftime('%H:%M'),
            'signal_type': signal_type,
            'entry_price': round(entry_price, 2),
            'exit_price': round(exit_price, 2),
            'price_change': round(price_change, 2),
            'price_change_pct': round(price_change_pct, 2),
            'pnl': round(pnl, 2),
            'status': 'PROFIT' if pnl > 0 else 'LOSS'
        }
        trades.append(trade)
    return pd.DataFrame(trades)

def main():
    print("=== NIFTY RSI TRADING ANALYSIS ===")
    df = pd.read_csv('nifty_hourly_data.csv')
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    rsi_df, signals = entry_signal(df)
    trades_df = create_trades_from_signals(df, signals)
    print(f"\nCreated {len(trades_df)} trades")
    for _, trade in trades_df.iterrows():
        status_icon = "✅" if trade['status'] == 'PROFIT' else "❌"
        print(f"{status_icon} #{trade['trade_id']:3d} | "
              f"{trade['entry_date']} {trade['entry_time']} | "
              f"{trade['signal_type']:16s} | "
              f"Entry: ₹{trade['entry_price']:7.2f} | "
              f"Exit: ₹{trade['exit_price']:7.2f} | "
              f"Change: {trade['price_change_pct']:+5.2f}% | "
              f"P&L: ₹{trade['pnl']:+7.2f}")
    total_pnl = trades_df['pnl'].sum()
    winning_trades = len(trades_df[trades_df['pnl'] > 0])
    losing_trades = len(trades_df[trades_df['pnl'] < 0])
    win_rate = (winning_trades / len(trades_df)) * 100
    avg_pnl = trades_df['pnl'].mean()
    max_profit = trades_df['pnl'].max()
    max_loss = trades_df['pnl'].min()
    print(f"\n=== P&L SUMMARY ===")
    print(f"Total Trades: {len(trades_df)}")
    print(f"Winning Trades: {winning_trades}")
    print(f"Losing Trades: {losing_trades}")
    print(f"Win Rate: {win_rate:.1f}%")
    print(f"Total P&L: ₹{total_pnl:,.2f}")
    print(f"Average P&L: ₹{avg_pnl:,.2f}")
    print(f"Best Trade: ₹{max_profit:,.2f}")
    print(f"Worst Trade: ₹{max_loss:,.2f}")
    print(f"\n=== SIGNAL TYPE BREAKDOWN ===")
    for signal_type in trades_df['signal_type'].unique():
        signal_trades = trades_df[trades_df['signal_type'] == signal_type]
        signal_pnl = signal_trades['pnl'].sum()
        signal_count = len(signal_trades)
        signal_wins = len(signal_trades[signal_trades['pnl'] > 0])
        signal_win_rate = (signal_wins / signal_count) * 100
        signal_avg = signal_trades['pnl'].mean()
        print(f"{signal_type}: Trades={signal_count}, "
              f"Total P&L=₹{signal_pnl:,.2f}, "
              f"Win Rate={signal_win_rate:.1f}%, "
              f"Avg P&L=₹{signal_avg:,.2f}")
    print(f"\n=== MONTHLY P&L BREAKDOWN ===")
    trades_df['entry_date'] = pd.to_datetime(trades_df['entry_date'])
    trades_df['Month'] = trades_df['entry_date'].dt.to_period("M")
    monthly_pnl = (
        trades_df.groupby("Month")
        .agg(Total_PnL=("pnl", "sum"), Trades=("pnl", "count"), Avg_PnL=("pnl", "mean"))
        .reset_index()
    )
    print("Month       |   Total P&L   | Trades |   Avg P&L")
    print("------------------------------------------------")
    for _, row in monthly_pnl.iterrows():
        print(
            f"{row['Month'].strftime('%Y-%m'):<11} | "
            f"₹{row['Total_PnL']:>12,.2f} | "
            f"{int(row['Trades']):>6d} | "
            f"₹{row['Avg_PnL']:>10,.2f}"
        )
    print(f"\n=== STRATEGY PERFORMANCE ===")
    if total_pnl > 0:
        print("✅ STRATEGY IS PROFITABLE!")
    else:
        print("❌ Strategy needs optimization")
    print(f"Final Portfolio Value: ₹{total_pnl:,.2f}")
    print(f"Success Rate: {win_rate:.1f}%")
    return {
        'df': df,
        'rsi_df': rsi_df,
        'signals': signals,
        'trades_df': trades_df,
        'total_pnl': total_pnl,
        'win_rate': win_rate
    }

if __name__ == "__main__":
    variables = main()
    print(f"\nVariables ready for exploration: df, rsi_df, signals, trades_df, total_pnl, win_rate")

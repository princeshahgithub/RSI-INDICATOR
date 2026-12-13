#!/usr/bin/env python3

import pandas as pd
from datetime import timedelta

# Load data
print("=== NIFTY RSI TRADING ANALYSIS ===")
print("\n📊 Loading data...")

df = pd.read_csv('nifty_hourly_data.csv')
df.columns = ['datetime', 'open', 'high', 'low', 'close']
df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
df = df.set_index('datetime')
df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
print(f"✅ Loaded {len(df)} hourly candles")

# Import and run RSI
from indicators import custom_rsi
from entry import entry_signal

print("\n🎯 Generating signals...")
rsi_df, signals = entry_signal(df)
print(f"✅ Generated {len(signals)} trading signals")

# Create trades with P&L
print("\n💼 Creating trade records...")
trades = []

for i, (signal_time, signal_row) in enumerate(signals.iterrows(), 1):
    signal_type = signal_row['signal']
    entry_price = df.loc[signal_time, 'close']
    
    # Find exit (next day)
    exit_time = signal_time + timedelta(days=1)
    exit_candidates = df[df.index >= exit_time]
    if len(exit_candidates) > 0:
        exit_price = exit_candidates.iloc[0]['close']
        exit_actual_time = exit_candidates.index[0]
    else:
        exit_price = entry_price
        exit_actual_time = signal_time
    
    # Calculate price movement
    price_change = exit_price - entry_price
    price_change_pct = (price_change / entry_price) * 100
    
    # Simulate option P&L
    if signal_type == 'SELL_CALL_SPREAD':
        if price_change_pct <= 1.0:
            pnl = abs(entry_price) * 0.005 * 75  # 0.5% profit
        else:
            pnl = -abs(entry_price) * 0.008 * 75  # 0.8% loss
    else:  # SELL_PUT_SPREAD
        if price_change_pct >= -1.0:
            pnl = abs(entry_price) * 0.005 * 75  # 0.5% profit
        else:
            pnl = -abs(entry_price) * 0.008 * 75  # 0.8% loss
    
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

trades_df = pd.DataFrame(trades)
print(f"✅ Created {len(trades_df)} trade records")

# Show trade variables
print(f"\n{'='*60}")
print("📋 TRADE VARIABLES")
print(f"{'='*60}")
print(f"DataFrame Shape: {trades_df.shape}")
print(f"Columns: {list(trades_df.columns)}")
print(f"Data Types:")
for col, dtype in trades_df.dtypes.items():
    print(f"  {col}: {dtype}")

# Show complete trade list
print(f"\n{'='*80}")
print("📊 COMPLETE TRADE LIST")
print(f"{'='*80}")

for _, trade in trades_df.iterrows():
    status_icon = "✅" if trade['status'] == 'PROFIT' else "❌"
    print(f"{status_icon} #{trade['trade_id']:3d} | "
          f"{trade['entry_date']} {trade['entry_time']} | "
          f"{trade['signal_type']:16s} | "
          f"Entry: ₹{trade['entry_price']:7.2f} | "
          f"Exit: ₹{trade['exit_price']:7.2f} | "
          f"Change: {trade['price_change_pct']:+5.2f}% | "
          f"P&L: ₹{trade['pnl']:+7.2f}")

# Calculate P&L summary
total_pnl = trades_df['pnl'].sum()
winning_trades = len(trades_df[trades_df['pnl'] > 0])
losing_trades = len(trades_df[trades_df['pnl'] < 0])
win_rate = (winning_trades / len(trades_df)) * 100
avg_pnl = trades_df['pnl'].mean()
max_profit = trades_df['pnl'].max()
max_loss = trades_df['pnl'].min()

print(f"\n{'='*60}")
print("💰 P&L SUMMARY")
print(f"{'='*60}")
print(f"Total Trades:     {len(trades_df)}")
print(f"Winning Trades:   {winning_trades}")
print(f"Losing Trades:    {losing_trades}")
print(f"Win Rate:         {win_rate:.1f}%")
print(f"Total P&L:        ₹{total_pnl:,.2f}")
print(f"Average P&L:      ₹{avg_pnl:,.2f}")
print(f"Best Trade:       ₹{max_profit:,.2f}")
print(f"Worst Trade:      ₹{max_loss:,.2f}")

# Signal type breakdown
print(f"\n{'='*60}")
print("📈 SIGNAL TYPE BREAKDOWN")
print(f"{'='*60}")

for signal_type in trades_df['signal_type'].unique():
    signal_trades = trades_df[trades_df['signal_type'] == signal_type]
    signal_pnl = signal_trades['pnl'].sum()
    signal_count = len(signal_trades)
    signal_wins = len(signal_trades[signal_trades['pnl'] > 0])
    signal_win_rate = (signal_wins / signal_count) * 100
    signal_avg = signal_trades['pnl'].mean()
    
    print(f"{signal_type}:")
    print(f"  Trades: {signal_count}")
    print(f"  Total P&L: ₹{signal_pnl:,.2f}")
    print(f"  Win Rate: {signal_win_rate:.1f}%")
    print(f"  Avg P&L: ₹{signal_avg:,.2f}")
    print()

# Monthly breakdown
print(f"{'='*60}")
print("📅 MONTHLY BREAKDOWN")
print(f"{'='*60}")

trades_df['month'] = pd.to_datetime(trades_df['entry_date']).dt.to_period('M')
monthly = trades_df.groupby('month')['pnl'].agg(['sum', 'count']).round(2)

for month, row in monthly.iterrows():
    print(f"{month}: ₹{row['sum']:7.2f} ({row['count']} trades)")

print(f"\n{'='*60}")
print("🎯 STRATEGY PERFORMANCE")
print(f"{'='*60}")
if total_pnl > 0:
    print("✅ STRATEGY IS PROFITABLE!")
else:
    print("❌ Strategy needs optimization")

print(f"📊 Final Portfolio Value: ₹{total_pnl:,.2f}")
print(f"📈 Success Rate: {win_rate:.1f}%")

print(f"\n💡 Variables available for exploration:")
print(f"   - df: Price data ({len(df)} records)")
print(f"   - rsi_df: RSI indicators ({len(rsi_df)} records)")
print(f"   - signals: Trading signals ({len(signals)} signals)")
print(f"   - trades_df: Trade records ({len(trades_df)} trades)")
print(f"   - total_pnl: Total P&L (₹{total_pnl:,.2f})")
print(f"   - win_rate: Win rate ({win_rate:.1f}%)") 
#!/usr/bin/env python3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Import our custom modules
from indicators import custom_rsi
from entry import entry_signal, generate_rsi_signals, create_option_legs
from backtesting import cash_flow

def simulate_option_trades(df, signals, lot_size=75):
    """
    Simulate option trading with entry/exit logic and P&L calculation
    """
    trades = []
    trade_id = 1
    
    print("=== SIMULATING OPTION TRADES ===")
    print(f"Using lot size: {lot_size}")
    
    for signal_time, signal_row in signals.iterrows():
        signal_type = signal_row['signal']
        
        # Get current price at signal time
        try:
            current_price = df.loc[signal_time, 'close']
        except KeyError:
            continue
            
        # Simulate option pricing (simplified)
        if signal_type == 'SELL_CALL_SPREAD':
            # Sell call spread when overbought
            strike1 = int(current_price / 50) * 50  # ATM call
            strike2 = strike1 + 100  # OTM call
            
            # Simulate premium (simplified model)
            sell_premium = current_price * 0.008  # 0.8% for ATM call
            buy_premium = current_price * 0.003   # 0.3% for OTM call
            net_premium = sell_premium - buy_premium
            
            # Exit after 1-3 days or on target/SL
            exit_time = signal_time + timedelta(hours=24)  # 1 day later
            
        else:  # SELL_PUT_SPREAD
            # Sell put spread when oversold
            strike1 = int(current_price / 50) * 50  # ATM put
            strike2 = strike1 - 100  # OTM put
            
            # Simulate premium (simplified model)
            sell_premium = current_price * 0.007  # 0.7% for ATM put
            buy_premium = current_price * 0.002   # 0.2% for OTM put
            net_premium = sell_premium - buy_premium
            
            # Exit after 1-3 days or on target/SL
            exit_time = signal_time + timedelta(hours=24)  # 1 day later
        
        # Find exit price
        try:
            exit_df = df[df.index >= exit_time].head(1)
            if len(exit_df) > 0:
                exit_price = exit_df.iloc[0]['close']
                exit_time_actual = exit_df.index[0]
            else:
                exit_price = current_price
                exit_time_actual = signal_time + timedelta(hours=24)
        except:
            exit_price = current_price
            exit_time_actual = signal_time + timedelta(hours=24)
        
        # Calculate P&L (simplified)
        price_move_pct = (exit_price - current_price) / current_price
        
        if signal_type == 'SELL_CALL_SPREAD':
            # Profit if price doesn't move up too much
            if price_move_pct < 0.02:  # Price stable or down
                pnl = net_premium * lot_size * 0.8  # 80% of premium
            else:
                pnl = -net_premium * lot_size * 1.5  # Loss if price moves up
        else:  # SELL_PUT_SPREAD
            # Profit if price doesn't move down too much
            if price_move_pct > -0.02:  # Price stable or up
                pnl = net_premium * lot_size * 0.8  # 80% of premium
            else:
                pnl = -net_premium * lot_size * 1.5  # Loss if price moves down
        
        trade = {
            'trade_id': trade_id,
            'entry_date': signal_time.date(),
            'entry_time': signal_time.time(),
            'exit_date': exit_time_actual.date(),
            'exit_time': exit_time_actual.time(),
            'signal_type': signal_type,
            'entry_price': current_price,
            'exit_price': exit_price,
            'price_move_pct': price_move_pct * 100,
            'net_premium': net_premium,
            'lot_size': lot_size,
            'pnl': pnl,
            'status': 'PROFIT' if pnl > 0 else 'LOSS'
        }
        
        trades.append(trade)
        trade_id += 1
    
    return pd.DataFrame(trades)

def analyze_trade_performance(trades_df):
    """Analyze overall trading performance"""
    print("\n=== TRADE PERFORMANCE ANALYSIS ===")
    
    total_trades = len(trades_df)
    winning_trades = len(trades_df[trades_df['pnl'] > 0])
    losing_trades = len(trades_df[trades_df['pnl'] < 0])
    
    total_pnl = trades_df['pnl'].sum()
    avg_pnl = trades_df['pnl'].mean()
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    max_profit = trades_df['pnl'].max()
    max_loss = trades_df['pnl'].min()
    
    print(f"📊 Total Trades: {total_trades}")
    print(f"✅ Winning Trades: {winning_trades}")
    print(f"❌ Losing Trades: {losing_trades}")
    print(f"🎯 Win Rate: {win_rate:.1f}%")
    print(f"💰 Total P&L: ₹{total_pnl:,.2f}")
    print(f"📈 Average P&L per Trade: ₹{avg_pnl:,.2f}")
    print(f"🚀 Best Trade: ₹{max_profit:,.2f}")
    print(f"📉 Worst Trade: ₹{max_loss:,.2f}")
    
    return {
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'win_rate': win_rate,
        'total_pnl': total_pnl,
        'avg_pnl': avg_pnl,
        'max_profit': max_profit,
        'max_loss': max_loss
    }

def show_trade_variables(trades_df):
    """Show detailed trade variables"""
    print("\n=== TRADE VARIABLES EXPLORATION ===")
    print(f"DataFrame Shape: {trades_df.shape}")
    print(f"Columns: {list(trades_df.columns)}")
    print(f"Memory Usage: {trades_df.memory_usage(deep=True).sum() / 1024:.2f} KB")
    
    print("\nData Types:")
    print(trades_df.dtypes)
    
    print("\nFirst 5 Trades:")
    print(trades_df.head())
    
    print("\nLast 5 Trades:")
    print(trades_df.tail())
    
    print("\nTrade Statistics:")
    numeric_cols = trades_df.select_dtypes(include=[np.number]).columns
    print(trades_df[numeric_cols].describe())

def main():
    """Main execution function"""
    print("=== NIFTY RSI TRADING STRATEGY - FULL ANALYSIS ===")
    
    # Step 1: Load data
    print("\n🚀 Step 1: Loading NIFTY data...")
    df = pd.read_csv('nifty_hourly_data.csv')
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    
    print(f"✅ Loaded {len(df)} hourly candles")
    print(f"📅 Date range: {df.index.min()} to {df.index.max()}")
    
    # Step 2: Generate signals
    print("\n🚀 Step 2: Generating RSI signals...")
    rsi_df, rsi_signals = entry_signal(df)
    print(f"✅ Generated {len(rsi_signals)} trading signals")
    
    # Step 3: Simulate trades
    print("\n🚀 Step 3: Simulating option trades...")
    trades_df = simulate_option_trades(df, rsi_signals)
    print(f"✅ Simulated {len(trades_df)} trades")
    
    # Step 4: Show trade list
    print("\n" + "="*80)
    print("📋 COMPLETE TRADE LIST")
    print("="*80)
    
    for idx, trade in trades_df.iterrows():
        status_emoji = "✅" if trade['status'] == 'PROFIT' else "❌"
        print(f"{status_emoji} Trade {trade['trade_id']:3d} | "
              f"{trade['entry_date']} | "
              f"{trade['signal_type']:16s} | "
              f"Entry: ₹{trade['entry_price']:8.2f} | "
              f"Exit: ₹{trade['exit_price']:8.2f} | "
              f"Move: {trade['price_move_pct']:+6.2f}% | "
              f"P&L: ₹{trade['pnl']:+8.2f}")
    
    # Step 5: Analyze performance
    performance = analyze_trade_performance(trades_df)
    
    # Step 6: Show variables
    show_trade_variables(trades_df)
    
    # Step 7: Monthly breakdown
    print("\n=== MONTHLY P&L BREAKDOWN ===")
    trades_df['entry_month'] = pd.to_datetime(trades_df['entry_date']).dt.to_period('M')
    monthly_pnl = trades_df.groupby('entry_month')['pnl'].agg(['sum', 'count', 'mean'])
    monthly_pnl.columns = ['Total_PnL', 'Trade_Count', 'Avg_PnL']
    
    print("Month       | Total P&L  | Trades | Avg P&L")
    print("-" * 45)
    for month, row in monthly_pnl.iterrows():
        print(f"{month} | ₹{row['Total_PnL']:8.2f} | {int(row['Trade_Count']):6d} | ₹{row['Avg_PnL']:7.2f}")
    
    # Step 8: Signal type breakdown
    print("\n=== SIGNAL TYPE BREAKDOWN ===")
    signal_analysis = trades_df.groupby('signal_type').agg({
        'pnl': ['sum', 'count', 'mean'],
        'status': lambda x: (x == 'PROFIT').sum()
    }).round(2)
    
    print("Signal Type      | Total P&L | Trades | Avg P&L | Wins")
    print("-" * 55)
    for signal_type, row in signal_analysis.iterrows():
        total_pnl = row[('pnl', 'sum')]
        trade_count = row[('pnl', 'count')]
        avg_pnl = row[('pnl', 'mean')]
        wins = row[('status', '<lambda>')]
        win_rate = (wins / trade_count * 100) if trade_count > 0 else 0
        
        print(f"{signal_type:15s} | ₹{total_pnl:8.2f} | {int(trade_count):6d} | ₹{avg_pnl:6.2f} | {int(wins):2d} ({win_rate:.1f}%)")
    
    print(f"\n{'='*80}")
    print(f"🎯 FINAL SUMMARY")
    print(f"{'='*80}")
    print(f"💰 Total Portfolio P&L: ₹{performance['total_pnl']:,.2f}")
    print(f"📊 Success Rate: {performance['win_rate']:.1f}%")
    print(f"📈 Average Trade: ₹{performance['avg_pnl']:,.2f}")
    print(f"🚀 Strategy Status: {'PROFITABLE' if performance['total_pnl'] > 0 else 'NEEDS OPTIMIZATION'}")
    
    # Return all variables for further exploration
    return {
        'df': df,
        'rsi_df': rsi_df,
        'rsi_signals': rsi_signals,
        'trades_df': trades_df,
        'performance': performance
    }

if __name__ == "__main__":
    results = main() 
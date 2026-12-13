#!/usr/bin/env python3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import matplotlib.dates as mdates

from indicators import custom_rsi
from entry import entry_signal

def create_trades_from_signals(df, signals):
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
            'status': 'PROFIT' if pnl > 0 else 'LOSS',
            'entry_datetime': signal_time,
            'exit_datetime': exit_actual_time
        }
        trades.append(trade)
    
    return pd.DataFrame(trades)

def create_comprehensive_charts(df, rsi_df, signals, trades_df):
    print("\n📈 Creating comprehensive charts...")
    
    # Create a large figure with multiple subplots
    fig = plt.figure(figsize=(20, 16))
    
    # Chart 1: Price with Trading Signals
    ax1 = plt.subplot(4, 1, 1)
    ax1.plot(df.index, df['close'], label='NIFTY Close', linewidth=1, color='blue', alpha=0.8)
    
    # Add signal markers
    call_signals = signals[signals['signal'] == 'SELL_CALL_SPREAD']
    put_signals = signals[signals['signal'] == 'SELL_PUT_SPREAD']
    
    if len(call_signals) > 0:
        call_prices = [df.loc[idx, 'close'] for idx in call_signals.index]
        ax1.scatter(call_signals.index, call_prices, color='red', marker='v', 
                   s=100, alpha=0.8, label='SELL CALL SPREAD', zorder=5)
    
    if len(put_signals) > 0:
        put_prices = [df.loc[idx, 'close'] for idx in put_signals.index]
        ax1.scatter(put_signals.index, put_prices, color='green', marker='^', 
                   s=100, alpha=0.8, label='SELL PUT SPREAD', zorder=5)
    
    ax1.set_title('NIFTY Price with RSI Trading Signals', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price (₹)', fontsize=12)
    ax1.legend(fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # Chart 2: RSI with Levels
    ax2 = plt.subplot(4, 1, 2)
    ax2.plot(rsi_df.index, rsi_df['rsi'], label='RSI', linewidth=1.5, color='purple')
    ax2.plot(rsi_df.index, rsi_df['rsi_sma'], label='RSI SMA', linewidth=1.5, color='orange')
    
    # RSI levels
    ax2.axhline(y=67, color='red', linestyle='--', alpha=0.7, label='Overbought (67)')
    ax2.axhline(y=33, color='green', linestyle='--', alpha=0.7, label='Oversold (33)')
    ax2.axhline(y=50, color='gray', linestyle='-', alpha=0.5, label='Midline (50)')
    
    # Add signal markers on RSI
    if len(call_signals) > 0:
        call_rsi = [rsi_df.loc[idx, 'rsi'] for idx in call_signals.index if idx in rsi_df.index]
        call_times = [idx for idx in call_signals.index if idx in rsi_df.index]
        ax2.scatter(call_times, call_rsi, color='red', marker='v', s=80, alpha=0.8, zorder=5)
    
    if len(put_signals) > 0:
        put_rsi = [rsi_df.loc[idx, 'rsi'] for idx in put_signals.index if idx in rsi_df.index]
        put_times = [idx for idx in put_signals.index if idx in rsi_df.index]
        ax2.scatter(put_times, put_rsi, color='green', marker='^', s=80, alpha=0.8, zorder=5)
    
    ax2.set_title('RSI Analysis with Trading Signals', fontsize=14, fontweight='bold')
    ax2.set_ylabel('RSI Value', fontsize=12)
    ax2.set_ylim(0, 100)
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # Chart 3: Cumulative P&L
    ax3 = plt.subplot(4, 1, 3)
    trades_df_sorted = trades_df.sort_values('entry_datetime')
    cumulative_pnl = trades_df_sorted['pnl'].cumsum()
    
    ax3.plot(trades_df_sorted['entry_datetime'], cumulative_pnl, 
             linewidth=2, color='darkgreen', marker='o', markersize=4)
    ax3.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    
    # Color the area under the curve
    ax3.fill_between(trades_df_sorted['entry_datetime'], cumulative_pnl, 0, 
                     where=(cumulative_pnl >= 0), alpha=0.3, color='green', label='Profit')
    ax3.fill_between(trades_df_sorted['entry_datetime'], cumulative_pnl, 0, 
                     where=(cumulative_pnl < 0), alpha=0.3, color='red', label='Loss')
    
    ax3.set_title('Cumulative P&L Over Time', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Cumulative P&L (₹)', fontsize=12)
    ax3.legend(fontsize=10)
    ax3.grid(True, alpha=0.3)
    
    # Chart 4: Individual Trade P&L
    ax4 = plt.subplot(4, 1, 4)
    
    # Separate profitable and losing trades
    profit_trades = trades_df_sorted[trades_df_sorted['pnl'] > 0]
    loss_trades = trades_df_sorted[trades_df_sorted['pnl'] < 0]
    
    if len(profit_trades) > 0:
        ax4.bar(profit_trades['entry_datetime'], profit_trades['pnl'], 
                color='green', alpha=0.7, label=f'Profits ({len(profit_trades)} trades)', width=20)
    
    if len(loss_trades) > 0:
        ax4.bar(loss_trades['entry_datetime'], loss_trades['pnl'], 
                color='red', alpha=0.7, label=f'Losses ({len(loss_trades)} trades)', width=20)
    
    ax4.axhline(y=0, color='black', linestyle='-', alpha=0.5)
    ax4.set_title('Individual Trade P&L', fontsize=14, fontweight='bold')
    ax4.set_ylabel('P&L per Trade (₹)', fontsize=12)
    ax4.set_xlabel('Date', fontsize=12)
    ax4.legend(fontsize=10)
    ax4.grid(True, alpha=0.3)
    
    # Format x-axis dates for all subplots
    for ax in [ax1, ax2, ax3, ax4]:
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.YearLocator())
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
    
    plt.tight_layout()
    
    # Save the chart
    chart_filename = 'complete_trading_analysis.png'
    plt.savefig(chart_filename, dpi=300, bbox_inches='tight')
    print(f"✅ Comprehensive chart saved as '{chart_filename}'")
    
    # Show the chart
    plt.show()
    
    return chart_filename

def create_performance_summary_chart(trades_df):
    print("\n📊 Creating performance summary charts...")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # Chart 1: Win/Loss Distribution
    win_loss_counts = trades_df['status'].value_counts()
    colors = ['green' if status == 'PROFIT' else 'red' for status in win_loss_counts.index]
    ax1.pie(win_loss_counts.values, labels=win_loss_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    ax1.set_title('Win/Loss Distribution', fontsize=12, fontweight='bold')
    
    # Chart 2: Signal Type Performance
    signal_performance = trades_df.groupby('signal_type')['pnl'].sum()
    colors = ['green' if pnl > 0 else 'red' for pnl in signal_performance.values]
    bars = ax2.bar(signal_performance.index, signal_performance.values, color=colors, alpha=0.7)
    ax2.set_title('P&L by Signal Type', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Total P&L (₹)')
    ax2.tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar, value in zip(bars, signal_performance.values):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + (50 if height > 0 else -100),
                f'₹{value:,.0f}', ha='center', va='bottom' if height > 0 else 'top')
    
    # Chart 3: Monthly P&L
    trades_df['month'] = pd.to_datetime(trades_df['entry_date']).dt.to_period('M')
    monthly_pnl = trades_df.groupby('month')['pnl'].sum()
    
    colors = ['green' if pnl > 0 else 'red' for pnl in monthly_pnl.values]
    ax3.bar(range(len(monthly_pnl)), monthly_pnl.values, color=colors, alpha=0.7)
    ax3.set_title('Monthly P&L', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Monthly P&L (₹)')
    ax3.set_xlabel('Month')
    ax3.set_xticks(range(0, len(monthly_pnl), max(1, len(monthly_pnl)//10)))
    ax3.set_xticklabels([str(monthly_pnl.index[i]) for i in range(0, len(monthly_pnl), max(1, len(monthly_pnl)//10))], rotation=45)
    
    # Chart 4: P&L Distribution Histogram
    ax4.hist(trades_df['pnl'], bins=20, alpha=0.7, color='blue', edgecolor='black')
    ax4.axvline(trades_df['pnl'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: ₹{trades_df["pnl"].mean():.2f}')
    ax4.set_title('P&L Distribution', fontsize=12, fontweight='bold')
    ax4.set_xlabel('P&L per Trade (₹)')
    ax4.set_ylabel('Frequency')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save the summary chart
    summary_filename = 'performance_summary.png'
    plt.savefig(summary_filename, dpi=300, bbox_inches='tight')
    print(f"✅ Performance summary saved as '{summary_filename}'")
    
    # Show the chart
    plt.show()
    
    return summary_filename

def main():
    print("=== NIFTY RSI TRADING ANALYSIS - COMPLETE VERSION ===")
    print("🎯 This will show BOTH terminal output AND visual charts!")
    
    # Load data
    print("\n📊 Loading data...")
    df = pd.read_csv('nifty_hourly_data.csv')
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    print(f"✅ Loaded {len(df)} hourly candles")
    
    # Generate signals
    print("\n🎯 Generating signals...")
    rsi_df, signals = entry_signal(df)
    print(f"✅ Generated {len(signals)} trading signals")
    
    # Create trades
    print("\n💼 Creating trade records...")
    trades_df = create_trades_from_signals(df, signals)
    print(f"✅ Created {len(trades_df)} trade records")
    
    # Show trade variables
    print(f"\n{'='*60}")
    print("📋 TRADE VARIABLES")
    print(f"{'='*60}")
    print(f"DataFrame Shape: {trades_df.shape}")
    print(f"Columns: {list(trades_df.columns)}")
    
    # Show complete trade list (first 10 and last 5)
    print(f"\n{'='*80}")
    print("📊 TRADE LIST (First 10 + Last 5)")
    print(f"{'='*80}")
    
    # First 10 trades
    for _, trade in trades_df.head(10).iterrows():
        status_icon = "✅" if trade['status'] == 'PROFIT' else "❌"
        print(f"{status_icon} #{trade['trade_id']:3d} | "
              f"{trade['entry_date']} {trade['entry_time']} | "
              f"{trade['signal_type']:16s} | "
              f"Entry: ₹{trade['entry_price']:7.2f} | "
              f"Exit: ₹{trade['exit_price']:7.2f} | "
              f"Change: {trade['price_change_pct']:+5.2f}% | "
              f"P&L: ₹{trade['pnl']:+7.2f}")
    
    if len(trades_df) > 15:
        print("... (middle trades omitted for brevity) ...")
        
        # Last 5 trades
        for _, trade in trades_df.tail(5).iterrows():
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
    
    print(f"\n{'='*60}")
    print("🎯 STRATEGY PERFORMANCE")
    print(f"{'='*60}")
    if total_pnl > 0:
        print("✅ STRATEGY IS PROFITABLE!")
    else:
        print("❌ Strategy needs optimization")
    
    print(f"📊 Final Portfolio Value: ₹{total_pnl:,.2f}")
    print(f"📈 Success Rate: {win_rate:.1f}%")
    
    # Generate charts
    print(f"\n{'='*60}")
    print("🎨 GENERATING VISUAL CHARTS")
    print(f"{'='*60}")
    
    chart1 = create_comprehensive_charts(df, rsi_df, signals, trades_df)
    chart2 = create_performance_summary_chart(trades_df)
    
    print(f"\n{'='*60}")
    print("📁 FILES GENERATED")
    print(f"{'='*60}")
    print(f"✅ {chart1} - Main analysis with price, RSI, signals, and P&L")
    print(f"✅ {chart2} - Performance summary with win/loss, signal types, monthly P&L")
    
    # Return variables for exploration
    return {
        'df': df,
        'rsi_df': rsi_df,
        'signals': signals,
        'trades_df': trades_df,
        'total_pnl': total_pnl,
        'win_rate': win_rate,
        'charts': [chart1, chart2]
    }

if __name__ == "__main__":
    print("🚀 Starting Complete Analysis with Charts...")
    results = main()
    
    print(f"\n💡 Analysis Complete! You now have:")
    print(f"   📊 Terminal Output: Complete trade list and P&L analysis")
    print(f"   📈 Visual Charts: {len(results['charts'])} chart files generated")
    print(f"   🔍 Variables: All data available for further exploration")
    print(f"   💰 Total P&L: ₹{results['total_pnl']:,.2f}")
    print(f"   🎯 Win Rate: {results['win_rate']:.1f}%") 
#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

from indicators import custom_rsi
from entry import entry_signal, generate_rsi_signals

def load_and_prepare_data():
    print("Loading NIFTY hourly data...")
    
    df = pd.read_csv('nifty_hourly_data.csv')
    
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    
    print(f"Data loaded: {len(df)} hourly candles")
    print(f"Date range: {df.index.min()} to {df.index.max()}")
    print(f"Price range: {df['close'].min():.2f} to {df['close'].max():.2f}")
    
    return df

def run_rsi_strategy(df):
    print("\nRunning RSI strategy...")
    
    rsi_df, rsi_signals = entry_signal(df)
    
    print(f"RSI indicators calculated for {len(rsi_df)} periods")
    print(f"Generated {len(rsi_signals)} trading signals")
    
    if len(rsi_signals) > 0:
        print("\nTrading signals found:")
        for idx, signal in rsi_signals.iterrows():
            print(f"  {idx}: {signal['signal']}")
    else:
        print("No trading signals generated")
    
    return rsi_df, rsi_signals

def plot_analysis(df, rsi_df, rsi_signals):
    print("\nCreating analysis plots...")
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
    
    ax1.plot(df.index, df['close'], label='NIFTY Close', linewidth=1)
    ax1.set_title('NIFTY Hourly Price Data')
    ax1.set_ylabel('Price')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    if len(rsi_signals) > 0:
        for idx, signal in rsi_signals.iterrows():
            if signal['signal'] == 'SELL_CALL_SPREAD':
                ax1.axvline(x=idx, color='red', alpha=0.7, linestyle='--', label='Sell Call Spread')
            elif signal['signal'] == 'SELL_PUT_SPREAD':
                ax1.axvline(x=idx, color='green', alpha=0.7, linestyle='--', label='Sell Put Spread')
    
    ax2.plot(rsi_df.index, rsi_df['rsi'], label='RSI', linewidth=1)
    ax2.plot(rsi_df.index, rsi_df['rsi_sma'], label='RSI SMA', linewidth=1)
    ax2.axhline(y=67, color='red', linestyle='--', alpha=0.7, label='Overbought (67)')
    ax2.axhline(y=33, color='green', linestyle='--', alpha=0.7, label='Oversold (33)')
    ax2.axhline(y=50, color='gray', linestyle='-', alpha=0.5, label='Midline (50)')
    
    ax2.set_title('RSI Analysis')
    ax2.set_ylabel('RSI Value')
    ax2.set_xlabel('Date')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 100)
    
    plt.tight_layout()
    plt.savefig('rsi_analysis.png', dpi=300, bbox_inches='tight')
    print("Analysis plot saved as 'rsi_analysis.png'")
    
    plt.show()

def main():
    print("=== NIFTY RSI Trading Strategy Demo ===")
    
    try:
        df = load_and_prepare_data()
        
        rsi_df, rsi_signals = run_rsi_strategy(df)
        
        print(f"\nStrategy Statistics:")
        print(f"  Total periods analyzed: {len(df)}")
        print(f"  RSI periods calculated: {len(rsi_df)}")
        print(f"  Trading signals generated: {len(rsi_signals)}")
        
        if len(rsi_signals) > 0:
            signal_counts = rsi_signals['signal'].value_counts()
            print(f"  Signal breakdown:")
            for signal_type, count in signal_counts.items():
                print(f"    {signal_type}: {count}")
        
        plot_analysis(df, rsi_df, rsi_signals)
        
        print("\n=== Demo completed successfully! ===")
        
    except Exception as e:
        print(f"Error running demo: {e}")
        raise

if __name__ == "__main__":
    main() 
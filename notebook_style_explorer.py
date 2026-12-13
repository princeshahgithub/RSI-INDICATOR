#!/usr/bin/env python3
import pandas as pd
import numpy as np
from datetime import datetime

# Import our custom modules
from indicators import custom_rsi
from entry import entry_signal, generate_rsi_signals

# Global variables to store data between steps
df = None
rsi_df = None
rsi_signals = None

def step1_load_data():
    """Step 1: Load and explore the raw data"""
    global df
    print("=== STEP 1: Loading NIFTY Data ===")
    
    # Load the CSV file
    df = pd.read_csv('nifty_hourly_data.csv')
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    
    print(f"✓ Data loaded: {len(df)} records")
    print(f"✓ Date range: {df.index.min()} to {df.index.max()}")
    print(f"✓ Variable 'df' is now available for exploration")
    
    return df

def step2_calculate_rsi():
    """Step 2: Calculate RSI indicators"""
    global df, rsi_df
    if df is None:
        print("❌ Please run step1_load_data() first!")
        return None
        
    print("=== STEP 2: Calculating RSI Indicators ===")
    
    rsi_df = custom_rsi(df, 35, 35)
    
    print(f"✓ RSI calculated for {len(rsi_df)} periods")
    print(f"✓ Variable 'rsi_df' is now available for exploration")
    print(f"✓ RSI columns: {list(rsi_df.columns)}")
    
    return rsi_df

def step3_generate_signals():
    """Step 3: Generate trading signals"""
    global df, rsi_df, rsi_signals
    if rsi_df is None:
        print("❌ Please run step2_calculate_rsi() first!")
        return None
        
    print("=== STEP 3: Generating Trading Signals ===")
    
    rsi_df_temp, rsi_signals = entry_signal(df)
    
    print(f"✓ Generated {len(rsi_signals)} trading signals")
    print(f"✓ Variable 'rsi_signals' is now available for exploration")
    
    if len(rsi_signals) > 0:
        signal_counts = rsi_signals['signal'].value_counts()
        print("✓ Signal breakdown:")
        for signal_type, count in signal_counts.items():
            print(f"    {signal_type}: {count}")
    
    return rsi_signals

def inspect_df():
    """Inspect the price data DataFrame"""
    if df is None:
        print("❌ No data loaded. Run step1_load_data() first!")
        return
        
    print("=== INSPECTING PRICE DATA (df) ===")
    print(f"Shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024:.2f} KB")
    print("\nFirst 5 rows:")
    print(df.head())
    print("\nLast 5 rows:")
    print(df.tail())
    print("\nStatistics:")
    print(df.describe())

def inspect_rsi():
    """Inspect the RSI data DataFrame"""
    if rsi_df is None:
        print("❌ No RSI data. Run step2_calculate_rsi() first!")
        return
        
    print("=== INSPECTING RSI DATA (rsi_df) ===")
    print(f"Shape: {rsi_df.shape}")
    print(f"Columns: {list(rsi_df.columns)}")
    print("\nFirst 5 rows:")
    print(rsi_df.head())
    print("\nLast 5 rows:")
    print(rsi_df.tail())
    print("\nRSI Statistics:")
    print(rsi_df.describe())
    
    # Show RSI distribution
    print("\nRSI Value Distribution:")
    rsi_values = rsi_df['rsi'].dropna()
    print(f"  Oversold (< 33): {len(rsi_values[rsi_values < 33])} ({len(rsi_values[rsi_values < 33])/len(rsi_values)*100:.1f}%)")
    print(f"  Normal (33-67): {len(rsi_values[(rsi_values >= 33) & (rsi_values <= 67)])} ({len(rsi_values[(rsi_values >= 33) & (rsi_values <= 67)])/len(rsi_values)*100:.1f}%)")
    print(f"  Overbought (> 67): {len(rsi_values[rsi_values > 67])} ({len(rsi_values[rsi_values > 67])/len(rsi_values)*100:.1f}%)")

def inspect_signals():
    """Inspect the trading signals"""
    if rsi_signals is None:
        print("❌ No signals generated. Run step3_generate_signals() first!")
        return
        
    print("=== INSPECTING TRADING SIGNALS (rsi_signals) ===")
    print(f"Shape: {rsi_signals.shape}")
    print(f"Columns: {list(rsi_signals.columns)}")
    
    if len(rsi_signals) > 0:
        print("\nAll trading signals:")
        for idx, signal in rsi_signals.iterrows():
            print(f"  {idx}: {signal['signal']}")
            
        print("\nSignal summary:")
        signal_counts = rsi_signals['signal'].value_counts()
        for signal_type, count in signal_counts.items():
            print(f"  {signal_type}: {count}")
    else:
        print("No signals found")

def quick_analysis():
    """Perform a quick analysis of all variables"""
    print("=== QUICK ANALYSIS ===")
    
    if df is not None:
        print(f"📊 Price Data: {len(df)} records from {df.index.min().date()} to {df.index.max().date()}")
        print(f"   Price range: ₹{df['close'].min():.2f} - ₹{df['close'].max():.2f}")
        price_change = ((df['close'].iloc[-1] / df['close'].iloc[0]) - 1) * 100
        print(f"   Total return: {price_change:.2f}%")
    
    if rsi_df is not None:
        avg_rsi = rsi_df['rsi'].mean()
        rsi_std = rsi_df['rsi'].std()
        print(f"📈 RSI Analysis: Average {avg_rsi:.2f} ± {rsi_std:.2f}")
        
        current_rsi = rsi_df['rsi'].iloc[-1]
        print(f"   Current RSI: {current_rsi:.2f}")
        if current_rsi > 67:
            print("   Status: OVERBOUGHT 🔴")
        elif current_rsi < 33:
            print("   Status: OVERSOLD 🟢")
        else:
            print("   Status: NORMAL 🟡")
    
    if rsi_signals is not None:
        print(f"🎯 Signals: {len(rsi_signals)} total signals generated")
        if len(rsi_signals) > 0:
            latest_signal = rsi_signals.iloc[-1]
            print(f"   Latest signal: {latest_signal['signal']} at {rsi_signals.index[-1]}")

def show_available_functions():
    """Show all available functions for exploration"""
    print("=== AVAILABLE FUNCTIONS ===")
    print("📚 Step-by-step execution:")
    print("  step1_load_data()       - Load and prepare NIFTY data")
    print("  step2_calculate_rsi()   - Calculate RSI indicators")  
    print("  step3_generate_signals() - Generate trading signals")
    print()
    print("🔍 Variable inspection:")
    print("  inspect_df()           - Inspect price data (df)")
    print("  inspect_rsi()          - Inspect RSI data (rsi_df)")
    print("  inspect_signals()      - Inspect signals (rsi_signals)")
    print()
    print("📊 Analysis:")
    print("  quick_analysis()       - Quick overview of all data")
    print("  show_available_functions() - Show this help")
    print()
    print("💡 Direct variable access:")
    print("  df                     - Price data DataFrame")
    print("  rsi_df                 - RSI indicators DataFrame")  
    print("  rsi_signals            - Trading signals DataFrame")
    print()
    print("🚀 Quick start: Run these in order:")
    print("  step1_load_data()")
    print("  step2_calculate_rsi()")
    print("  step3_generate_signals()")
    print("  quick_analysis()")

if __name__ == "__main__":
    print("=== NIFTY RSI Strategy - Notebook Style Explorer ===")
    print()
    show_available_functions()
    print()
    print("🎯 Ready for interactive exploration!")
    print("   Type any function name above to execute it.")
    print("   Example: step1_load_data()") 
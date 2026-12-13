#!/usr/bin/env python3
import pandas as pd
import numpy as np
from datetime import datetime
import sys

# Import our custom modules
from indicators import custom_rsi
from entry import entry_signal, generate_rsi_signals

def explore_variable(var, var_name="Variable"):
    """Explore and display information about a variable"""
    print(f"\n=== Exploring {var_name} ===")
    print(f"Type: {type(var)}")
    
    if isinstance(var, pd.DataFrame):
        print(f"Shape: {var.shape}")
        print(f"Columns: {list(var.columns)}")
        print(f"Index type: {type(var.index)}")
        if hasattr(var.index, 'dtype'):
            print(f"Index dtype: {var.index.dtype}")
        print(f"Memory usage: {var.memory_usage(deep=True).sum() / 1024:.2f} KB")
        print("\nFirst 5 rows:")
        print(var.head())
        print("\nLast 5 rows:")
        print(var.tail())
        print("\nData types:")
        print(var.dtypes)
        print("\nBasic statistics:")
        print(var.describe())
        
    elif isinstance(var, pd.Series):
        print(f"Length: {len(var)}")
        print(f"Dtype: {var.dtype}")
        print(f"Memory usage: {var.memory_usage(deep=True) / 1024:.2f} KB")
        print("\nFirst 5 values:")
        print(var.head())
        print("\nLast 5 values:")
        print(var.tail())
        print("\nBasic statistics:")
        print(var.describe())
        
    elif isinstance(var, (list, tuple)):
        print(f"Length: {len(var)}")
        print(f"First 5 items: {var[:5]}")
        if len(var) > 5:
            print(f"Last 5 items: {var[-5:]}")
            
    elif isinstance(var, dict):
        print(f"Keys: {list(var.keys())}")
        print(f"Number of items: {len(var)}")
        for key, value in list(var.items())[:3]:  # Show first 3 items
            print(f"  {key}: {type(value)} - {str(value)[:100]}...")
            
    else:
        print(f"Value: {var}")
        if hasattr(var, '__len__'):
            print(f"Length: {len(var)}")

def interactive_explorer():
    """Interactive variable explorer"""
    print("\n=== Interactive Variable Explorer ===")
    print("Available variables in current scope:")
    
    # Get local variables from the calling frame
    frame = sys._getframe(1)
    local_vars = frame.f_locals
    
    var_list = []
    for name, value in local_vars.items():
        if not name.startswith('_') and not callable(value):
            var_list.append(name)
            print(f"  {len(var_list)}. {name} ({type(value).__name__})")
    
    while True:
        try:
            choice = input(f"\nEnter variable number (1-{len(var_list)}) or 'q' to quit: ").strip()
            if choice.lower() == 'q':
                break
            
            var_index = int(choice) - 1
            if 0 <= var_index < len(var_list):
                var_name = var_list[var_index]
                var_value = local_vars[var_name]
                explore_variable(var_value, var_name)
            else:
                print("Invalid choice. Please try again.")
                
        except (ValueError, KeyboardInterrupt):
            print("Exiting variable explorer...")
            break

def load_and_prepare_data():
    """Load and prepare the NIFTY hourly data"""
    print("Loading NIFTY hourly data...")
    
    # Load the CSV file
    df = pd.read_csv('nifty_hourly_data.csv')
    
    # The first row contains the actual column headers
    # Let's rename the columns properly
    df.columns = ['datetime', 'open', 'high', 'low', 'close']
    
    # Convert datetime and set as index
    df['datetime'] = pd.to_datetime(df['datetime'], format='%d-%m-%y %H:%M')
    df = df.set_index('datetime')
    
    # Convert price columns to float
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    
    print(f"Data loaded: {len(df)} hourly candles")
    print(f"Date range: {df.index.min()} to {df.index.max()}")
    print(f"Price range: {df['close'].min():.2f} to {df['close'].max():.2f}")
    
    return df

def run_rsi_strategy(df):
    """Run the RSI strategy on the data"""
    print("\nRunning RSI strategy...")
    
    # Generate RSI indicators and signals
    rsi_df, rsi_signals = entry_signal(df)
    
    print(f"RSI indicators calculated for {len(rsi_df)} periods")
    print(f"Generated {len(rsi_signals)} trading signals")
    
    if len(rsi_signals) > 0:
        print(f"\nFirst 10 trading signals:")
        for i, (idx, signal) in enumerate(rsi_signals.head(10).iterrows()):
            print(f"  {idx}: {signal['signal']}")
        
        if len(rsi_signals) > 10:
            print(f"... and {len(rsi_signals) - 10} more signals")
    else:
        print("No trading signals generated")
    
    return rsi_df, rsi_signals

def main():
    """Main execution function"""
    print("=== NIFTY RSI Trading Strategy with Variable Explorer ===")
    
    try:
        # Load data
        df = load_and_prepare_data()
        
        # Explore the loaded data
        print("\n" + "="*50)
        explore_variable(df, "NIFTY Price Data (df)")
        
        # Run strategy
        rsi_df, rsi_signals = run_rsi_strategy(df)
        
        # Explore RSI data
        print("\n" + "="*50)
        explore_variable(rsi_df, "RSI Data (rsi_df)")
        
        # Explore signals
        print("\n" + "="*50)
        explore_variable(rsi_signals, "Trading Signals (rsi_signals)")
        
        # Show some statistics
        print(f"\n{'='*50}")
        print(f"Strategy Statistics:")
        print(f"  Total periods analyzed: {len(df)}")
        print(f"  RSI periods calculated: {len(rsi_df)}")
        print(f"  Trading signals generated: {len(rsi_signals)}")
        
        if len(rsi_signals) > 0:
            signal_counts = rsi_signals['signal'].value_counts()
            print(f"  Signal breakdown:")
            for signal_type, count in signal_counts.items():
                print(f"    {signal_type}: {count}")
        
        # Calculate some additional metrics
        price_volatility = df['close'].pct_change().std() * 100
        avg_rsi = rsi_df['rsi'].mean()
        rsi_volatility = rsi_df['rsi'].std()
        
        print(f"\n  Additional Metrics:")
        print(f"    Price volatility (daily %): {price_volatility:.2f}%")
        print(f"    Average RSI: {avg_rsi:.2f}")
        print(f"    RSI volatility: {rsi_volatility:.2f}")
        
        # Interactive explorer
        print(f"\n{'='*50}")
        print("Would you like to explore variables interactively?")
        choice = input("Enter 'y' for yes, any other key to exit: ").strip().lower()
        
        if choice == 'y':
            interactive_explorer()
        
        print("\n=== Demo completed successfully! ===")
        
    except Exception as e:
        print(f"Error running demo: {e}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    main() 
#!/usr/bin/env python3
exec(open('notebook_style_explorer.py').read())

# Run the steps
print("🚀 Running Step 1: Loading Data...")
step1_load_data()

print("\n🔍 Inspecting the data...")
inspect_df()

print("\n🚀 Running Step 2: Calculating RSI...")
step2_calculate_rsi()

print("\n🔍 Inspecting RSI data...")
inspect_rsi()

print("\n🚀 Running Step 3: Generating Signals...")
step3_generate_signals()

print("\n🔍 Inspecting Signals...")
inspect_signals()

print("\n📊 Quick Analysis...")
quick_analysis()

print("\n✅ Demo completed! You can now access variables:")
print("  - df (price data)")
print("  - rsi_df (RSI indicators)")  
print("  - rsi_signals (trading signals)") 
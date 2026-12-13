import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd
from complete_analysis_with_charts import main, create_comprehensive_charts, create_performance_summary_chart

def run_analysis():
    global analysis_results
    analysis_results = main()
    status_label.config(text="Analysis complete.")

def show_main_chart():
    if analysis_results is None:
        status_label.config(text="Run analysis first.")
        return
    df = analysis_results['df']
    rsi_df = analysis_results['rsi_df']
    signals = analysis_results['signals']
    trades_df = analysis_results['trades_df']
    fig = plt.figure(figsize=(12, 8))
    create_comprehensive_charts(df, rsi_df, signals, trades_df)
    plt.close(fig)
    chart_img = plt.imread('complete_trading_analysis.png')
    fig2, ax = plt.subplots(figsize=(8, 6))
    ax.imshow(chart_img)
    ax.axis('off')
    show_figure(fig2)

def show_summary_chart():
    if analysis_results is None:
        status_label.config(text="Run analysis first.")
        return
    trades_df = analysis_results['trades_df']
    fig = plt.figure(figsize=(10, 7))
    create_performance_summary_chart(trades_df)
    plt.close(fig)
    chart_img = plt.imread('performance_summary.png')
    fig2, ax = plt.subplots(figsize=(8, 6))
    ax.imshow(chart_img)
    ax.axis('off')
    show_figure(fig2)

def show_figure(fig):
    for widget in chart_frame.winfo_children():
        widget.destroy()
    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

def main_gui():
    global root, status_label, chart_frame, analysis_results
    analysis_results = None
    root = tk.Tk()
    root.title("NIFTY RSI Trading Analysis GUI")
    root.geometry("1000x800")
    btn_frame = ttk.Frame(root)
    btn_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
    run_btn = ttk.Button(btn_frame, text="Run Analysis", command=run_analysis)
    run_btn.pack(side=tk.LEFT, padx=5)
    main_chart_btn = ttk.Button(btn_frame, text="Show Main Chart", command=show_main_chart)
    main_chart_btn.pack(side=tk.LEFT, padx=5)
    summary_chart_btn = ttk.Button(btn_frame, text="Show Summary Chart", command=show_summary_chart)
    summary_chart_btn.pack(side=tk.LEFT, padx=5)
    status_label = ttk.Label(root, text="Ready.")
    status_label.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
    chart_frame = ttk.Frame(root)
    chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    root.mainloop()

if __name__ == "__main__":
    main_gui()

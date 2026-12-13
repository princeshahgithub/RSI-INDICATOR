import turtle
import pandas as pd
from complete_analysis_with_charts import main

def draw_pnl_bar(total_pnl):
    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)
    screen = turtle.Screen()
    screen.title("NIFTY RSI Trading P&L Visualization")
    screen.setup(width=800, height=400)
    t.penup()
    t.goto(-200, 0)
    t.pendown()
    if total_pnl >= 0:
        t.color("green")
        t.begin_fill()
        t.forward(400 * min(total_pnl / 100000, 1))
        t.left(90)
        t.forward(50)
        t.left(90)
        t.forward(400 * min(total_pnl / 100000, 1))
        t.left(90)
        t.forward(50)
        t.left(90)
        t.end_fill()
        t.penup()
        t.goto(0, 80)
        t.pendown()
        t.color("black")
        t.write(f"Total P&L: ₹{total_pnl:,.2f}", align="center", font=("Arial", 24, "bold"))
        t.penup()
        t.goto(0, 120)
        t.pendown()
        t.penup()
    else:
        t.color("red")
        t.begin_fill()
        t.forward(400 * min(abs(total_pnl) / 100000, 1))
        t.left(90)
        t.forward(50)
        t.left(90)
        t.forward(400 * min(abs(total_pnl) / 100000, 1))
        t.left(90)
        t.forward(50)
        t.left(90)
        t.end_fill()
        t.penup()
        t.goto(0, 80)
        t.pendown()
        t.color("black")
        t.write(f"Total P&L: ₹{total_pnl:,.2f}", align="center", font=("Arial", 24, "bold"))
    screen.mainloop()

def main_turtle():
    results = main()
    total_pnl = results['total_pnl']
    draw_pnl_bar(total_pnl)

if __name__ == "__main__":
    main_turtle()

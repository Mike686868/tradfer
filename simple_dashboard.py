from flask import Flask, render_template_string
import os
import csv

app = Flask(__name__)

@app.route("/")
def index():
    equity_path = "logs/daily_equity.csv"
    trades_path = "logs/trades.csv"

    # Read CSV files manually without pandas
    equity_data = []
    trades_data = []
    
    if os.path.exists(equity_path):
        with open(equity_path, 'r') as f:
            reader = csv.DictReader(f)
            equity_data = list(reader)
    
    if os.path.exists(trades_path):
        with open(trades_path, 'r') as f:
            reader = csv.DictReader(f)
            trades_data = list(reader)
    
    latest_equity = float(equity_data[-1]["equity"]) if equity_data else 0
    last_trade = trades_data[-1] if trades_data else None
    
    html_template = open("status.html").read()
    return render_template_string(
        html_template,
        equity=latest_equity,
        trades=trades_data,
        last_trade=last_trade,
        chart=None  # No chart in simple version
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 Starting dashboard on http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)

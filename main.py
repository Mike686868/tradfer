import pandas as pd
from flask import Flask, render_template_string
import os, io, base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)

@app.route("/")
def index():
    equity_path = "logs/daily_equity.csv"
    trades_path = "logs/trades.csv"

    equity = pd.read_csv(equity_path) if os.path.exists(equity_path) else None
    trades = pd.read_csv(trades_path) if os.path.exists(trades_path) else None

    latest_equity = equity["equity"].iloc[-1] if equity is not None and not equity.empty else 0
    last_trade = trades.iloc[-1].to_dict() if trades is not None and len(trades) > 0 else None

    chart = None
    if equity is not None and len(equity) > 1:
        plt.figure(figsize=(10, 4))
        
        equity_values = equity["equity"].astype(float)
        timestamps = pd.to_datetime(equity["timestamp"])
        
        plt.plot(timestamps, equity_values, linewidth=2, color='#667eea', marker='o', markersize=4)
        plt.title("Equity Over Time", fontsize=14, fontweight='bold')
        plt.xlabel("Time", fontsize=11)
        plt.ylabel("Equity ($)", fontsize=11)
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3, linestyle='--')
        
        buf = io.BytesIO()
        plt.tight_layout()
        plt.savefig(buf, format="png", dpi=120, bbox_inches='tight')
        buf.seek(0)
        chart = base64.b64encode(buf.read()).decode("utf-8")
        plt.close()

    html_template = open("status.html").read()
    return render_template_string(
        html_template,
        equity=latest_equity,
        trades=trades.to_dict("records") if trades is not None else [],
        last_trade=last_trade,
        chart=chart
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

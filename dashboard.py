import os
import io
import base64
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from flask import Flask, render_template_string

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
        plt.figure(figsize=(6, 3))
        plt.plot(equity["date"], equity["equity"], linewidth=2)
        plt.title("Equity over time")
        plt.xlabel("Date")
        plt.ylabel("€")
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        buf = io.BytesIO()
        plt.tight_layout()
        plt.savefig(buf, format="png", dpi=120)
        buf.seek(0)
        chart = base64.b64encode(buf.read()).decode("utf-8")
        plt.close()

    html_template = open("status.html").read()
    return render_template_string(
        html_template,
        equity=latest_equity,
        trades=(trades.to_dict("records") if trades is not None else []),
        last_trade=last_trade,
        chart=chart,
    )

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))  # standaard 5000
    app.run(host="0.0.0.0", port=port)

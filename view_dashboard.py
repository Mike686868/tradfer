#!/usr/bin/env python3
"""
Simple Trading Dashboard Generator
Reads CSV files and creates a standalone HTML dashboard
"""

import csv
import os
from datetime import datetime
import webbrowser

def read_equity_data():
    """Read equity data from CSV"""
    equity_data = []
    csv_path = 'logs/daily_equity.csv'
    
    if not os.path.exists(csv_path):
        print(f"⚠️  Warning: {csv_path} not found")
        return []
    
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    equity_value = float(row.get('equity', 0))
                    equity_data.append({
                        'date': row.get('date', ''),
                        'equity': equity_value
                    })
                except (ValueError, TypeError):
                    print(f"⚠️  Skipping invalid equity row: {row}")
                    continue
        print(f"✅ Read {len(equity_data)} equity records")
    except Exception as e:
        print(f"❌ Error reading equity data: {e}")
    
    return equity_data

def read_trades_data():
    """Read trades data from CSV"""
    trades = []
    csv_path = 'logs/trades.csv'
    
    if not os.path.exists(csv_path):
        print(f"⚠️  Warning: {csv_path} not found")
        return []
    
    try:
        with open(csv_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    price_value = float(row.get('price', 0))
                    qty_value = float(row.get('qty', 0))
                    trades.append({
                        'timestamp': row.get('ts', ''),
                        'side': row.get('side', ''),
                        'price': price_value,
                        'quantity': qty_value,
                        'note': row.get('note', '')
                    })
                except (ValueError, TypeError):
                    print(f"⚠️  Skipping invalid trade row: {row}")
                    continue
        print(f"✅ Read {len(trades)} trade records")
    except Exception as e:
        print(f"❌ Error reading trades data: {e}")
    
    return trades

def generate_html(equity_data, trades_data):
    """Generate standalone HTML dashboard"""
    
    # Prepare equity chart data
    equity_dates = [item['date'] for item in equity_data]
    equity_values = [item['equity'] for item in equity_data]
    
    # Get latest equity
    latest_equity = equity_values[-1] if equity_values else 10000  # Default start equity
    
    # Calculate P&L
    starting_equity = equity_values[0] if equity_values else 10000
    total_pnl = latest_equity - starting_equity
    pnl_percent = ((total_pnl / starting_equity) * 100) if starting_equity > 0 else 0
    
    # Count buy/sell trades
    buy_trades = sum(1 for t in trades_data if t['side'].lower() == 'buy')
    sell_trades = sum(1 for t in trades_data if t['side'].lower() == 'sell')
    
    # Current position (if last trade is BUY and no matching SELL)
    current_position = None
    if trades_data:
        last_trade = trades_data[-1]
        if last_trade['side'].lower() == 'buy':
            # Check if there's a sell after this buy
            if buy_trades > sell_trades:
                current_position = {
                    'entry_price': last_trade['price'],
                    'entry_time': last_trade['timestamp'],
                    'quantity': last_trade['quantity'],
                }
    
    # Get recent trades (last 10)
    recent_trades = trades_data[-10:] if trades_data else []
    recent_trades.reverse()  # Show newest first
    
    # Generate trade rows HTML
    trade_rows = ""
    for trade in recent_trades:
        side_class = "buy" if trade['side'].lower() == 'buy' else "sell"
        trade_rows += f"""
        <tr>
            <td>{trade['timestamp']}</td>
            <td><span class="badge {side_class}">{trade['side'].upper()}</span></td>
            <td>${trade['price']:.2f}</td>
            <td>{trade['quantity']:.4f}</td>
            <td>{trade['note']}</td>
        </tr>
        """
    
    html_content = f"""<!DOCTYPE html>
<html lang="nl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trading Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        .header h1 {{
            color: #333;
            font-size: 32px;
            margin-bottom: 10px;
        }}
        
        .header p {{
            color: #666;
            font-size: 14px;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .stat-label {{
            color: #888;
            font-size: 14px;
            margin-bottom: 8px;
        }}
        
        .stat-value {{
            color: #333;
            font-size: 32px;
            font-weight: bold;
        }}
        
        .chart-container {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }}
        
        .chart-container h2 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 20px;
        }}
        
        .trades-table {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        
        .trades-table h2 {{
            color: #333;
            margin-bottom: 20px;
            font-size: 20px;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        
        th {{
            background: #f8f9fa;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            color: #555;
            border-bottom: 2px solid #dee2e6;
        }}
        
        td {{
            padding: 12px;
            border-bottom: 1px solid #e9ecef;
            color: #333;
        }}
        
        tr:hover {{
            background: #f8f9fa;
        }}
        
        .badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }}
        
        .badge.buy {{
            background: #d4edda;
            color: #155724;
        }}
        
        .badge.sell {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .no-data {{
            text-align: center;
            padding: 40px;
            color: #999;
        }}
        
        .refresh-time {{
            text-align: center;
            color: white;
            margin-top: 20px;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Adyen Trading Bot Dashboard</h1>
            <p>24/7 Automated Trading | 2x Leverage | Paper Trading</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-label">Huidige Equity</div>
                <div class="stat-value" style="color: {'#28a745' if total_pnl >= 0 else '#dc3545'}">${latest_equity:,.2f}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Totaal P&L</div>
                <div class="stat-value" style="color: {'#28a745' if total_pnl >= 0 else '#dc3545'}">
                    {'+' if total_pnl >= 0 else ''}${total_pnl:,.2f} ({pnl_percent:+.2f}%)
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Totaal Trades</div>
                <div class="stat-value">{len(trades_data)}</div>
                <div style="margin-top: 8px; font-size: 14px; color: #666;">
                    🟢 {buy_trades} Buy | 🔴 {sell_trades} Sell
                </div>
            </div>
            <div class="stat-card">
                <div class="stat-label">{'Huidige Positie' if current_position else 'Status'}</div>
                <div class="stat-value" style="font-size: {'24px' if current_position else '20px'}; color: {'#28a745' if current_position else '#666'}">
                    {f"${current_position['entry_price']:.2f}" if current_position else "Geen Positie"}
                </div>
                {f'<div style="margin-top: 8px; font-size: 14px; color: #666;">Qty: {current_position["quantity"]:.4f}</div>' if current_position else ''}
            </div>
        </div>
        
        <div class="chart-container">
            <h2>Equity Ontwikkeling</h2>
            <canvas id="equityChart"></canvas>
        </div>
        
        <div class="trades-table">
            <h2>Recente Trades</h2>
            <table>
                <thead>
                    <tr>
                        <th>Tijd</th>
                        <th>Type</th>
                        <th>Prijs</th>
                        <th>Hoeveelheid</th>
                        <th>Notitie</th>
                    </tr>
                </thead>
                <tbody>
                    {trade_rows if trade_rows else '<tr><td colspan="5" class="no-data">Geen trades gevonden</td></tr>'}
                </tbody>
            </table>
        </div>
        
        <div class="refresh-time">
            Gegenereerd op: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
    
    <script>
        // Equity Chart
        const ctx = document.getElementById('equityChart').getContext('2d');
        new Chart(ctx, {{
            type: 'line',
            data: {{
                labels: {equity_dates},
                datasets: [{{
                    label: 'Equity ($)',
                    data: {equity_values},
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: true,
                plugins: {{
                    legend: {{
                        display: false
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: false,
                        ticks: {{
                            callback: function(value) {{
                                return '$' + value.toLocaleString();
                            }}
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
    
    return html_content

def main():
    """Main function"""
    print("🚀 Trading Dashboard Generator")
    print("=" * 50)
    
    # Read data
    equity_data = read_equity_data()
    trades_data = read_trades_data()
    
    # Generate HTML
    html = generate_html(equity_data, trades_data)
    
    # Save HTML file
    output_path = 'dashboard.html'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ Dashboard gegenereerd: {output_path}")
    print("\n📖 Open het bestand in je browser om het dashboard te zien")
    
    # Try to open in browser
    try:
        full_path = os.path.abspath(output_path)
        webbrowser.open(f'file://{full_path}')
        print("🌐 Dashboard geopend in browser!")
    except Exception as e:
        print(f"⚠️  Kon browser niet automatisch openen: {e}")
        print(f"   Open handmatig: file://{os.path.abspath(output_path)}")

if __name__ == '__main__':
    main()

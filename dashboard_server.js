const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = 5000;

const readCSV = (filePath) => {
  if (!fs.existsSync(filePath)) return [];
  const content = fs.readFileSync(filePath, 'utf-8');
  const lines = content.trim().split('\n');
  if (lines.length <= 1) return [];
  const headers = lines[0].split(',');
  return lines.slice(1).map(line => {
    const values = line.split(',');
    return headers.reduce((obj, header, i) => {
      obj[header] = values[i];
      return obj;
    }, {});
  });
};

const server = http.createServer((req, res) => {
  if (req.url === '/' || req.url === '/dashboard') {
    const equityData = readCSV('logs/daily_equity.csv');
    const tradesData = readCSV('logs/trades.csv');
    const latestEquity = equityData.length > 0 ? equityData[equityData.length - 1].equity : '0';
    const lastTrade = tradesData.length > 0 ? tradesData[tradesData.length - 1] : null;

    const html = `
<!DOCTYPE html>
<html>
<head>
    <title>Trading Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }
        .metric { background: #e8f5e9; padding: 20px; border-radius: 8px; margin: 20px 0; }
        .metric h2 { margin: 0; color: #2e7d32; font-size: 48px; }
        .metric p { margin: 5px 0 0 0; color: #666; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th { background: #4CAF50; color: white; padding: 12px; text-align: left; }
        td { padding: 10px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f5f5f5; }
        .last-trade { background: #fff3e0; padding: 15px; border-radius: 8px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Trading Dashboard</h1>
        
        <div class="metric">
            <h2>$${latestEquity}</h2>
            <p>Current Equity</p>
        </div>

        ${lastTrade ? `
        <div class="last-trade">
            <h3>🔔 Last Trade</h3>
            <p><strong>${lastTrade.side}</strong> ${lastTrade.qty} @ $${lastTrade.price}</p>
            <p><small>${lastTrade.ts} - ${lastTrade.note || ''}</small></p>
        </div>
        ` : ''}

        <h3>📈 Trade History (${tradesData.length} trades)</h3>
        <table>
            <thead>
                <tr>
                    <th>Timestamp</th>
                    <th>Side</th>
                    <th>Price</th>
                    <th>Quantity</th>
                    <th>Note</th>
                </tr>
            </thead>
            <tbody>
                ${tradesData.map(trade => `
                    <tr>
                        <td>${trade.ts}</td>
                        <td>${trade.side}</td>
                        <td>$${trade.price}</td>
                        <td>${trade.qty}</td>
                        <td>${trade.note || '-'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>

        <p style="margin-top: 30px; color: #666; text-align: center;">
            Last updated: ${new Date().toLocaleString()} | 
            <a href="/">Refresh</a>
        </p>
    </div>
</body>
</html>
    `;

    res.writeHead(200, { 'Content-Type': 'text/html' });
    res.end(html);
  } else {
    res.writeHead(404);
    res.end('Not found');
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`✅ DASHBOARD RUNNING: http://0.0.0.0:${PORT}`);
  console.log(`🌐 PUBLIC URL: https://workspace.michielsteyn.repl.co`);
});

import os
import json
from datetime import datetime
from flask import Flask, render_template_string, jsonify

app = Flask(__name__)

# HTML Template for Dashboard
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>🤖 Quotex Trading Bot - LIVE</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #fff;
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 40px; padding: 20px; }
        .header h1 { 
            font-size: 2.8rem; 
            margin-bottom: 10px;
            background: linear-gradient(90deg, #22c55e, #3b82f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .status-badge {
            display: inline-block;
            background: #22c55e;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        .cards { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px; 
            margin-bottom: 40px;
        }
        .card {
            background: rgba(30, 41, 59, 0.8);
            border-radius: 15px;
            padding: 25px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            transition: transform 0.3s, border-color 0.3s;
        }
        .card:hover {
            transform: translateY(-5px);
            border-color: #22c55e;
        }
        .card h3 { 
            color: #94a3b8; 
            margin-bottom: 15px;
            font-size: 1.1rem;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .card-value {
            font-size: 2.5rem;
            font-weight: bold;
            margin: 10px 0;
        }
        .card.trading .card-value { color: #22c55e; }
        .card.account .card-value { color: #f59e0b; }
        .card.signals .card-value { color: #8b5cf6; }
        .card.pairs .card-value { color: #3b82f6; }
        .trading-pairs {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
        }
        .pair-badge {
            background: rgba(59, 130, 246, 0.2);
            border: 1px solid #3b82f6;
            padding: 8px 15px;
            border-radius: 10px;
            font-size: 0.9rem;
        }
        .footer {
            text-align: center;
            margin-top: 50px;
            padding-top: 20px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
            color: #94a3b8;
        }
        .time-display {
            font-size: 1.2rem;
            color: #22c55e;
            margin: 20px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 QUOTEX TRADING BOT</h1>
            <p>Running 24/7 on Render.com • Professional Forex & Crypto Signals</p>
            <div class="status-badge">✅ ACTIVE</div>
        </div>

        <div class="time-display" id="currentTime">
            Loading time...
        </div>

        <div class="cards">
            <div class="card trading">
                <h3>📈 TRADING STATUS</h3>
                <div class="card-value" id="tradingStatus">ACTIVE</div>
                <p>Hours: 11:00 - 18:00 CAT</p>
                <p>Next signal: <span id="nextSignal">Soon</span></p>
            </div>

            <div class="card account">
                <h3>💰 ACCOUNT BALANCE</h3>
                <div class="card-value">$12.23</div>
                <p>Position: $1.00</p>
                <p>Daily Trades: 0/20</p>
            </div>

            <div class="card signals">
                <h3>📡 SIGNALS TODAY</h3>
                <div class="card-value" id="signalCount">0</div>
                <p>Accuracy: 95%+</p>
                <p>Last signal: <span id="lastSignal">None yet</span></p>
            </div>

            <div class="card pairs">
                <h3>📊 TRADING PAIRS</h3>
                <div class="card-value">8 pairs</div>
                <div class="trading-pairs">
                    <span class="pair-badge">EUR/USD</span>
                    <span class="pair-badge">GBP/USD</span>
                    <span class="pair-badge">USD/JPY</span>
                    <span class="pair-badge">BTC/USD</span>
                    <span class="pair-badge">ETH/USD</span>
                    <span class="pair-badge">XAU/USD</span>
                </div>
            </div>
        </div>

        <div class="card">
            <h3>🚀 BOT FEATURES</h3>
            <ul style="list-style: none; line-height: 2;">
                <li>✅ SMC/ICT Order Blocks & FVG Analysis</li>
                <li>✅ Multi-Timeframe (1m/5m/15m) Confirmation</li>
                <li>✅ EMA 200 + RSI 14 + Bollinger Bands</li>
                <li>✅ 95%+ Confidence Required for Entry</li>
                <li>✅ Prepare Alerts for All Signals</li>
                <li>✅ Auto-trading during 11:00-18:00 CAT</li>
            </ul>
        </div>

        <div class="footer">
            <p>🌐 Hosted on <a href="https://render.com" style="color: #3b82f6;">Render.com</a> • Always Free Tier</p>
            <p>🤖 Telegram Bot: @quotex_signals_bot • Updates every minute</p>
            <p style="margin-top: 10px; font-size: 0.9rem;">© 2024 Quotex Trading Bot • All trading involves risk</p>
        </div>
    </div>

    <script>
        // Update time every second
        function updateTime() {
            const now = new Date();
            const timeStr = now.toLocaleTimeString('en-US', { 
                hour12: false,
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit'
            });
            const dateStr = now.toLocaleDateString('en-US', {
                weekday: 'long',
                year: 'numeric',
                month: 'long',
                day: 'numeric'
            });
            document.getElementById('currentTime').innerHTML = 
                `🕒 ${dateStr} • ${timeStr} CAT`;
            
            // Update trading status based on CAT hours (11-18)
            const catHour = (now.getUTCHours() + 2) % 24; // Approx CAT = UTC+2
            const isTradingHours = catHour >= 11 && catHour < 18;
            document.getElementById('tradingStatus').innerHTML = 
                isTradingHours ? '🟢 ACTIVE' : '🔴 CLOSED';
            document.getElementById('tradingStatus').style.color = 
                isTradingHours ? '#22c55e' : '#ef4444';
        }
        
        // Update signal count (simulated)
        let signalCount = 0;
        function updateSignals() {
            // This would be fetched from API in real implementation
            const now = new Date();
            const catHour = (now.getUTCHours() + 2) % 24;
            if (catHour >= 11 && catHour < 18) {
                // Randomly increment during trading hours
                if (Math.random() < 0.01) { // 1% chance per call
                    signalCount++;
                    document.getElementById('signalCount').innerHTML = signalCount;
                    document.getElementById('lastSignal').innerHTML = 
                        now.toLocaleTimeString('en-US', {hour12: false, hour: '2-digit', minute: '2-digit'});
                }
            }
        }
        
        // Initial calls
        updateTime();
        updateSignals();
        
        // Set intervals
        setInterval(updateTime, 1000);
        setInterval(updateSignals, 30000); // Check every 30 seconds
        
        // Auto-refresh page every 5 minutes
        setTimeout(() => location.reload(), 300000);
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/status')
def api_status():
    return jsonify({
        'status': 'running',
        'server_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'trading_hours': '11:00-18:00 CAT',
        'balance': 12.23,
        'signals_today': 0,
        'uptime': 'Just started'
    })

@app.route('/health')
def health():
    return 'OK', 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port, debug=False)

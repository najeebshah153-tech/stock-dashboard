from flask import Flask, render_template_string, request
import yfinance as yf
import plotly.graph_objects as go
import plotly.utils
import json

app = Flask(__name__)

STOCKS = {
    "OGDCL": "OGDC.KA",
    "HBL": "HBL.KA",
    "Lucky Cement": "LUCK.KA"
}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Pakistan Stock Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body { font-family: Arial; background: #0f172a; color: white; margin: 0; padding: 20px; }
        h1 { text-align: center; color: #38bdf8; }
        .card { background: #1e293b; border-radius: 12px; padding: 20px; margin: 20px 0; }
        .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin: 20px 0; }
        .stat { background: #0f172a; border-radius: 8px; padding: 15px; text-align: center; }
        .stat h3 { color: #94a3b8; font-size: 13px; margin: 0 0 8px 0; }
        .stat p { font-size: 22px; font-weight: bold; margin: 0; color: #38bdf8; }
        select { background: #1e293b; color: white; border: 1px solid #38bdf8;
                 padding: 8px 15px; border-radius: 8px; font-size: 15px; cursor: pointer; }
        label { color: #94a3b8; margin-right: 10px; }
    </style>
</head>
<body>
    <h1>📈 Pakistan Stock Analysis Dashboard</h1>

    <div class="card">
        <label>Select Stock:</label>
        <select onchange="window.location.href='/?stock='+this.value">
            {% for name, ticker in stocks.items() %}
            <option value="{{ ticker }}" {% if ticker == selected %}selected{% endif %}>{{ name }}</option>
            {% endfor %}
        </select>
    </div>

    <div class="grid">
        <div class="stat"><h3>Current Price</h3><p>{{ current_price }}</p></div>
        <div class="stat"><h3>Daily Return</h3><p>{{ daily_return }}</p></div>
        <div class="stat"><h3>Volatility (30d)</h3><p>{{ volatility }}</p></div>
    </div>

    <div class="card">
        <div id="price-chart"></div>
    </div>

    <div class="card">
        <div id="volume-chart"></div>
    </div>

    <script>
        var priceChart = {{ price_chart | safe }};
        var volumeChart = {{ volume_chart | safe }};
        Plotly.newPlot('price-chart', priceChart.data, priceChart.layout);
        Plotly.newPlot('volume-chart', volumeChart.data, volumeChart.layout);
    </script>
</body>
</html>
"""

@app.route("/")
def index():
    selected = request.args.get("stock", "OGDC.KA")

    df = yf.download(selected, period="6mo", interval="1d", progress=False)

    close = df["Close"].squeeze()
    volume = df["Volume"].squeeze()
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    daily_return = close.pct_change()

    current_price = f"PKR {float(close.iloc[-1]):.2f}"
    daily_ret_val = f"{float(daily_return.iloc[-1]) * 100:.2f}%"
    volatility = f"{float(daily_return.std()) * 100:.2f}%"

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=df.index, y=close, name="Price", line=dict(color="#38bdf8")))
    fig1.add_trace(go.Scatter(x=df.index, y=ma20, name="MA20", line=dict(color="#f59e0b", dash="dash")))
    fig1.add_trace(go.Scatter(x=df.index, y=ma50, name="MA50", line=dict(color="#ef4444", dash="dash")))
    fig1.update_layout(title="Price & Moving Averages", paper_bgcolor="#1e293b", plot_bgcolor="#1e293b",
                       font=dict(color="white"), legend=dict(bgcolor="#0f172a"))

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=df.index, y=volume, name="Volume", marker_color="#38bdf8"))
    fig2.update_layout(title="Trading Volume", paper_bgcolor="#1e293b", plot_bgcolor="#1e293b",
                       font=dict(color="white"))

    return render_template_string(HTML,
        stocks=STOCKS, selected=selected,
        current_price=current_price, daily_return=daily_ret_val, volatility=volatility,
        price_chart=json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder),
        volume_chart=json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder))

if __name__ == "__main__":
    app.run(debug=True)
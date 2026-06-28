from flask import Flask, render_template_string, request
import yfinance as yf
import plotly.graph_objects as go
import plotly.utils
import json

app = Flask(__name__)

STOCKS = {
    "OGDCL": "OGDC.KA",
    "HBL": "HBL.KA",
    "Lucky Cement": "LUCK.KA",
    "MCB Bank": "MCB.KA",
    "Engro Corp": "ENGRO.KA"
}

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StockIQ Pakistan</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Inter', sans-serif; background: #09090b; color: #fff; min-height: 100vh; }

        /* NAVBAR */
        nav { display: flex; justify-content: space-between; align-items: center; padding: 18px 40px; border-bottom: 1px solid #27272a; background: rgba(9,9,11,0.97); position: sticky; top: 0; z-index: 100; backdrop-filter: blur(10px); }
        .nav-logo { font-size: 20px; font-weight: 800; background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .nav-links { display: flex; gap: 30px; list-style: none; }
        .nav-links a { color: #a1a1aa; text-decoration: none; font-size: 14px; font-weight: 500; transition: color 0.2s; }
        .nav-links a:hover { color: #fff; }
        .nav-right { display: flex; gap: 12px; align-items: center; }
        .nav-badge { background: linear-gradient(135deg, #38bdf8, #818cf8); color: #000; padding: 8px 18px; border-radius: 8px; font-size: 13px; font-weight: 700; }
        .btn-signin { background: #18181b; border: 1px solid #27272a; color: #fff; padding: 8px 16px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer; transition: border-color 0.2s; font-family: 'Inter', sans-serif; }
        .btn-signin:hover { border-color: #38bdf8; }
        .user-info { display: flex; align-items: center; gap: 10px; }
        .user-avatar { width: 32px; height: 32px; border-radius: 50%; background: linear-gradient(135deg, #38bdf8, #818cf8); display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; color: #000; }
        .user-name { font-size: 13px; color: #a1a1aa; }
        .btn-signout { background: transparent; border: 1px solid #27272a; color: #71717a; padding: 6px 12px; border-radius: 8px; font-size: 12px; cursor: pointer; transition: all 0.2s; font-family: 'Inter', sans-serif; }
        .btn-signout:hover { border-color: #ef4444; color: #ef4444; }

        /* MODAL */
        .modal-overlay { display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.8); z-index: 1000; align-items: center; justify-content: center; backdrop-filter: blur(4px); }
        .modal-overlay.active { display: flex; }
        .modal { background: #18181b; border: 1px solid #27272a; border-radius: 20px; padding: 40px; width: 100%; max-width: 420px; position: relative; animation: fadeUp 0.3s ease; }
        .modal-close { position: absolute; top: 16px; right: 20px; background: none; border: none; color: #71717a; font-size: 22px; cursor: pointer; }
        .modal-close:hover { color: #fff; }
        .modal h2 { font-size: 24px; font-weight: 800; margin-bottom: 6px; }
        .modal h2 span { background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .modal p { color: #71717a; font-size: 14px; margin-bottom: 28px; line-height: 1.6; }
        .modal-tabs { display: flex; gap: 8px; margin-bottom: 24px; background: #09090b; padding: 4px; border-radius: 10px; }
        .modal-tab { flex: 1; padding: 8px; border: none; background: transparent; color: #71717a; font-size: 13px; font-weight: 600; cursor: pointer; border-radius: 8px; transition: all 0.2s; font-family: 'Inter', sans-serif; }
        .modal-tab.active { background: #27272a; color: #fff; }
        .form-group { margin-bottom: 16px; }
        .form-group label { display: block; color: #a1a1aa; font-size: 12px; font-weight: 600; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.5px; }
        .form-group input { width: 100%; background: #09090b; border: 1px solid #27272a; color: #fff; padding: 12px 16px; border-radius: 10px; font-size: 14px; font-family: 'Inter', sans-serif; outline: none; transition: border-color 0.2s; }
        .form-group input:focus { border-color: #38bdf8; }
        .btn-primary { width: 100%; background: linear-gradient(135deg, #38bdf8, #818cf8); color: #000; border: none; padding: 13px; border-radius: 10px; font-size: 14px; font-weight: 700; cursor: pointer; font-family: 'Inter', sans-serif; margin-bottom: 12px; transition: opacity 0.2s; }
        .btn-primary:hover { opacity: 0.9; }
        .modal-error { background: #1c0a0a; border: 1px solid #7f1d1d; color: #fca5a5; padding: 10px 14px; border-radius: 8px; font-size: 13px; margin-bottom: 16px; display: none; }
        .modal-error.show { display: block; }
        .modal-success { background: #0a1c0a; border: 1px solid #14532d; color: #86efac; padding: 10px 14px; border-radius: 8px; font-size: 13px; margin-bottom: 16px; display: none; }
        .modal-success.show { display: block; }

        /* HERO */
        .hero { text-align: center; padding: 80px 20px 60px; background: radial-gradient(ellipse at top, #0f172a 0%, #09090b 70%); border-bottom: 1px solid #27272a; position: relative; overflow: hidden; }
        .hero::before { content: ''; position: absolute; width: 600px; height: 600px; background: radial-gradient(circle, rgba(56,189,248,0.07) 0%, transparent 70%); top: -100px; left: 50%; transform: translateX(-50%); pointer-events: none; }
        .hero-badge { display: inline-block; background: #18181b; border: 1px solid #27272a; color: #38bdf8; padding: 6px 16px; border-radius: 999px; font-size: 12px; font-weight: 600; margin-bottom: 24px; }
        .hero h1 { font-size: 54px; font-weight: 800; line-height: 1.1; letter-spacing: -2px; margin-bottom: 16px; }
        .hero h1 span { background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .hero p { color: #71717a; font-size: 18px; max-width: 540px; margin: 0 auto 40px; line-height: 1.7; }
        .hero-tags { display: flex; justify-content: center; gap: 12px; flex-wrap: wrap; margin-bottom: 32px; }
        .hero-tag { background: #18181b; border: 1px solid #27272a; color: #a1a1aa; padding: 6px 14px; border-radius: 999px; font-size: 12px; font-weight: 500; }
        .hero-cta { display: flex; justify-content: center; gap: 12px; }
        .btn-hero-primary { background: linear-gradient(135deg, #38bdf8, #818cf8); color: #000; border: none; padding: 14px 28px; border-radius: 10px; font-size: 15px; font-weight: 700; cursor: pointer; font-family: 'Inter', sans-serif; }
        .btn-hero-secondary { background: #18181b; border: 1px solid #27272a; color: #fff; padding: 14px 28px; border-radius: 10px; font-size: 15px; font-weight: 600; cursor: pointer; font-family: 'Inter', sans-serif; }

        /* STATS BAR */
        .stats-bar { display: flex; justify-content: center; gap: 60px; padding: 36px 20px; border-bottom: 1px solid #27272a; background: #0c0c0e; }
        .stat-item { text-align: center; }
        .stat-item h3 { font-size: 30px; font-weight: 800; background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .stat-item p { color: #71717a; font-size: 12px; margin-top: 4px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }

        /* CONTAINER */
        .container { max-width: 1150px; margin: 0 auto; padding: 50px 20px; }
        .section-title { font-size: 13px; font-weight: 600; color: #38bdf8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 16px; }

        /* FAVOURITES */
        .favourites-section { background: linear-gradient(135deg, #0f172a, #18181b); border: 1px solid #27272a; border-radius: 16px; padding: 28px; margin-bottom: 30px; display: none; }
        .favourites-section.show { display: block; }
        .fav-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
        .fav-header h3 { font-size: 16px; font-weight: 700; }
        .fav-list { display: flex; gap: 12px; flex-wrap: wrap; }
        .fav-chip { background: #09090b; border: 1px solid #27272a; border-radius: 10px; padding: 10px 16px; display: flex; align-items: center; gap: 10px; cursor: pointer; transition: border-color 0.2s; }
        .fav-chip:hover { border-color: #38bdf8; }
        .fav-chip span { font-size: 13px; font-weight: 600; color: #e4e4e7; }
        .fav-remove { background: none; border: none; color: #52525b; cursor: pointer; font-size: 16px; line-height: 1; padding: 0; }
        .fav-remove:hover { color: #ef4444; }
        .fav-empty { color: #52525b; font-size: 14px; }

        /* SELECTOR */
        .selector-card { background: #18181b; border: 1px solid #27272a; border-radius: 16px; padding: 24px 28px; margin-bottom: 30px; display: flex; align-items: center; gap: 20px; flex-wrap: wrap; }
        .selector-card label { color: #a1a1aa; font-size: 14px; font-weight: 500; }
        select { background: #09090b; color: white; border: 1px solid #38bdf8; padding: 10px 18px; border-radius: 10px; font-size: 15px; font-family: 'Inter', sans-serif; cursor: pointer; outline: none; }
        .btn-fav { background: #18181b; border: 1px solid #27272a; color: #a1a1aa; padding: 10px 16px; border-radius: 10px; font-size: 13px; font-weight: 600; cursor: pointer; font-family: 'Inter', sans-serif; transition: all 0.2s; }
        .btn-fav:hover { border-color: #f59e0b; color: #f59e0b; }
        .btn-fav.saved { border-color: #f59e0b; color: #f59e0b; background: #1c1200; }
        .selector-desc { color: #52525b; font-size: 13px; margin-left: auto; }

        /* KPI CARDS */
        .kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 16px; }
        .kpi-card { background: #18181b; border: 1px solid #27272a; border-radius: 16px; padding: 24px; transition: border-color 0.2s, transform 0.2s; position: relative; overflow: hidden; }
        .kpi-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px; background: linear-gradient(90deg, #38bdf8, #818cf8); opacity: 0; transition: opacity 0.2s; }
        .kpi-card:hover { border-color: #38bdf8; transform: translateY(-3px); }
        .kpi-card:hover::before { opacity: 1; }
        .kpi-icon { font-size: 22px; margin-bottom: 12px; }
        .kpi-label { color: #71717a; font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.8px; margin-bottom: 8px; }
        .kpi-value { font-size: 26px; font-weight: 800; background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .kpi-sub { color: #52525b; font-size: 12px; margin-top: 6px; }

        /* STATS CARDS */
        .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 30px; }
        .stats-card { background: #18181b; border: 1px solid #27272a; border-radius: 14px; padding: 18px 20px; display: flex; justify-content: space-between; align-items: center; transition: border-color 0.2s; }
        .stats-card:hover { border-color: #38bdf8; }
        .stats-card-label { color: #71717a; font-size: 12px; font-weight: 500; }
        .stats-card-value { color: #e4e4e7; font-size: 15px; font-weight: 700; }

        /* CHARTS */
        .chart-card { background: #18181b; border: 1px solid #27272a; border-radius: 16px; padding: 24px; margin-bottom: 20px; transition: border-color 0.2s; }
        .chart-card:hover { border-color: #38bdf8; }
        .chart-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; padding-bottom: 14px; border-bottom: 1px solid #27272a; }
        .chart-title { font-size: 15px; font-weight: 600; color: #e4e4e7; }
        .chart-badge { background: #0f172a; border: 1px solid #1e3a5f; color: #38bdf8; padding: 4px 10px; border-radius: 6px; font-size: 11px; font-weight: 600; }

        /* ABOUT */
        .about-section { background: linear-gradient(135deg, #0f172a, #18181b); border: 1px solid #27272a; border-radius: 16px; padding: 36px; margin-bottom: 20px; }
        .about-section h2 { font-size: 22px; font-weight: 700; margin-bottom: 12px; }
        .about-section h2 span { background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .about-section p { color: #71717a; font-size: 14px; line-height: 1.8; margin-bottom: 20px; }
        .about-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
        .about-item { background: #09090b; border-radius: 12px; padding: 16px; border: 1px solid #27272a; }
        .about-item h4 { color: #38bdf8; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
        .about-item p { color: #71717a; font-size: 12px; line-height: 1.6; margin: 0; }

        /* FOOTER */
        footer { border-top: 1px solid #27272a; padding: 40px; text-align: center; color: #52525b; font-size: 13px; }
        footer span { background: linear-gradient(135deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight: 600; }

        @keyframes fadeUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .hero, .kpi-card, .chart-card { animation: fadeUp 0.5s ease forwards; }
    </style>
</head>
<body>

    <!-- SIGN IN MODAL -->
    <div class="modal-overlay" id="authModal">
        <div class="modal">
            <button class="modal-close" onclick="closeModal()">×</button>
            <h2>Welcome to <span>StockIQ</span></h2>
            <p>Create a free account to save your favourite stocks and access your personal dashboard — no subscription needed.</p>
            <div class="modal-tabs">
                <button class="modal-tab active" onclick="switchTab('signin')">Sign In</button>
                <button class="modal-tab" onclick="switchTab('signup')">Create Account</button>
            </div>
            <div class="modal-error" id="authError"></div>
            <div class="modal-success" id="authSuccess"></div>
            <div class="form-group" id="nameGroup" style="display:none;">
                <label>Your Name</label>
                <input type="text" id="authName" placeholder="e.g. Najeeb">
            </div>
            <div class="form-group">
                <label>Email Address</label>
                <input type="email" id="authEmail" placeholder="najeeb@email.com">
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" id="authPassword" placeholder="••••••••">
            </div>
            <button class="btn-primary" id="authBtn" onclick="handleAuth()">Sign In</button>
        </div>
    </div>

    <!-- NAVBAR -->
    <nav>
        <div class="nav-logo">📈 StockIQ Pakistan</div>
        <ul class="nav-links">
            <li><a href="#">Dashboard</a></li>
            <li><a href="#">Markets</a></li>
            <li><a href="#">Analysis</a></li>
        </ul>
        <div class="nav-right">
            <div id="navGuest">
                <button class="btn-signin" onclick="openModal()">Sign In / Register</button>
            </div>
            <div id="navUser" style="display:none;">
                <div class="user-info">
                    <div class="user-avatar" id="userAvatar">N</div>
                    <span class="user-name" id="userName"></span>
                    <button class="btn-signout" onclick="signOut()">Sign Out</button>
                </div>
            </div>
            <div class="nav-badge">🟢 PSX Live</div>
        </div>
    </nav>

    <!-- HERO -->
    <div class="hero">
        <div class="hero-badge">🇵🇰 Pakistan Stock Exchange — Real-Time Analytics</div>
        <h1>Smart Stock Analysis<br>for <span>Pakistani Investors</span></h1>
        <p>Track real-time prices, moving averages, trading volume, and key financial metrics. Sign up free to save your favourite stocks.</p>
        <div class="hero-tags">
            <span class="hero-tag">📊 Price Trends</span>
            <span class="hero-tag">📉 Moving Averages</span>
            <span class="hero-tag">💹 52-Week Range</span>
            <span class="hero-tag">🏦 Market Cap</span>
            <span class="hero-tag">⭐ Save Favourites</span>
        </div>
        <div class="hero-cta">
            <button class="btn-hero-primary" onclick="openModal()">⭐ Create Free Account</button>
            <button class="btn-hero-secondary" onclick="document.querySelector('.container').scrollIntoView({behavior:'smooth'})">View Dashboard ↓</button>
        </div>
    </div>

    <!-- STATS BAR -->
    <div class="stats-bar">
        <div class="stat-item"><h3>5+</h3><p>PSX Companies</p></div>
        <div class="stat-item"><h3>6mo</h3><p>Historical Data</p></div>
        <div class="stat-item"><h3>8+</h3><p>Financial Metrics</p></div>
        <div class="stat-item"><h3>Live</h3><p>Market Prices</p></div>
        <div class="stat-item"><h3>Free</h3><p>No Paywalls</p></div>
    </div>

    <div class="container">

        <!-- FAVOURITES SECTION -->
        <div class="favourites-section" id="favouritesSection">
            <div class="fav-header">
                <h3>⭐ Your Favourite Stocks</h3>
            </div>
            <div class="fav-list" id="favList"></div>
        </div>

        <!-- SELECTOR -->
        <div class="section-title">Select Company</div>
        <div class="selector-card">
            <label>🏢 Company:</label>
            <select id="stockSelect" onchange="window.location.href='/?stock='+this.value">
                {% for name, ticker in stocks.items() %}
                <option value="{{ ticker }}" {% if ticker == selected %}selected{% endif %}>{{ name }}</option>
                {% endfor %}
            </select>
            <button class="btn-fav" id="favBtn" onclick="toggleFavourite()">⭐ Save to Favourites</button>
            <span class="selector-desc">Data from Yahoo Finance · Refresh to update</span>
        </div>

        <!-- KPI CARDS -->
        <div class="section-title">Live Price Metrics</div>
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-icon">💰</div>
                <div class="kpi-label">Current Price</div>
                <div class="kpi-value">{{ current_price }}</div>
                <div class="kpi-sub">Pakistani Rupee (PKR)</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-icon">📈</div>
                <div class="kpi-label">Daily Return</div>
                <div class="kpi-value">{{ daily_return }}</div>
                <div class="kpi-sub">vs previous close</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-icon">⚡</div>
                <div class="kpi-label">Volatility (30d)</div>
                <div class="kpi-value">{{ volatility }}</div>
                <div class="kpi-sub">Std deviation of daily returns</div>
            </div>
        </div>

        <!-- STATS CARDS -->
        <div class="section-title" style="margin-top:10px;">Fundamental & Range Data</div>
        <div class="stats-grid">
            <div class="stats-card"><span class="stats-card-label">📅 52-Week High</span><span class="stats-card-value">{{ week_high }}</span></div>
            <div class="stats-card"><span class="stats-card-label">📅 52-Week Low</span><span class="stats-card-value">{{ week_low }}</span></div>
            <div class="stats-card"><span class="stats-card-label">🏦 Market Cap</span><span class="stats-card-value">{{ market_cap }}</span></div>
            <div class="stats-card"><span class="stats-card-label">📊 P/E Ratio</span><span class="stats-card-value">{{ pe_ratio }}</span></div>
            <div class="stats-card"><span class="stats-card-label">💵 Dividend Yield</span><span class="stats-card-value">{{ dividend_yield }}</span></div>
            <div class="stats-card"><span class="stats-card-label">📦 Avg Volume</span><span class="stats-card-value">{{ avg_volume }}</span></div>
        </div>

        <!-- CHARTS -->
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">📊 Price Trend & Moving Averages</div>
                <div class="chart-badge">6 Month View</div>
            </div>
            <div id="price-chart"></div>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <div class="chart-title">📦 Trading Volume</div>
                <div class="chart-badge">Daily Volume</div>
            </div>
            <div id="volume-chart"></div>
        </div>

        <!-- ABOUT -->
        <div class="about-section">
            <h2>How to Read This <span>Dashboard</span></h2>
            <p>This dashboard provides real-time financial analysis for PSX-listed companies. Use it to understand price trends, identify support/resistance levels, and evaluate fundamental strength.</p>
            <div class="about-grid">
                <div class="about-item"><h4>📉 Moving Averages</h4><p>MA20 and MA50 show short and long term trends. When price crosses above MA50, it signals bullish momentum.</p></div>
                <div class="about-item"><h4>💹 52-Week Range</h4><p>Shows highest and lowest price in the past year. A stock near its 52-week high shows strong momentum.</p></div>
                <div class="about-item"><h4>📊 P/E Ratio</h4><p>Price-to-Earnings shows how much investors pay per rupee of earnings. Lower P/E may indicate undervaluation.</p></div>
            </div>
        </div>

    </div>

    <footer>
        <p>Built by <span>Najeeb Shah</span> · BS FinTech · FAST NUCES Karachi · 2026</p>
        <p style="margin-top:8px;">Data sourced from Yahoo Finance · For educational & research purposes only</p>
    </footer>

    <script>
        const stockNames = {{ stocks | tojson }};
        const currentStock = "{{ selected }}";
        let currentTab = 'signin';

        // ======= USER SYSTEM (localStorage) =======
        function getUsers() { return JSON.parse(localStorage.getItem('stockiq_users') || '{}'); }
        function saveUsers(u) { localStorage.setItem('stockiq_users', JSON.stringify(u)); }
        function getCurrentUser() { return JSON.parse(localStorage.getItem('stockiq_current') || 'null'); }
        function setCurrentUser(u) { localStorage.setItem('stockiq_current', JSON.stringify(u)); }
        function getFavourites() {
            const user = getCurrentUser();
            if (!user) return [];
            const users = getUsers();
            return (users[user.email] && users[user.email].favourites) || [];
        }
        function saveFavourites(favs) {
            const user = getCurrentUser();
            if (!user) return;
            const users = getUsers();
            if (users[user.email]) { users[user.email].favourites = favs; saveUsers(users); }
        }

        // ======= AUTH UI =======
        function openModal() { document.getElementById('authModal').classList.add('active'); }
        function closeModal() { document.getElementById('authModal').classList.remove('active'); clearMessages(); }
        function switchTab(tab) {
            currentTab = tab;
            document.querySelectorAll('.modal-tab').forEach((t,i) => t.classList.toggle('active', (i===0&&tab==='signin')||(i===1&&tab==='signup')));
            document.getElementById('authBtn').textContent = tab === 'signin' ? 'Sign In' : 'Create Account';
            document.getElementById('nameGroup').style.display = tab === 'signup' ? 'block' : 'none';
            clearMessages();
        }
        function showError(msg) { const e=document.getElementById('authError'); e.textContent=msg; e.classList.add('show'); document.getElementById('authSuccess').classList.remove('show'); }
        function showSuccess(msg) { const s=document.getElementById('authSuccess'); s.textContent=msg; s.classList.add('show'); document.getElementById('authError').classList.remove('show'); }
        function clearMessages() { document.getElementById('authError').classList.remove('show'); document.getElementById('authSuccess').classList.remove('show'); }

        // ======= AUTH LOGIC =======
        function handleAuth() {
            const email = document.getElementById('authEmail').value.trim();
            const password = document.getElementById('authPassword').value;
            const name = document.getElementById('authName').value.trim();
            if (!email || !password) { showError('Please fill in all fields.'); return; }
            if (!email.includes('@')) { showError('Please enter a valid email.'); return; }
            const users = getUsers();
            if (currentTab === 'signup') {
                if (!name) { showError('Please enter your name.'); return; }
                if (password.length < 6) { showError('Password must be at least 6 characters.'); return; }
                if (users[email]) { showError('An account with this email already exists.'); return; }
                users[email] = { name, password, favourites: [] };
                saveUsers(users);
                setCurrentUser({ email, name });
                closeModal();
                updateNavUI();
                renderFavourites();
            } else {
                if (!users[email]) { showError('No account found. Please create one.'); return; }
                if (users[email].password !== password) { showError('Incorrect password.'); return; }
                setCurrentUser({ email, name: users[email].name });
                closeModal();
                updateNavUI();
                renderFavourites();
            }
        }

        function signOut() {
            localStorage.removeItem('stockiq_current');
            document.getElementById('navGuest').style.display = 'block';
            document.getElementById('navUser').style.display = 'none';
            document.getElementById('favouritesSection').classList.remove('show');
            document.getElementById('favBtn').classList.remove('saved');
            document.getElementById('favBtn').textContent = '⭐ Save to Favourites';
        }

        function updateNavUI() {
            const user = getCurrentUser();
            if (user) {
                document.getElementById('navGuest').style.display = 'none';
                document.getElementById('navUser').style.display = 'flex';
                document.getElementById('userName').textContent = user.name;
                document.getElementById('userAvatar').textContent = user.name[0].toUpperCase();
                document.getElementById('favouritesSection').classList.add('show');
            }
        }

        // ======= FAVOURITES =======
        function toggleFavourite() {
            if (!getCurrentUser()) { openModal(); return; }
            let favs = getFavourites();
            const idx = favs.indexOf(currentStock);
            if (idx === -1) { favs.push(currentStock); }
            else { favs.splice(idx, 1); }
            saveFavourites(favs);
            updateFavBtn();
            renderFavourites();
        }

        function updateFavBtn() {
            const favs = getFavourites();
            const saved = favs.includes(currentStock);
            const btn = document.getElementById('favBtn');
            btn.classList.toggle('saved', saved);
            btn.textContent = saved ? '⭐ Saved!' : '⭐ Save to Favourites';
        }

        function renderFavourites() {
            const favs = getFavourites();
            const list = document.getElementById('favList');
            const nameMap = {};
            for (const [name, ticker] of Object.entries(stockNames)) nameMap[ticker] = name;
            if (favs.length === 0) {
                list.innerHTML = '<span class="fav-empty">No favourites yet — click ⭐ Save to Favourites below to add stocks!</span>';
                return;
            }
            list.innerHTML = favs.map(ticker => `
                <div class="fav-chip" onclick="window.location.href='/?stock=${ticker}'">
                    <span>⭐ ${nameMap[ticker] || ticker}</span>
                    <button class="fav-remove" onclick="event.stopPropagation(); removeFav('${ticker}')">×</button>
                </div>
            `).join('');
        }

        function removeFav(ticker) {
            let favs = getFavourites().filter(t => t !== ticker);
            saveFavourites(favs);
            renderFavourites();
            updateFavBtn();
        }

        // Close modal on outside click
        document.getElementById('authModal').addEventListener('click', function(e) {
            if (e.target === this) closeModal();
        });

        // Enter key on inputs
        document.getElementById('authPassword').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') handleAuth();
        });

        // ======= INIT =======
        updateNavUI();
        renderFavourites();
        updateFavBtn();

        // ======= CHARTS =======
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
    ticker = yf.Ticker(selected)
    info = ticker.info

    close = df["Close"].squeeze()
    volume = df["Volume"].squeeze()
    ma20 = close.rolling(20).mean()
    ma50 = close.rolling(50).mean()
    daily_return = close.pct_change()

    current_price = f"PKR {float(close.iloc[-1]):.2f}"
    daily_ret_val = f"{float(daily_return.iloc[-1]) * 100:.2f}%"
    volatility = f"{float(daily_return.std()) * 100:.2f}%"

    week_high = f"PKR {info.get('fiftyTwoWeekHigh'):.2f}" if isinstance(info.get('fiftyTwoWeekHigh'), float) else "N/A"
    week_low = f"PKR {info.get('fiftyTwoWeekLow'):.2f}" if isinstance(info.get('fiftyTwoWeekLow'), float) else "N/A"
    mc = info.get('marketCap')
    market_cap = f"PKR {mc/1_000_000_000:.1f}B" if mc and mc >= 1_000_000_000 else (f"PKR {mc/1_000_000:.1f}M" if mc else "N/A")
    pe = info.get('trailingPE')
    pe_ratio = f"{pe:.2f}x" if pe else "N/A"
    dy = info.get('dividendYield')
    dividend_yield = f"{dy*100:.2f}%" if dy else "N/A"
    avg_vol = info.get('averageVolume')
    avg_volume = f"{avg_vol:,}" if avg_vol else "N/A"

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(x=df.index, y=close, name="Price", line=dict(color="#38bdf8", width=2)))
    fig1.add_trace(go.Scatter(x=df.index, y=ma20, name="MA20", line=dict(color="#f59e0b", dash="dash", width=1.5)))
    fig1.add_trace(go.Scatter(x=df.index, y=ma50, name="MA50", line=dict(color="#818cf8", dash="dash", width=1.5)))
    fig1.update_layout(paper_bgcolor="#18181b", plot_bgcolor="#18181b",
        font=dict(color="#a1a1aa", family="Inter"),
        legend=dict(bgcolor="#09090b", bordercolor="#27272a", borderwidth=1),
        xaxis=dict(gridcolor="#27272a"), yaxis=dict(gridcolor="#27272a"),
        margin=dict(l=10, r=10, t=10, b=10), height=380)

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=df.index, y=volume, name="Volume", marker=dict(color="#38bdf8", opacity=0.7)))
    fig2.update_layout(paper_bgcolor="#18181b", plot_bgcolor="#18181b",
        font=dict(color="#a1a1aa", family="Inter"),
        xaxis=dict(gridcolor="#27272a"), yaxis=dict(gridcolor="#27272a"),
        margin=dict(l=10, r=10, t=10, b=10), height=280)

    return render_template_string(HTML,
        stocks=STOCKS, selected=selected,
        current_price=current_price, daily_return=daily_ret_val, volatility=volatility,
        week_high=week_high, week_low=week_low, market_cap=market_cap,
        pe_ratio=pe_ratio, dividend_yield=dividend_yield, avg_volume=avg_volume,
        price_chart=json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder),
        volume_chart=json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder))

if __name__ == "__main__":
    app.run(debug=True)
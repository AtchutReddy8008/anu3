from flask import Flask, render_template_string
import threading
import time
import random
from datetime import datetime

app = Flask(__name__)

state = {
    "ltp": 25000.0,
    "position": False,
    "entry": 0.0,
    "highest": 0.0,
    "sl": 0.0,
    "pnl": 0.0,
    "signal": "WAITING",
    "trades": [],
    "candles": []
}

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>2 Green Candle Algo</title>

    <meta http-equiv="refresh" content="2">

    <style>
        body{
            background:#0f172a;
            color:white;
            font-family:Arial;
            margin:20px;
        }

        h1{
            text-align:center;
        }

        .grid{
            display:grid;
            grid-template-columns:repeat(4,1fr);
            gap:15px;
        }

        .card{
            background:#1e293b;
            border-radius:10px;
            padding:20px;
            box-shadow:0 0 10px rgba(0,0,0,.4);
        }

        .value{
            font-size:28px;
            font-weight:bold;
        }

        table{
            width:100%;
            border-collapse:collapse;
            margin-top:20px;
        }

        th,td{
            padding:10px;
            border:1px solid #334155;
            text-align:center;
        }

        th{
            background:#334155;
        }

        .long{
            color:#22c55e;
        }

        .flat{
            color:#ef4444;
        }
    </style>
</head>
<body>

<h1>🚀 2 Green Candle Strategy Dashboard</h1>

<div class="grid">

    <div class="card">
        <h3>LTP</h3>
        <div class="value">{{data.ltp}}</div>
    </div>

    <div class="card">
        <h3>Status</h3>
        <div class="value">
        {% if data.position %}
            <span class="long">LONG</span>
        {% else %}
            <span class="flat">FLAT</span>
        {% endif %}
        </div>
    </div>

    <div class="card">
        <h3>Signal</h3>
        <div class="value">{{data.signal}}</div>
    </div>

    <div class="card">
        <h3>PnL</h3>
        <div class="value">{{data.pnl}}</div>
    </div>

</div>

<br>

<div class="grid">

    <div class="card">
        <h3>Entry Price</h3>
        <div class="value">{{data.entry}}</div>
    </div>

    <div class="card">
        <h3>Highest Price</h3>
        <div class="value">{{data.highest}}</div>
    </div>

    <div class="card">
        <h3>Trailing SL</h3>
        <div class="value">{{data.sl}}</div>
    </div>

    <div class="card">
        <h3>Total Trades</h3>
        <div class="value">{{data.trades|length}}</div>
    </div>

</div>

<h2>Recent Candles</h2>

<table>
<tr>
<th>Open</th>
<th>Close</th>
<th>Color</th>
</tr>

{% for c in data.candles[-10:]|reverse %}
<tr>
<td>{{c.open}}</td>
<td>{{c.close}}</td>
<td>
{% if c.close > c.open %}
🟢 GREEN
{% else %}
🔴 RED
{% endif %}
</td>
</tr>
{% endfor %}
</table>

<h2>Trade History</h2>

<table>
<tr>
<th>Time</th>
<th>Type</th>
<th>Price</th>
</tr>

{% for t in data.trades|reverse %}
<tr>
<td>{{t.time}}</td>
<td>{{t.type}}</td>
<td>{{t.price}}</td>
</tr>
{% endfor %}
</table>

</body>
</html>
"""

def strategy_engine():

    while True:

        open_price = state["ltp"]

        move = random.randint(-20, 30)

        close_price = round(open_price + move, 2)

        candle = {
            "open": round(open_price, 2),
            "close": close_price
        }

        state["candles"].append(candle)

        if len(state["candles"]) > 100:
            state["candles"].pop(0)

        state["ltp"] = close_price

        if len(state["candles"]) >= 2 and not state["position"]:

            c1 = state["candles"][-2]
            c2 = state["candles"][-1]

            if (
                c1["close"] > c1["open"]
                and
                c2["close"] > c2["open"]
            ):

                state["signal"] = "BUY"

                state["position"] = True
                state["entry"] = state["ltp"]
                state["highest"] = state["ltp"]
                state["sl"] = state["entry"] - 15

                state["trades"].append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "type": "BUY",
                    "price": state["entry"]
                })

        if state["position"]:

            if state["ltp"] > state["highest"]:
                state["highest"] = state["ltp"]
                state["sl"] = round(
                    state["highest"] - 15,
                    2
                )

            state["pnl"] = round(
                state["ltp"] - state["entry"],
                2
            )

            if state["ltp"] <= state["sl"]:

                exit_price = state["ltp"]

                state["trades"].append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "type": "SELL",
                    "price": exit_price
                })

                state["position"] = False
                state["entry"] = 0
                state["highest"] = 0
                state["sl"] = 0
                state["pnl"] = 0
                state["signal"] = "WAITING"

        time.sleep(5)  # simulate 5-minute candle creation

@app.route("/")
def home():
    return render_template_string(
        HTML,
        data=state
    )

if __name__ == "__main__":

    threading.Thread(
        target=strategy_engine,
        daemon=True
    ).start()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
from flask import Flask
import requests
app = Flask(__name__)
def get_data(sym):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.NS?interval=5m&range=1d"
        r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=8).json()
        q = r["chart"]["result"][0]["indicators"]["quote"][0]
        closes=[c for c in q["close"] if c]
        opens=[o for o in q["open"] if o]
        highs=[h for h in q["high"] if h]
        lows=[l for l in q["low"] if l]
        vols=[v for v in q["volume"] if v]
        if len(closes)<15: return None
        cum_pv=0; cum_v=0; vwap_list=[]
        for i in range(len(closes)):
            tp=(highs[i]+lows[i]+closes[i])/3
            cum_pv+=tp*vols[i]; cum_v+=vols[i]
            vwap_list.append(cum_pv/cum_v if cum_v else tp)
        def ema_list(prices, period):
            out=[]; k=2/(period+1); e=prices[0]
            for i,p in enumerate(prices):
                if i<period: out.append(sum(prices[:i+1])/(i+1))
                else: e=p*k+e*(1-k); out.append(e)
            return out
        ema8_list=ema_list(closes,8); ema13_list=ema_list(closes,13)
        vwap=vwap_list[-1]; ema8=ema8_list[-1]; ema13=ema13_list[-1]
        close=closes[-1]; open_t=opens[-1]
        day_high=max(highs[:-1])
        is_buy = close>open_t and close>vwap and close>ema8 and close>ema13 and close>day_high
        return {"sym":sym,"close":close,"vwap":vwap,"ema8":ema8,"ema13":ema13,"day_high":day_high,"vol":vols[-1],"is_buy":is_buy}
    except: return None
SYMBOLS=["RELIANCE","TCS","INFY","HDFCBANK","ICICIBANK","SBIN","ITC","TATAMOTORS","TATAPOWER","SUZLON","IRFC","YESBANK","IDEA","TATASTEEL","BEL","HAL","ZOMATO","DMART","TRENT","VEDL","SAIL","PNB","BANKBARODA","PFC","RECLTD"]
@app.route("/")
def home():
    rows=""; buy=0
    for sym in SYMBOLS:
        d=get_data(sym)
        if d and d["is_buy"]:
            buy+=1
            rows+=f"<tr style='background:#e8f5e9'><td><b>{d['sym']}</b></td><td>{d['close']:.2f}</td><td>{d['day_high']:.2f}</td><td>{d['vwap']:.2f}</td><td>{d['ema8']:.2f}</td><td>{d['ema13']:.2f}</td><td>{d['vol']:,}</td><td style='background:#00c853;color:white;font-weight:bold'>BUY</td></tr>"
    if buy==0:
        rows="<tr><td colspan=8 style='padding:20px'>Abhi koi VWAP Pullback BUY nahi hai.<br>Green > VWAP -> Red < VWAP/EMA -> Green + Day High Break<br>Market time 9:15-3:30 me check karo.</td></tr>"
    return f"""<html><head><title>Cupid Scanner</title><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="60"><style>body{{font-family:sans-serif;padding:12px;background:#f5f5f5}}h2{{text-align:center}}table{{width:100%;border-collapse:collapse;background:white}}th,td{{padding:10px;border:1px solid #ddd;text-align:center;font-size:13px}}th{{background:#1a237e;color:white}}button{{width:100%;padding:13px;background:#1a237e;color:white;border:none;font-size:16px;margin-top:10px;border-radius:8px}}</style></head><body><h2>CUPID SCANNER - FREE</h2><p style="text-align:center;background:white;padding:12px;border-radius:8px">Scan: {len(SYMBOLS)} Stocks | BUY: {buy} | Auto Refresh: 60 sec</p><table><tr><th>Stock</th><th>Close</th><th>Day High</th><th>VWAP</th><th>EMA8</th><th>EMA13</th><th>Vol</th><th>Signal</th></tr>{rows}</table><a href="/"><button>REFRESH</button></a></body></html>"""
if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

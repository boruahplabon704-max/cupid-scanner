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
            out

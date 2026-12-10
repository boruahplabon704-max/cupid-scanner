from flask import Flask, jsonify, render_template_string
import yfinance as yf
import pandas as pd

app = Flask(__name__)

STOCKS = ["CUPID.NS","TATAPOWER.NS","TATASTEEL.NS","RELIANCE.NS","INFY.NS","HDFCBANK.NS","SBIN.NS","ITC.NS","TATAMOTORS.NS","IRCTC.NS","NHPC.NS","SUZLON.NS","YESBANK.NS","IDEA.NS","PNB.NS","BEL.NS","HAL.NS","RVNL.NS","SJVN.NS","NTPC.NS","POWERGRID.NS","ONGC.NS","COALINDIA.NS","VEDL.NS","JIOFIN.NS"]

HTML = """
<!DOCTYPE html><html><head><title>CUPID SCANNER</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{background:#0a0a0a;color:white;font-family:Arial;text-align:center;padding:15px}
h1{color:#FFD700} .box{background:#1a1a1a;padding:15px;border-radius:12px;margin:10px}
.buy{color:#00ff00;font-size:22px;font-weight:bold}
table{width:100%;border-collapse:collapse;margin-top:10px}
th,td{padding:10px;border-bottom:1px solid #333}
</style></head>
<body>
<h1>⚡ CUPID SCANNER - FREE ⚡</h1>
<div class="box" id="status">🔍 Scanning 25 Stocks... 30 sec wait karo...</div>
<div class="box" id="result"></div>
<script>
fetch('/scan').then(r=>r.json()).then(d=>{
 document.getElementById('status').innerHTML = 'Scan: '+d.total+' Stocks | BUY: '+d.buy;
 let h='<table><tr><th>Stock</th><th>Price</th><th>Signal</th></tr>';
 d.data.forEach(s=>{
   h+='<tr><td>'+s.name+'</td><td>'+s.price+'</td><td style="color:'+(s.signal=='BUY'?'#00ff00':'#ff4444')+'">'+s.signal+'</td></tr>';
 });
 h+='</table>';
 document.getElementById('result').innerHTML=h;
});
</script></body></html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/scan')
def scan():
    out=[]
    buy=0
    for sym in STOCKS:
        try:
            df = yf.download(sym, period="3mo", interval="1d", progress=False, auto_adjust=True)
            if len(df)<20: continue
            close = df['Close']
            if hasattr(close,'iloc'): close = close.iloc[:,0] if hasattr(close,'columns') else close
            rsi = 100 - (100/(1+ (close.diff().clip(lower=0).rolling(14).mean() / (-close.diff().clip(upper=0).rolling(14).mean()).abs() )))
            last_rsi = float(rsi.iloc[-1])
            price = round(float(close.iloc[-1]),2)
            sig = "BUY" if last_rsi < 35 else "WAIT"
            if sig=="BUY": buy+=1
            out.append({"name":sym.replace(".NS",""),"price":price,"signal":sig})
        except: pass
    return jsonify({"total":len(out),"buy":buy,"data":out})

if __name__=='__main__':
    import os
app.run(host='0.0.0.0',port=int(os.environ.get("PORT",10000)))

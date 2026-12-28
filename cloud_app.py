from flask import Flask, render_template_string, request, jsonify
import datetime, os, json

app = Flask(__name__)
SECRET = "thilak-secret-123"
DATA_FILE = "latest.json"
latest = {"temps": [0]*8, "gases": [0]*4, "time": "No Data Yet", "status": "OFFLINE"}

def load():
    global latest
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE) as f:
                latest = json.load(f)
        except: pass
load()

DASHBOARD = """
<html><head><title>Factory Dashboard</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{background:#1a1a2e;color:white;font-family:Arial;padding:20px}
.grid{display:flex;flex-wrap:wrap;gap:15px;justify-content:center}
.card{background:white;color:black;padding:20px;border-radius:12px;width:140px;text-align:center}
.val{font-size:26px;font-weight:bold;color:blue}.gas .val{color:green}
.badge{padding:8px 15px;border-radius:20px;font-weight:bold}
.live{background:#00ff00;color:black}.off{background:#ff4444;color:white}
</style><script>
setInterval(()=>{fetch('/api/data').then(r=>r.json()).then(d=>{
 document.getElementById('time').innerText=d.time;
 document.getElementById('status').innerText=d.status;
 document.getElementById('status').className='badge '+(d.status=='LIVE'?'live':'off');
 for(let i=0;i<8;i++) document.getElementById('t'+i).innerText=d.temps[i]+' C';
 document.getElementById('g0').innerText=d.gases[0];
 document.getElementById('g1').innerText=d.gases[1];
 document.getElementById('g2').innerText=d.gases[2];
 document.getElementById('g3').innerText=d.gases[3];
})},2000);
</script></head><body>
<h1 style="text-align:center">MY FACTORY MONITORING</h1>
<p style="text-align:center"><span id="status" class="badge">--</span> | Last Updated: <span id="time">--</span></p>
<h2 style="text-align:center;color:yellow">TEMPERATURE - 8 SENSORS - REAL DATA</h2><div class="grid">
{% for i in range(8) %}<div class="card"><h3>Temp {{i+1}}</h3><div class="val" id="t{{i}}">--</div></div>{% endfor %}</div>
<h2 style="text-align:center;color:yellow">GAS - CO2 / CO / O2 / HUMIDITY</h2><div class="grid">
{% for i in range(4) %}<div class="card gas"><h3>{{ ['CO2','CO','O2','Humidity'][i] }}</h3><div class="val" id="g{{i}}">--</div></div>{% endfor %}</div>
<p style="text-align:center;color:#aaa">If OFFLINE - Showing LAST REAL Data Before PC Shutdown</p>
</body></html>
"""

@app.route("/")
def dash():
    return render_template_string(DASHBOARD)

@app.route("/api/data")
def api():
    try:
        last = datetime.datetime.strptime(latest["time"], "%Y-%m-%d %H:%M:%S")
        diff = (datetime.datetime.now() - last).total_seconds()
        latest["status"] = "LIVE" if diff < 10 else "OFFLINE"
    except: latest["status"] = "OFFLINE"
    return jsonify(latest)

@app.route("/push", methods=["POST"])
def push():
    data = request.json
    if data.get("secret") != SECRET:
        return jsonify({"error": "wrong secret"}), 403
    global latest
    latest = {"temps": data["temps"], "gases": data["gases"], "time": data["time"], "status": "LIVE"}
    with open(DATA_FILE, "w") as f:
        json.dump(latest, f)
    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

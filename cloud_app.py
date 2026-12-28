from flask import Flask, render_template_string, request, redirect, session, jsonify
import os, datetime, json
app = Flask(__name__)
app.secret_key = "myfactory123"
USER_FILE = "users.json"
# Accept BOTH Keys - Old + New - So No More Reject!
PUSH_KEYS = ["aremozen123", "thilak123"]
DEFAULT_USER = {"username": "Thilak@003", "password": "thilak@1234"}
def load_user():
    if os.path.exists(USER_FILE):
        with open(USER_FILE) as f: return json.load(f)
    with open(USER_FILE, "w") as f: json.dump(DEFAULT_USER, f)
    return DEFAULT_USER
latest = {"temps": [0]*8, "gases": [0]*4, "time": "Waiting...", "temp1": 0}
LOGIN = """<html><body style="background:#1a1a2e;color:white;font-family:Arial;text-align:center;padding-top:100px"><h2 style="color:white">FACTORY LOGIN</h2><form method="post"><input name="username" placeholder="Login ID" required style="padding:12px;margin:10px"><br><input name="password" type="password" placeholder="Password" required style="padding:12px;margin:10px"><br><button style="padding:12px;background:#00ffcc">LOGIN</button></form><p style="color:#ff6666">{{msg}}</p></body></html>"""
DASH = """<html><head><style>body{background:#1a1a2e;color:white;font-family:Arial;padding:20px;text-align:center}.card{display:inline-block;background:white;color:black;padding:20px;border-radius:12px;width:150px;margin:10px}.val{font-size:28px;font-weight:bold;color:blue}</style><script>setInterval(()=>{fetch('/api/data').then(r=>r.json()).then(d=>{document.getElementById('time').innerText=d.time;for(let i=0;i<8;i++)document.getElementById('t'+i).innerText=d.temps[i]+' C';})},3000)</script></head><body><h1>MY FACTORY - CLOUD LIVE</h1><p>Last: <span id="time">--</span></p>{% for i in range(8) %}<div class="card"><h3>Temp {{i+1}}</h3><div class="val" id="t{{i}}">--</div></div>{% endfor %}<br><a href="/logout" style="color:#00ffcc">Logout</a></body></html>"""
@app.route("/", methods=["GET","POST"])
def login():
    u = load_user()
    if request.method == "POST":
        if request.form.get("username") == u["username"] and request.form.get("password") == u["password"]:
            session["user"] = u["username"]; return redirect("/dashboard")
        return render_template_string(LOGIN, msg="Wrong ID or Password!")
    return render_template_string(LOGIN, msg="")
@app.route("/dashboard")
def dash():
    if "user" not in session: return redirect("/")
    return render_template_string(DASH)
@app.route("/api/push", methods=["POST"])
def push():
    d = request.get_json(force=True, silent=True) or {}
    print("PUSH GOT:", d)
    if d.get("key") not in PUSH_KEYS:
        return {"error": "wrong key"}, 403
    # Accept temp1 OR temps
    if "temp1" in d:
        latest["temps"] = [d.get("temp1", 0)] + [0]*7
        latest["temp1"] = d.get("temp1", 0)
    elif "temps" in d:
        latest["temps"] = d["temps"]
        latest["temp1"] = d["temps"][0] if d["temps"] else 0
    latest["time"] = d.get("time", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    return {"ok": True}
@app.route("/api/data")
def api():
    return jsonify(latest)
@app.route("/logout")
def logout(): session.clear(); return redirect("/")
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

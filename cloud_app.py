from flask import Flask, render_template_string, request, redirect, session, jsonify
import os, datetime, json
app = Flask(__name__)
app.secret_key = "myfactory123"
USER_FILE = "users.json"
PUSH_KEY = "aremozen123"
DEFAULT_USER = {"username": "Thilak@003", "password": "thilak@1234"}
def load_user():
    if os.path.exists(USER_FILE):
        with open(USER_FILE) as f: return json.load(f)
    with open(USER_FILE,"w") as f: json.dump(DEFAULT_USER,f)
    return DEFAULT_USER
latest = {"temps":[0]*8,"gases":[0]*4,"time":"Waiting..."}
LOGIN = """<html><body style="background:#1a1a2e;color:white;text-align:center;padding-top:100px;font-family:Arial"><h2>FACTORY LOGIN</h2><form method="post"><input name="username" placeholder="Login ID" style="padding:12px;width:250px"><br><br><input name="password" type="password" placeholder="Password" style="padding:12px;width:250px"><br><br><button style="padding:12px 40px;background:#00ffcc;font-weight:bold">LOGIN</button></form><p style="color:red">{{msg}}</p></body></html>"""
DASH = """<html><body style="background:#1a1a2e;color:white;font-family:Arial;padding:20px"><h1 style="text-align:center">MY FACTORY MONITORING</h1><p style="text-align:center">Last: <span id="time">--</span> | <a href="/logout" style="color:#00ffcc">Logout</a></p><div id="data" style="text-align:center;font-size:20px"></div><script>setInterval(()=>{fetch('/api/data').then(r=>r.json()).then(d=>{document.getElementById('time').innerText=d.time;document.getElementById('data').innerText='Temps: '+d.temps.join(', ')+' | Gases: '+d.gases.join(', ')})},2000)</script></body></html>"""
@app.route("/", methods=["GET","POST"])
def login():
    user=load_user()
    if request.method=="POST":
        if request.form.get("username")==user["username"] and request.form.get("password")==user["password"]:
            session["user"]=user["username"]
            return redirect("/dashboard")
        return render_template_string(LOGIN,msg="Wrong ID or Password!")
    return render_template_string(LOGIN,msg="")
@app.route("/dashboard")
def dash():
    if "user" not in session: return redirect("/")
    return render_template_string(DASH)
@app.route("/api/data")
def api():
    if "user" not in session: return jsonify({"error":"login"})
    return jsonify(latest)
@app.route("/api/push", methods=["POST"])
def push():
    data=request.get_json()
    if not data or data.get("key")!=PUSH_KEY: return jsonify({"ok":False}),403
    latest["temps"]=data.get("temps",[0]*8)
    latest["gases"]=data.get("gases",[0]*4)
    latest["time"]=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return jsonify({"ok":True})
@app.route("/logout")
def logout():
    session.clear(); return redirect("/")
if __name__=="__main__":
    port=int(os.environ.get("PORT",5000))
    app.run(host="0.0.0.0",port=port)

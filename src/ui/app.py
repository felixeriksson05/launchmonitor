import random
import threading
import time
 
from flask import Flask, jsonify, render_template
 
app = Flask(__name__)
shot = {"number": 0, "ball_speed": None}
 
 
def fake_radar():
    """Pretends to be live.py: a new shot every 5 seconds."""
    while True:
        time.sleep(5)
        shot["ball_speed"] = round(random.uniform(40, 55), 1)
        shot["number"] += 1
 
 
@app.route("/")
def index():
    return render_template("index.html")
 
 
@app.route("/shot")
def latest_shot():
    return jsonify(shot)
 
 
if __name__ == "__main__":
    threading.Thread(target=fake_radar, daemon=True).start()
    app.run(host="0.0.0.0", port=5000)
 
from flask import Flask, render_template, request, jsonify
from database import init_db, add_record, get_records, get_summary
from recommender import calculate_bmi, make_recommendations
from datetime import date

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
init_db()

@app.route("/")
def index():
    return render_template("index.html")

@app.get("/api/records")
def records():
    return jsonify(get_records())

@app.post("/api/records")
def create_record():
    data = request.get_json(silent=True) or {}
    required = ["record_date", "weight", "steps", "exercise_minutes", "calories"]
    missing = [k for k in required if k not in data or data[k] in ("", None)]
    if missing:
        return jsonify({"error": "缺少必填字段", "fields": missing}), 400
    try:
        weight = float(data["weight"])
        steps = int(data["steps"])
        minutes = int(data["exercise_minutes"])
        calories = float(data["calories"])
        height = float(data.get("height", 0) or 0)
        if weight <= 0 or steps < 0 or minutes < 0 or calories < 0 or height < 0:
            raise ValueError()
        add_record(data["record_date"], weight, steps, minutes, calories, height)
        return jsonify({"message": "记录已保存"}), 201
    except (TypeError, ValueError):
        return jsonify({"error": "数据格式不正确，请检查数值范围"}), 400

@app.get("/api/summary")
def summary():
    return jsonify(get_summary())

@app.get("/api/recommendations")
def recommendations():
    rows = get_records()
    latest = rows[0] if rows else None
    if not latest:
        return jsonify({"items": ["请先录入一条健康数据，系统将根据记录生成建议。"], "bmi": None})
    height = latest.get("height", 0)
    bmi = calculate_bmi(latest["weight"], height) if height else None
    return jsonify({"items": make_recommendations(latest, bmi), "bmi": bmi})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

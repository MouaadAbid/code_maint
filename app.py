from flask import Flask, request, render_template, jsonify
from math import sqrt
from datetime import datetime

app = Flask(__name__)

# stockage en mémoire (historique)
distances = []


# =========================
# CORE LOGIC (clean code)
# =========================
def calculate_distance(a, b):
    """Calculate Euclidean distance between two points"""
    return sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)


def parse_point(point_str):
    """Convert 'x,y' string into [x, y] list of integers"""
    try:
        x, y = point_str.split(",")[0:2]
        return [int(x), int(y)]
    except Exception:
        raise ValueError("Invalid format. Expected 'x,y'")


def build_result(start, end, distance):
    """Build response object"""
    return {
        "requested_at": datetime.now().isoformat(),
        "result_distance": distance,
        "start_point": start,
        "end_point": end
    }


# =========================
# WEB INTERFACE
# =========================
@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "GET":
        return render_template("index.html", result=None)

    start = parse_point(request.form["apoint"])
    end = parse_point(request.form["bpoint"])

    distance = calculate_distance(start, end)
    result = build_result(start, end, distance)

    distances.append(result)

    return render_template("index.html", result=result)


# =========================
# API ROUTES
# =========================
@app.route("/api", methods=["GET"])
def api_status():
    return jsonify({"status": "ok"})


@app.route("/api/distances", methods=["GET"])
def get_all_distances():
    return jsonify(distances)


@app.route("/api/distance", methods=["POST"])
def calculate_api_distance():
    data = request.get_json()

    start = parse_point(data["start_point"])
    end = parse_point(data["end_point"])

    distance = calculate_distance(start, end)
    result = build_result(start, end, distance)

    distances.append(result)

    return jsonify(result)


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)
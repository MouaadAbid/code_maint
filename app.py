from flask import Flask, request, render_template, jsonify
from math import sqrt, radians, sin, cos, atan2
from datetime import datetime

app = Flask(__name__)

distances = []


# =========================
# CORE LOGIC
# =========================
def calculate_distance(a, b):
    return sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)


def parse_point(point_str):
    try:
        x, y = point_str.split(",")[0:2]
        return [int(x), int(y)]
    except Exception:
        raise ValueError("Invalid format. Expected 'x,y'")


def calculate_haversine(a, b):
    R = 6371  # Earth radius (km)

    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    h = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(h), sqrt(1 - h))

    return R * c


def build_result(start, end, distance):
    return {
        "requested_at": datetime.now().isoformat(),
        "result_distance": distance,
        "start_point": start,
        "end_point": end
    }


# =========================
# WEB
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
# API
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


@app.route("/api/distance/haversine", methods=["POST"])
def haversine_api():
    data = request.get_json()

    start = parse_point(data["start_point"])
    end = parse_point(data["end_point"])

    result = calculate_haversine(start, end)

    return jsonify({
        "result_distance": result,
        "type": "haversine"
    })


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)
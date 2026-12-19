from flask import Flask, render_template_string, request, redirect
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime

app = Flask(__name__)

client = MongoClient(
    "mongodb://192.168.137.177:27017,192.168.137.1:27017/?replicaSet=rs0"
)

db = client["meeting_db"]

HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>회의실 예약 시스템</title>
</head>
<body>
    <h1>분산 DB 기반 회의실 예약 시스템</h1>

    <h2>사용자 목록</h2>
    <table border="1">
        <tr><th>이름</th><th>이메일</th><th>역할</th></tr>
        {% for user in users %}
        <tr>
            <td>{{ user.name }}</td>
            <td>{{ user.email }}</td>
            <td>{{ user.role }}</td>
        </tr>
        {% endfor %}
    </table>

    <h2>회의실 목록</h2>
    <table border="1">
        <tr><th>회의실명</th><th>위치</th><th>수용인원</th></tr>
        {% for room in rooms %}
        <tr>
            <td>{{ room.name }}</td>
            <td>{{ room.location }}</td>
            <td>{{ room.capacity }}</td>
        </tr>
        {% endfor %}
    </table>

    <h2>예약 등록</h2>
    <form method="post" action="/reserve">
        <label>사용자:</label>
        <select name="user_id">
            {% for user in users %}
            <option value="{{ user._id }}">{{ user.name }}</option>
            {% endfor %}
        </select><br><br>

        <label>회의실:</label>
        <select name="room_id">
            {% for room in rooms %}
            <option value="{{ room._id }}">{{ room.name }}</option>
            {% endfor %}
        </select><br><br>

        <label>시작 시간:</label>
        <input type="datetime-local" name="start_time" required><br><br>

        <label>종료 시간:</label>
        <input type="datetime-local" name="end_time" required><br><br>

        <label>목적:</label>
        <input type="text" name="purpose" required><br><br>

        <button type="submit">예약하기</button>
    </form>

    <h2>예약 목록</h2>
    <table border="1">
        <tr><th>목적</th><th>상태</th><th>시작</th><th>종료</th></tr>
        {% for r in reservations %}
        <tr>
            <td>{{ r.purpose }}</td>
            <td>{{ r.status }}</td>
            <td>{{ r.start_time }}</td>
            <td>{{ r.end_time }}</td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route("/")
def index():
    users = list(db.users.find())
    rooms = list(db.rooms.find())
    reservations = list(db.reservations.find())
    return render_template_string(
        HTML,
        users=users,
        rooms=rooms,
        reservations=reservations
    )

@app.route("/reserve", methods=["POST"])
def reserve():
    db.reservations.insert_one({
        "user_id": ObjectId(request.form["user_id"]),
        "room_id": ObjectId(request.form["room_id"]),
        "start_time": datetime.fromisoformat(request.form["start_time"]),
        "end_time": datetime.fromisoformat(request.form["end_time"]),
        "status": "approved",
        "purpose": request.form["purpose"]
    })
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
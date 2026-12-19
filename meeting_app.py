import os
from datetime import datetime

from bson import ObjectId
from bson.errors import InvalidId
from flask import Flask, redirect, render_template, request, url_for
from pymongo import MongoClient

app = Flask(__name__)

# 기본값은 PC 두 대로 구성한 Replica Set 주소. 다른 환경에서는 MONGO_URI로 바꿔 실행한다.
MONGO_URI = os.environ.get(
    "MONGO_URI",
    "mongodb://192.168.137.177:27017,192.168.137.1:27017/?replicaSet=rs0",
)

client = MongoClient(MONGO_URI)
db = client["meeting_db"]

WEEKDAYS = "월화수목금토일"


@app.template_filter("dt")
def format_datetime(value):
    """2026-12-19 (토) 14:00 형태로 표시"""
    if not isinstance(value, datetime):
        return value
    return f"{value:%Y-%m-%d} ({WEEKDAYS[value.weekday()]}) {value:%H:%M}"


@app.template_filter("hm")
def format_time(value):
    if not isinstance(value, datetime):
        return value
    return f"{value:%H:%M}"


def parse_object_id(value):
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        return None


def parse_datetime(value):
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def load_page_data():
    users = list(db.users.find().sort("name", 1))
    rooms = list(db.rooms.find().sort("name", 1))
    reservations = list(db.reservations.find().sort("start_time", 1))

    user_names = {u["_id"]: u.get("name", "-") for u in users}
    room_names = {r["_id"]: r.get("name", "-") for r in rooms}
    now = datetime.now()

    upcoming_by_room = {}
    in_use_rooms = set()
    for r in reservations:
        r["user_name"] = user_names.get(r.get("user_id"), "알 수 없음")
        r["room_name"] = room_names.get(r.get("room_id"), "알 수 없음")
        start, end = r.get("start_time"), r.get("end_time")
        if start and end and start <= now < end:
            r["state"] = "진행 중"
            in_use_rooms.add(r.get("room_id"))
        elif end and end <= now:
            r["state"] = "지난 예약"
        else:
            r["state"] = "예정"
        if r["state"] != "지난 예약":
            upcoming_by_room[r.get("room_id")] = upcoming_by_room.get(r.get("room_id"), 0) + 1

    for room in rooms:
        room["upcoming"] = upcoming_by_room.get(room["_id"], 0)
        room["in_use"] = room["_id"] in in_use_rooms

    today = now.date()
    stats = {
        "rooms": len(rooms),
        "users": len(users),
        "upcoming": sum(1 for r in reservations if r["state"] != "지난 예약"),
        "today": sum(
            1 for r in reservations
            if isinstance(r.get("start_time"), datetime) and r["start_time"].date() == today
        ),
    }
    return users, rooms, reservations, stats


def render_index(error=None, form=None, status=200):
    users, rooms, reservations, stats = load_page_data()
    page = render_template(
        "index.html",
        users=users,
        rooms=rooms,
        reservations=reservations,
        stats=stats,
        error=error,
        form=form or {},
        reserved=request.args.get("reserved") == "1",
    )
    return page, status


@app.route("/")
def index():
    return render_index()


@app.route("/reserve", methods=["POST"])
def reserve():
    form = request.form
    user_id = parse_object_id(form.get("user_id"))
    room_id = parse_object_id(form.get("room_id"))
    start = parse_datetime(form.get("start_time"))
    end = parse_datetime(form.get("end_time"))
    purpose = (form.get("purpose") or "").strip()

    if not user_id or not db.users.find_one({"_id": user_id}):
        return render_index("사용자를 선택해 주세요.", form, 400)
    if not room_id or not db.rooms.find_one({"_id": room_id}):
        return render_index("회의실을 선택해 주세요.", form, 400)
    if not start or not end:
        return render_index("시작 시간과 종료 시간을 입력해 주세요.", form, 400)
    if end <= start:
        return render_index("종료 시간은 시작 시간보다 늦어야 합니다.", form, 400)
    if not purpose:
        return render_index("예약 목적을 입력해 주세요.", form, 400)

    # 같은 회의실에 시간이 겹치는 예약이 있으면 막는다 (기존 시작 < 새 종료, 기존 종료 > 새 시작)
    conflict = db.reservations.find_one({
        "room_id": room_id,
        "status": "approved",
        "start_time": {"$lt": end},
        "end_time": {"$gt": start},
    })
    if conflict:
        message = (
            "이미 예약된 시간입니다. "
            f"({format_datetime(conflict['start_time'])} ~ {format_time(conflict['end_time'])})"
        )
        return render_index(message, form, 409)

    db.reservations.insert_one({
        "user_id": user_id,
        "room_id": room_id,
        "start_time": start,
        "end_time": end,
        "status": "approved",
        "purpose": purpose,
    })
    return redirect(url_for("index", reserved=1))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=True)

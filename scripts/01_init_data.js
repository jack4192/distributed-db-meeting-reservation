// ============================================================
// 01_init_data.js
// meeting_db 초기 데이터 삽입 스크립트
// 실행: mongosh < scripts/01_init_data.js
// ============================================================

use meeting_db;

// ── users 5명 삽입 ──────────────────────────────────────────
db.users.drop();
db.users.insertMany([
  {
    name: "홍길동",
    email: "hong@example.com",
    password_hash: "hashed_pw1",
    role: "admin"
  },
  {
    name: "김철수",
    email: "kim@example.com",
    password_hash: "hashed_pw2",
    role: "user"
  },
  {
    name: "이영희",
    email: "lee@example.com",
    password_hash: "hashed_pw3",
    role: "user"
  },
  {
    name: "박민준",
    email: "park@example.com",
    password_hash: "hashed_pw4",
    role: "user"
  },
  {
    name: "최수진",
    email: "choi@example.com",
    password_hash: "hashed_pw5",
    role: "user"
  }
]);
print("users 삽입 완료: " + db.users.countDocuments() + "건");

// ── rooms 10개 삽입 ─────────────────────────────────────────
db.rooms.drop();
db.rooms.insertMany([
  { name: "A101 회의실", location: "1층", capacity: 6,  has_projector: true,  etc: "" },
  { name: "A102 회의실", location: "1층", capacity: 4,  has_projector: false, etc: "" },
  { name: "B201 회의실", location: "2층", capacity: 10, has_projector: true,  etc: "화이트보드 있음" },
  { name: "B202 회의실", location: "2층", capacity: 8,  has_projector: true,  etc: "" },
  { name: "B203 회의실", location: "2층", capacity: 4,  has_projector: false, etc: "" },
  { name: "C301 대회의실", location: "3층", capacity: 20, has_projector: true, etc: "빔프로젝터 + 마이크" },
  { name: "C302 회의실", location: "3층", capacity: 6,  has_projector: false, etc: "" },
  { name: "D401 스터디룸", location: "4층", capacity: 4, has_projector: false, etc: "조용한 공간" },
  { name: "D402 스터디룸", location: "4층", capacity: 4, has_projector: false, etc: "" },
  { name: "E501 세미나실", location: "5층", capacity: 30, has_projector: true, etc: "세미나 전용" }
]);
print("rooms 삽입 완료: " + db.rooms.countDocuments() + "건");

// ── reservations 컬렉션 초기화 ──────────────────────────────
db.reservations.drop();
print("reservations 컬렉션 초기화 완료");

print("\n=== 초기 데이터 삽입 완료 ===");
print("users:        " + db.users.countDocuments() + "건");
print("rooms:        " + db.rooms.countDocuments() + "건");
print("reservations: " + db.reservations.countDocuments() + "건");

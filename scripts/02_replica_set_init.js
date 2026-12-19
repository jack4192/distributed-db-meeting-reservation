// ============================================================
// 02_replica_set_init.js
// MongoDB Replica Set(rs0) 초기화 스크립트
// 실행 위치: PC1(Leader) mongosh
// 실행: mongosh < scripts/02_replica_set_init.js
//
// 사전 조건:
//   PC1: mongod --replSet rs0 --port 27017 --dbpath ~/mongo-rs/pc1 --bind_ip 0.0.0.0
//   PC2: mongod --replSet rs0 --port 27017 --dbpath C:\mongo-rs\pc2 --bind_ip 0.0.0.0
// ============================================================

print("=== Replica Set 초기화 시작 ===");

rs.initiate({
  _id: "rs0",
  members: [
    { _id: 0, host: "192.168.137.177:27017" },  // PC1 (Primary)
    { _id: 1, host: "192.168.137.1:27017"   }   // PC2 (Secondary)
  ]
});

print("rs.initiate() 완료 — 약 10초 후 rs.status() 로 상태 확인");

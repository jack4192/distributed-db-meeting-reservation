// ============================================================
// 03_add_arbiter.js
// Arbiter 노드 추가 스크립트 (Failover 과반수 확보용)
// 실행 위치: PC1 mongosh (Primary 상태에서)
//
// 사전 조건:
//   PC1에서 Arbiter mongod 실행:
//   mongod --replSet rs0 --port 27018 --dbpath ~/mongo-rs/arbiter --bind_ip 0.0.0.0
// ============================================================

print("=== Arbiter 추가 ===");
rs.addArb("192.168.137.177:27018");
print("Arbiter 추가 완료 — rs.status() 로 ARBITER 확인");

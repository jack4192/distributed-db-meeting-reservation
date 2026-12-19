#!/bin/bash
# ============================================================
# start_pc1.sh
# PC1 (macOS / Leader) 전체 실행 스크립트
# 실행: bash start_pc1.sh
# ============================================================

echo "======================================"
echo "  분산 DB 회의실 예약 시스템 — PC1 시작"
echo "======================================"

# 1. 데이터 디렉토리 생성
mkdir -p ~/mongo-rs/pc1
mkdir -p ~/mongo-rs/arbiter
echo "[1/4] 디렉토리 준비 완료"

# 2. MongoDB Primary 실행 (백그라운드)
mongod --replSet rs0 \
       --port 27017 \
       --dbpath ~/mongo-rs/pc1 \
       --bind_ip 0.0.0.0 \
       --logpath ~/mongo-rs/pc1/mongod.log \
       --fork
echo "[2/4] MongoDB Primary (27017) 실행 완료"

# 3. Arbiter 실행 (백그라운드)
mongod --replSet rs0 \
       --port 27018 \
       --dbpath ~/mongo-rs/arbiter \
       --bind_ip 0.0.0.0 \
       --logpath ~/mongo-rs/arbiter/mongod.log \
       --fork
echo "[3/4] Arbiter (27018) 실행 완료"

# 4. Flask 웹 서버 실행
echo "[4/4] Flask 웹 서버 시작 (포트 5001)..."
echo "      접속 주소: http://127.0.0.1:5001"
python3 meeting_app.py

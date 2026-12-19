@echo off
rem ============================================================
rem start_pc2.bat
rem PC2 (Windows / Follower) MongoDB 실행 스크립트
rem 실행: 더블클릭 또는 cmd에서 start_pc2.bat
rem ============================================================

echo ======================================
echo   분산 DB 회의실 예약 시스템 — PC2 시작
echo ======================================

rem 1. 데이터 디렉토리 생성
if not exist "C:\mongo-rs\pc2" mkdir "C:\mongo-rs\pc2"
echo [1/2] 디렉토리 준비 완료

rem 2. MongoDB Secondary 실행
echo [2/2] MongoDB Secondary (27017) 실행 중...
"C:\Program Files\MongoDB\Server\8.3\bin\mongod.exe" ^
    --replSet rs0 ^
    --port 27017 ^
    --dbpath "C:\mongo-rs\pc2" ^
    --bind_ip 0.0.0.0 ^
    --logpath "C:\mongo-rs\pc2\mongod.log"

pause

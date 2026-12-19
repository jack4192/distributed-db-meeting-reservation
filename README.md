# 분산 DB 기반 회의실 예약 시스템

PC 두 대에 MongoDB Replica Set을 나눠 구성하고, 그 위에 Flask로 회의실 예약 웹 화면을 올린 프로젝트입니다.
한쪽 PC의 Primary가 멈춰도 다른 PC의 Secondary가 Primary로 올라가 서비스를 이어 가는지(Failover) 확인하는 데 중점을 두었습니다.

![메인 화면](docs/images/main.jpg)

## 기존 프로젝트를 보완한 버전입니다

수업에서 만든 원래 버전은 HTML을 파이썬 문자열에 넣어 테두리만 있는 표 4개와 폼을 한 페이지에 세로로 이어 붙인 형태였습니다. 원래 코드는 [`demo/`](demo/)에 그대로 남겨 두었습니다.

**원래 것 그대로 쓴 부분**

- PC 두 대에 나눈 MongoDB Replica Set `rs0` 구성(Primary · Secondary · Arbiter)과 실행 스크립트(`start_pc1.sh`, `start_pc2.bat`, `scripts/`)
- 데이터베이스 `meeting_db`와 컬렉션 3개(`users`, `rooms`, `reservations`)의 구조
- Flask 웹 서버와 두 경로(`GET /`, `POST /reserve`), 예약 상태 `approved`

**보완한 부분**

- 화면: HTML을 `templates/index.html`(Jinja 템플릿)로, 스타일을 `static/style.css`로 분리했습니다. 흰색과 하늘색 계열로 요약 숫자, 예약 폼, 예약 현황, 회의실 카드, 사용자 표를 한 화면에 배치했습니다. 외부 CDN 없이 동작해 인터넷이 없는 내부망에서도 화면이 깨지지 않습니다.
- 예약 현황: 사용자·회의실 이름을 함께 보여 주고, 시작 시간순으로 정렬해 `진행 중 / 예정 / 지난 예약`으로 표시합니다.
- 입력 검사: 종료 시간이 시작 시간보다 늦은지, 같은 회의실에 시간이 겹치는 예약이 없는지 확인합니다. 막히면 이유를 알려 주고 입력한 값을 그대로 남깁니다.
- 설정: DB 주소와 포트를 환경변수 `MONGO_URI`, `PORT`로 바꿀 수 있게 했습니다. 지정하지 않으면 원래 주소와 포트(5001)를 그대로 씁니다.

![시간이 겹치는 예약을 막은 화면](docs/images/conflict.jpg)

## 분산 DB 구조

```mermaid
flowchart LR
    B["브라우저"] --> F

    subgraph PC1["PC1 · macOS (Leader) · 192.168.137.177"]
        F["Flask 웹 서버<br/>:5001"]
        P[("MongoDB Primary<br/>:27017")]
        A["MongoDB Arbiter<br/>:27018"]
    end

    subgraph PC2["PC2 · Windows (Follower) · 192.168.137.1"]
        S[("MongoDB Secondary<br/>:27017")]
    end

    F -->|"PyMongo<br/>replicaSet=rs0"| P
    P -->|"oplog 복제"| S
    A -.-|"투표"| P
    A -.-|"투표"| S
```

| 구분 | PC1 (Leader) | PC2 (Follower) |
|------|--------------|----------------|
| OS | macOS | Windows 10/11 |
| IP | 192.168.137.177 | 192.168.137.1 |
| MongoDB | Primary (27017) + Arbiter (27018) | Secondary (27017) |
| 웹 서버 | Flask (5001) | - |

### Replica Set `rs0` 구성

| 멤버 | 위치 | 역할 |
|------|------|------|
| Primary | PC1:27017 | 쓰기·읽기 처리 |
| Secondary | PC2:27017 | Primary의 oplog를 받아 데이터 복제, 읽기 허용 |
| Arbiter | PC1:27018 | 데이터 없이 Primary 선출 투표에만 참여 |

처음에는 Primary와 Secondary 두 멤버로만 구성했는데, Primary를 멈추면 남은 한 멤버로는 과반수를 채우지 못해 Secondary가 Primary로 올라가지 않았습니다. Arbiter를 더해 세 멤버로 만든 뒤 Failover가 정상 동작했습니다.

### Failover 절차

1. PC1에서 `db.hello()`로 Primary(`isWritablePrimary: true`)인지 확인
2. PC1의 Primary `mongod`(27017)를 강제 종료(Ctrl+C)
3. 남은 Secondary와 Arbiter가 투표해 PC2가 새 Primary로 선출됨
4. 웹 서버의 연결 문자열에는 두 PC 주소와 `replicaSet=rs0`가 함께 들어 있어, 드라이버가 새 Primary를 찾아 연결하도록 했음

## 데이터 모델

데이터베이스 `meeting_db`에 컬렉션 3개를 두고, 예약 문서가 ObjectId로 사용자와 회의실을 참조합니다.

```mermaid
erDiagram
    USERS ||--o{ RESERVATIONS : "예약"
    ROOMS ||--o{ RESERVATIONS : "예약됨"

    USERS {
        ObjectId _id
        string name
        string email
        string password_hash
        string role "user 또는 admin"
    }
    ROOMS {
        ObjectId _id
        string name
        string location
        int capacity
        bool has_projector
        string etc
    }
    RESERVATIONS {
        ObjectId _id
        ObjectId user_id
        ObjectId room_id
        date start_time
        date end_time
        string status
        string purpose
    }
```

초기 데이터(`scripts/01_init_data.js`)로 예시 사용자 5명과 회의실 10개를 넣습니다. 사용자 정보와 `password_hash`는 모두 예시 값입니다.

## 주요 기능

| 기능 | 경로 | 설명 |
|------|------|------|
| 메인 화면 | `GET /` | 요약 숫자(회의실·사용자·다가오는 예약·오늘 예약), 예약 폼, 예약 현황, 회의실 카드, 사용자 표를 한 화면에 표시 |
| 예약 등록 | `POST /reserve` | 사용자·회의실·시작/종료 시간·목적을 받아 `reservations`에 저장. 시간이 거꾸로이거나 같은 회의실 예약과 겹치면 저장하지 않고 이유를 표시 |

시간 겹침은 같은 회의실의 `approved` 예약 중 `기존 시작 < 새 종료` 이고 `기존 종료 > 새 시작`인 것이 있는지로 판단합니다. 앞 예약이 끝나는 시각에 바로 시작하는 예약은 겹치지 않는 것으로 봅니다.

## 기술 스택

| 구분 | 사용 기술 |
|------|-----------|
| 분산 DB | MongoDB 8.x Replica Set (Primary · Secondary · Arbiter) |
| 웹 서버 | Python, Flask |
| 화면 | Jinja2 템플릿, HTML, CSS |
| DB 드라이버 | PyMongo |
| 도구 | mongosh |

## 폴더 구조

```
.
├── meeting_app.py              # Flask 웹 서버 (보완한 버전)
├── templates/
│   └── index.html              # 메인 화면 템플릿
├── static/
│   └── style.css               # 흰색·하늘색 화면 스타일
├── start_pc1.sh                # PC1(macOS): Primary·Arbiter 실행 후 웹 서버 시작
├── start_pc2.bat               # PC2(Windows): Secondary 실행
├── requirements.txt
├── scripts/
│   ├── 01_init_data.js         # users 5명, rooms 10개 넣기
│   ├── 02_replica_set_init.js  # Replica Set rs0 초기화 (PC1·PC2 등록)
│   └── 03_add_arbiter.js       # Arbiter 추가
├── demo/                       # 보완하기 전 원래 코드
│   ├── meeting_app.py
│   └── README.md
└── docs/images/                # README 화면 캡처
```

## 실행 방법

### 준비

- PC1, PC2: MongoDB 8.x, mongosh
- PC1: Python 3

```bash
pip install -r requirements.txt
```

IP 주소는 `meeting_app.py`, `scripts/02_replica_set_init.js`, `scripts/03_add_arbiter.js`에 직접 적혀 있으니, 실행 환경에 맞게 바꿔야 합니다.

### 1. 네트워크 연결 확인

```bash
# PC1에서
ping 192.168.137.1
```

PC2의 Windows 방화벽에서 ICMPv4(에코 요청)와 MongoDB 포트 27017 인바운드를 허용해야 합니다.

### 2. PC2 Secondary 실행

PC2에서 `start_pc2.bat`을 실행합니다. 데이터는 `C:\mongo-rs\pc2`에 저장되고, `mongod.exe` 경로는 `C:\Program Files\MongoDB\Server\8.3\bin` 기준이니 설치 버전에 맞게 고칩니다.

### 3. PC1 Primary·Arbiter 실행

```bash
mkdir -p ~/mongo-rs/pc1 ~/mongo-rs/arbiter

# Primary
mongod --replSet rs0 --port 27017 --dbpath ~/mongo-rs/pc1 --bind_ip 0.0.0.0

# Arbiter (다른 터미널)
mongod --replSet rs0 --port 27018 --dbpath ~/mongo-rs/arbiter --bind_ip 0.0.0.0
```

`start_pc1.sh`를 쓰면 두 `mongod`를 백그라운드로 띄우고 바로 웹 서버까지 실행합니다. 처음 실행할 때는 아래 4·5단계를 먼저 마쳐야 합니다.

### 4. Replica Set 초기화 (처음 한 번)

```bash
mongosh < scripts/02_replica_set_init.js
mongosh --eval "rs.status()"        # 10초쯤 뒤 PRIMARY / SECONDARY 확인
mongosh < scripts/03_add_arbiter.js # ARBITER 추가
```

### 5. 초기 데이터 넣기 (처음 한 번)

```bash
mongosh < scripts/01_init_data.js
```

### 6. 웹 서버 실행

```bash
python3 meeting_app.py
```

브라우저에서 `http://127.0.0.1:5001`로 접속합니다.

DB 주소나 포트를 바꾸려면 환경변수를 지정합니다. 예를 들어 PC 한 대에서 단일 노드 Replica Set으로 화면만 확인할 때는 다음처럼 실행합니다.

```bash
MONGO_URI="mongodb://127.0.0.1:27017/?replicaSet=rs0" PORT=5001 python3 meeting_app.py
```

보완하기 전 원래 화면은 `python3 demo/meeting_app.py`로 띄울 수 있습니다 (원래 주소가 코드에 직접 적혀 있음).

## 시험 항목

| 번호 | 항목 |
|------|------|
| TC-001 | 분산 DB 설치 |
| TC-002 | 데이터 입력 |
| TC-003 | Replica Set 복제 |
| TC-004 | Failover |
| TC-005 | 웹 서버 |

## 문제 해결 기록

| 번호 | 문제 | 원인 | 해결 |
|------|------|------|------|
| E-001 | Failover 때 Secondary가 Primary로 올라가지 않음 | 멤버가 2개라 과반수 투표를 채우지 못함 | Arbiter(27018)를 추가해 3멤버로 구성 |
| E-002 | PC2 mongosh에서 `db.users.find()` 실행 시 `not primary and secondaryOk=false` | MongoDB는 기본적으로 Secondary 읽기를 막음 | `rs.secondaryOk()` 실행 |
| E-003 | PC1에서 PC2로 ping 실패, Replica Set 연결 오류 | PC2 Windows 방화벽이 ICMP와 27017 포트를 막음 | 방화벽 인바운드 규칙 허용 |

## 한계

- Arbiter가 Primary와 같은 PC1에 있습니다. Primary 프로세스만 멈추면 Failover가 되지만, PC1 전체가 꺼지면 PC2 혼자서는 과반수를 채우지 못해 Primary가 되지 못합니다. Arbiter를 세 번째 장비에 두어야 장비 장애까지 견딜 수 있습니다.
- 예약 상태는 항상 `approved`로 저장되고, 예약을 수정·취소하는 기능은 없습니다.
- 로그인과 권한 확인이 없어 누구나 어떤 사용자로든 예약할 수 있습니다.
- 시간 겹침 검사는 확인 후 저장하는 방식이라, 같은 순간에 두 요청이 동시에 들어오면 둘 다 저장될 수 있습니다.
- Flask가 `debug=True`, `0.0.0.0`으로 실행됩니다. 내부망 실습용 설정이라 그대로 외부에 공개하면 안 됩니다.

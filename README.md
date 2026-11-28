# 🌱 스마트팜 모니터링 백엔드

아두이노 DHT11로 잰 온습도를 MQTT로 모아 PostgreSQL에 저장하고, FastAPI로 조회할 수 있게 만든 프로젝트입니다. 센서 값이 수집되고, 저장되고, 조회되고, 알림이 되는 전체 흐름을 직접 만들어 보고 싶어서 시작했습니다.

**사용 기술**: Arduino UNO, DHT11, Python, FastAPI, SQLAlchemy, PostgreSQL 15, Mosquitto(MQTT), Docker Compose

## 구조

```mermaid
flowchart LR
    A[Arduino + DHT11] -->|USB| B[serial_reader.py]
    B -->|MQTT publish| C[Mosquitto]
    C --> D[mqtt_client.py]
    D -->|저장 · 알림 판정| E[(PostgreSQL)]
    F[FastAPI] -->|조회| E
```

USB 포트를 읽어야 하는 `serial_reader.py`만 PC에서 직접 실행하고, 나머지(브로커, `mqtt_client`, DB, API)는 Docker Compose로 한 번에 띄웁니다.

## 실행

```
docker compose up --build
```

API 문서는 http://127.0.0.1:8000/docs 에서 볼 수 있습니다.

센서를 연결하려면 먼저 `/docs`에서 `POST /farm`, `POST /device`로 농장과 장비를 등록한 뒤, 아두이노를 꽂고 실행합니다.
아두이노 코드는 `arduino/smartfarm_ino/`에 있습니다. DHT11 데이터 핀은 2번입니다.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python serial_reader.py
```

`serial_reader.py` 안의 `COM3`(포트 번호)와 `DEVICE_ID`(등록한 장비 번호)는 환경에 맞게 바꿔야 합니다.

아두이노 없이 테스트하려면 값을 직접 보내면 됩니다.

```
mosquitto_pub -h localhost -t farm/sensor -m "{\"device_id\":1,\"temp\":35,\"humidity\":50}"
```

## API
![Swagger 화면](docs/swagger.png)

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/sensor` | 센서 데이터 조회 (`start`, `end`, `limit`) |
| GET | `/sensor/latest` | 최신 센서 값 1개 |
| POST | `/farm` | 농장 등록 |
| POST | `/device` | 장비 등록 |
| GET | `/device/{device_id}/sensor` | 장비별 센서 데이터 조회 |
| GET | `/alerts` | 알림 조회 |
| GET | `/alerts/latest` | 최신 알림 1개 |
| GET | `/threshold` | 임계값 조회 |
| POST | `/threshold` | 임계값 설정 |

시각(`created_at`)은 UTC 기준이고, 조회할 때 넣는 `start`, `end`도 UTC로 넣어야 합니다.
온도가 30을 넘거나 습도가 80을 넘으면 `alerts`에 저장됩니다.

## 만들면서 막혔던 것

- **포트 충돌**: PC에 설치한 PostgreSQL(5432)과 Docker DB가 겹쳐서 데이터가 엉뚱한 DB로 들어갔습니다. Docker DB를 `5433:5432`로 연결해서 해결했습니다.
- **컨테이너 안의 `localhost`**: 컨테이너 안에서 `localhost`는 자기 자신이라 DB와 브로커를 찾지 못했습니다. 서비스 이름(`db`, `mqtt`)을 환경변수로 넘기게 바꿨습니다.
- **`init.sql`은 처음 한 번만 실행**: 이미 만든 DB에는 새 테이블이 안 생겨서, `migrate_day6.sql`로 따로 반영했습니다.
- **조용히 사라지는 DB 에러**: `try/finally`만 쓰면 에러가 묻혀서, `except`로 로그를 남기게 했습니다.

## 아쉬운 점

- `POST /threshold`는 API 메모리의 값만 바꾸고, 알림을 판정하는 `mqtt_client.py`에는 아직 연결하지 못했습니다. 개선할 예정입니다.
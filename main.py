from datetime import datetime
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from database import engine, get_db
from models import Base, SensorData, Alert, Farm, Device

Base.metadata.create_all(bind=engine)

tags_metadata = [
    {"name": "상태", "description": "서버 동작 확인"},
    {"name": "센서", "description": "센서 데이터 조회 (기간 필터, 최신값)"},
    {"name": "농장·장비", "description": "농장·장비 등록, 장비별 센서 데이터 조회"},
    {"name": "알림", "description": "임계값 초과 알림 조회"},
    {"name": "임계값", "description": "임계값 조회와 설정"},
]

app = FastAPI(
    title="스마트팜 모니터링 API",
    description="아두이노 센서 데이터를 MQTT로 수집하고 REST API로 제공합니다. 시각(created_at)은 UTC 기준입니다.",
    version="0.1.0",
    openapi_tags=tags_metadata,
)

# threshold values (memory)
thresholds = {
    "temp": 30.0,
    "humidity": 80.0
}


class FarmIn(BaseModel):
    name: str = Field(description="농장 이름", examples=["Farm A"])
    location: Optional[str] = Field(default=None, description="농장 위치", examples=["Hwaseong"])


class DeviceIn(BaseModel):
    farm_id: int = Field(description="장비가 속한 농장 번호", examples=[1])
    name: str = Field(description="장비 이름", examples=["device-1"])


@app.get(
    "/",
    tags=["상태"],
    summary="서버 상태 확인",
    description="서버가 켜져 있으면 서비스 이름과 버전을 돌려줍니다.",
)
def hello():
    return {"status": "ok", "service": "smartfarm-api", "version": "0.1.0"}


@app.get(
    "/sensor",
    tags=["센서"],
    summary="센서 데이터 조회",
    description="저장된 센서 데이터를 최신순으로 조회합니다. start, end로 기간을 좁힐 수 있습니다. 시각은 UTC 기준입니다.",
)
def get_sensor(
    start: Optional[datetime] = Query(default=None, description="조회 시작 시각 (예: 2026-11-20T00:00:00)"),
    end: Optional[datetime] = Query(default=None, description="조회 종료 시각 (예: 2026-11-21T00:00:00)"),
    limit: int = Query(default=100, description="최대 개수"),
    db: Session = Depends(get_db),
):
    query = db.query(SensorData)
    if start:
        query = query.filter(SensorData.created_at >= start)
    if end:
        query = query.filter(SensorData.created_at <= end)
    sensors = (
        query.order_by(SensorData.created_at.desc())
        .limit(limit)
        .all()
    )
    return {"status": "ok", "count": len(sensors), "data": sensors}


@app.get(
    "/sensor/latest",
    tags=["센서"],
    summary="최신 센서 데이터 1개",
    description="가장 최근에 저장된 센서 데이터 한 건을 돌려줍니다.",
)
def get_latest(db: Session = Depends(get_db)):
    sensor = (
        db.query(SensorData)
        .order_by(SensorData.created_at.desc())
        .first()
    )
    return {"status": "ok", "data": sensor}


@app.post(
    "/farm",
    tags=["농장·장비"],
    summary="농장 등록",
    description="농장을 새로 등록하고, 생성된 농장 번호(id)를 돌려줍니다.",
)
def create_farm(body: FarmIn, db: Session = Depends(get_db)):
    farm = Farm(name=body.name, location=body.location)
    db.add(farm)
    db.commit()
    db.refresh(farm)
    return {"status": "ok", "data": farm}


@app.post(
    "/device",
    tags=["농장·장비"],
    summary="장비 등록",
    description="농장에 장비를 등록합니다. 농장이 먼저 등록되어 있어야 합니다.",
    responses={404: {"description": "해당 농장이 없음"}},
)
def create_device(body: DeviceIn, db: Session = Depends(get_db)):
    if db.get(Farm, body.farm_id) is None:
        raise HTTPException(status_code=404, detail="farm not found")
    device = Device(farm_id=body.farm_id, name=body.name)
    db.add(device)
    db.commit()
    db.refresh(device)
    return {"status": "ok", "data": device}


@app.get(
    "/device/{device_id}/sensor",
    tags=["농장·장비"],
    summary="장비별 센서 데이터 조회",
    description="한 장비의 센서 데이터를 최신순으로 조회합니다. start, end로 기간을 좁힐 수 있습니다. 시각은 UTC 기준입니다.",
    responses={404: {"description": "해당 장비가 없음"}},
)
def get_device_sensor(
    device_id: int,
    start: Optional[datetime] = Query(default=None, description="조회 시작 시각 (예: 2026-11-20T00:00:00)"),
    end: Optional[datetime] = Query(default=None, description="조회 종료 시각 (예: 2026-11-21T00:00:00)"),
    limit: int = Query(default=100, description="최대 개수"),
    db: Session = Depends(get_db),
):
    if db.get(Device, device_id) is None:
        raise HTTPException(status_code=404, detail="device not found")
    query = db.query(SensorData).filter(SensorData.device_id == device_id)
    if start:
        query = query.filter(SensorData.created_at >= start)
    if end:
        query = query.filter(SensorData.created_at <= end)
    sensors = (
        query.order_by(SensorData.created_at.desc())
        .limit(limit)
        .all()
    )
    return {"status": "ok", "count": len(sensors), "data": sensors}


@app.get(
    "/alerts",
    tags=["알림"],
    summary="알림 전체 조회",
    description="임계값을 넘어 저장된 알림을 최신순으로 조회합니다.",
)
def get_alerts(
    limit: int = Query(default=100, description="최대 개수"),
    db: Session = Depends(get_db),
):
    alerts = (
        db.query(Alert)
        .order_by(Alert.created_at.desc())
        .limit(limit)
        .all()
    )
    return {"status": "ok", "count": len(alerts), "data": alerts}


@app.get(
    "/alerts/latest",
    tags=["알림"],
    summary="최신 알림 1개",
    description="가장 최근에 저장된 알림 한 건을 돌려줍니다.",
)
def get_latest_alert(db: Session = Depends(get_db)):
    alert = (
        db.query(Alert)
        .order_by(Alert.created_at.desc())
        .first()
    )
    return {"status": "ok", "data": alert}


@app.get(
    "/threshold",
    tags=["임계값"],
    summary="임계값 조회",
    description="API 메모리에 저장된 온도·습도 임계값을 돌려줍니다.",
)
def get_threshold():
    return {"status": "ok", "data": thresholds}


@app.post(
    "/threshold",
    tags=["임계값"],
    summary="임계값 설정",
    description=(
        "온도(temp), 습도(humidity) 임계값을 바꿉니다. 보낸 항목만 바뀝니다. "
        "값은 API 메모리에만 저장되어 서버를 다시 시작하면 초기값으로 돌아갑니다. "
        "알림 판정(mqtt_client.py)은 별도의 고정값을 사용하므로, 이 값은 아직 알림 판정에 연결되어 있지 않습니다."
    ),
)
def set_threshold(data: dict):
    if "temp" in data:
        thresholds["temp"] = data["temp"]
    if "humidity" in data:
        thresholds["humidity"] = data["humidity"]
    return {"status": "ok", "updated": thresholds}
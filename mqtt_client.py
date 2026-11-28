import os
import paho.mqtt.client as mqtt
import json
from database import SessionLocal
from models import SensorData, Alert

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")

TEMP_THRESHOLD = 30.0
HUMIDITY_THRESHOLD = 80.0


def on_connect(client, userdata, flags, rc):
    print(f"[MQTT] Connected. Code: {rc}")
    client.subscribe("farm/sensor")
    print("[MQTT] Subscribed to farm/sensor")


def on_message(client, userdata, msg):
    data = json.loads(msg.payload.decode())
    print(f"[MQTT] Received: temp={data['temp']}C humidity={data['humidity']}%")

    db = SessionLocal()

    try:
        sensor = SensorData(
            device_id=data.get('device_id'),
            temp=data['temp'],
            humidity=data['humidity'],
        )
        db.add(sensor)

        if data['temp'] > TEMP_THRESHOLD:
            db.add(Alert(
                message=f"Temperature over threshold: {data['temp']}C",
                temp=data['temp'],
                humidity=data['humidity'],
            ))
            print(f"[ALERT] temp over threshold: {data['temp']}C")

        if data['humidity'] > HUMIDITY_THRESHOLD:
            db.add(Alert(
                message=f"Humidity over threshold: {data['humidity']}%",
                temp=data['temp'],
                humidity=data['humidity'],
            ))
            print(f"[ALERT] humidity over threshold: {data['humidity']}%")

        db.commit()
        print("[DB] Saved")
    except Exception as e:
        db.rollback()
        print(f"[ERROR] DB save failed: {e}")
    finally:
        db.close()


client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_HOST, 1883)
print("[MQTT] Connecting to broker...")
client.loop_forever()
import serial
import json
import paho.mqtt.client as mqtt

DEVICE_ID = 1  # device registered with POST /device

mqtt_client = mqtt.Client()
mqtt_client.connect("localhost", 1883)
mqtt_client.loop_start()
print("[BRIDGE] MQTT connected")

num = serial.Serial('COM3', 9600)
print("[BRIDGE] Serial connection, Listening on COM3...")

while True:
    line = num.readline().decode('utf-8').strip()
    data = json.loads(line)
    data["device_id"] = DEVICE_ID
    print(f"[SERIAL] temp: {data['temp']}C humidity: {data['humidity']}%")

    mqtt_client.publish("farm/sensor", json.dumps(data))
    print("[MQTT] Published to farm/sensor")
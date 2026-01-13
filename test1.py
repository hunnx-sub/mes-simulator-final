import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime
import threading

# ==========================================
# MQTT 브로커 설정
# ==========================================
BROKER = 'localhost'
PORT = 1883

TOPIC_SENSOR = 'factory/sensor'   # 센서 데이터
TOPIC_PLC = 'factory/plc'          # PLC 생산 완료 신호

# ==========================================
# 설비 정보
# ==========================================
EQUIPMENTS = ['EQ-001', 'EQ-002', 'EQ-003', 'EQ-004']

CYCLE_TIMES = {
    'EQ-001': 8,
    'EQ-002': 10,
    'EQ-003': 5,
    'EQ-004': 15
}

production_counters = {eq: 0 for eq in EQUIPMENTS}
mqtt_client = None

# ==========================================
# MQTT 콜백
# ==========================================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"✅ MQTT 브로커 연결 성공: {BROKER}:{PORT}")
    else:
        print(f"❌ MQTT 브로커 연결 실패: {rc}")

def on_publish(client, userdata, mid):
    pass

# ==========================================
# 센서 데이터 생성 (Humidity 추가)
# ==========================================
def generate_sensor_data(equipment_id):
    base_temp = 70
    base_pressure = 120
    base_vibration = 2.5
    base_humidity = 55  # 일반적인 실내 습도 기준 (40~60%)

    temperature = round(base_temp + random.uniform(-10, 20), 2)
    pressure = round(base_pressure + random.uniform(-20, 40), 2)
    vibration = round(base_vibration + random.uniform(-1, 1), 2)
    humidity = round(base_humidity + random.uniform(-15, 25), 2)  # 40~80%

    # 10% 확률 비정상 상황
    if random.random() < 0.1:
        if random.choice([True, False]):
            temperature = round(base_temp + random.uniform(15, 30), 2)
        else:
            pressure = round(base_pressure + random.uniform(35, 60), 2)

    speed = random.randint(950, 1000)

    timestamp = datetime.now().isoformat()
    timestamp_ms = int(datetime.now().timestamp() * 1000)

    return {
        'equipment_id': equipment_id,
        'temperature': temperature,
        'pressure': pressure,
        'humidity': humidity,          # ✅ 습도 추가
        'vibration': vibration,
        'speed': speed,
        'timestamp': timestamp,
        'timestamp_ms': timestamp_ms
    }

# ==========================================
# 1. 센서 데이터 전송 스레드 (1초 주기)
# ==========================================
def sensor_thread():
    global mqtt_client
    print("📊 센서 데이터 전송 스레드 시작")

    while True:
        for equipment_id in EQUIPMENTS:
            sensor_data = generate_sensor_data(equipment_id)

            topic = f"{TOPIC_SENSOR}/{equipment_id}"
            payload = json.dumps(sensor_data)
            result = mqtt_client.publish(topic, payload)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                print(
                    f"📊 [센서] {equipment_id} | "
                    f"T={sensor_data['temperature']}°C, "
                    f"P={sensor_data['pressure']}kPa, "
                    f"H={sensor_data['humidity']}%, "
                    f"V={sensor_data['vibration']}mm/s, "
                    f"RPM={sensor_data['speed']}"
                )

        time.sleep(1)

# ==========================================
# 2. PLC 생산 완료 신호 스레드
# ==========================================
def plc_production_thread(equipment_id):
    global mqtt_client

    cycle_time = CYCLE_TIMES[equipment_id]
    print(f"🏭 [{equipment_id}] PLC 가동 시작 (사이클 {cycle_time}s)")

    initial_delay = EQUIPMENTS.index(equipment_id) * 2
    time.sleep(initial_delay)

    while True:
        time.sleep(cycle_time)

        production_counters[equipment_id] += 1
        is_defect = random.random() < 0.05

        plc_signal = {
            'equipment_id': equipment_id,
            'signal_type': 'PRODUCTION_COMPLETE',
            'count': 1,
            'cumulative': production_counters[equipment_id],
            'is_defect': is_defect,
            'cycle_time': cycle_time,
            'timestamp': datetime.now().isoformat(),
            'timestamp_ms': int(datetime.now().timestamp() * 1000)
        }

        topic = f"{TOPIC_PLC}/{equipment_id}"
        payload = json.dumps(plc_signal)
        result = mqtt_client.publish(topic, payload)

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            status = "❌ 불량" if is_defect else "✅ 정상"
            print(f"🏭 [PLC] {equipment_id} 생산 완료 +1 ({status}) | 누적 {production_counters[equipment_id]}")

# ==========================================
# 메인
# ==========================================
def main():
    global mqtt_client

    try:
        mqtt_client = mqtt.Client()
        mqtt_client.on_connect = on_connect
        mqtt_client.on_publish = on_publish

        mqtt_client.connect(BROKER, PORT, 60)
        mqtt_client.loop_start()

        time.sleep(1)

        threading.Thread(target=sensor_thread, daemon=True).start()

        for equipment_id in EQUIPMENTS:
            threading.Thread(
                target=plc_production_thread,
                args=(equipment_id,),
                daemon=True
            ).start()

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n⏹️ 시뮬레이터 종료")
        print("📊 최종 생산 실적")
        for eq, cnt in production_counters.items():
            print(f"{eq}: {cnt}개")
        mqtt_client.loop_stop()
        mqtt_client.disconnect()

    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        mqtt_client.loop_stop()
        mqtt_client.disconnect()

# ==========================================
if __name__ == "__main__":
    main()

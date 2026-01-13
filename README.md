## MQTT 데이터 시뮬레이터 (Python)

본 프로젝트에는 MQTT Broker로 센서 및 PLC 데이터를 발행하는 **Python 기반 MQTT 데이터 시뮬레이터**가 포함되어 있습니다.  
실제 설비(Arduino/PLC) 대신 임의 데이터를 주기적으로 생성하여 프론트엔드 및 백엔드 연동 테스트에 사용합니다.

---

## 사전 준비 사항

- Python 3.x
- MQTT Broker (예: Mosquitto)
- Python 패키지: `paho-mqtt`

패키지 설치:
```bash
pip install paho-mqtt
```

Mosquitto 실행 예시:
```bash
mosquitto -p 1883
```

---

## 실행 방법

```bash
python simulator.py
```

- 기본적으로 `localhost:1883` MQTT Broker에 연결합니다.
- Broker 주소 또는 포트가 다를 경우 코드 내 다음 부분을 수정합니다.

```python
client.connect("localhost", 1883)
```

---

## 토픽(Topic) 구조

### 센서 데이터
```
factory/sensor/{equipment_id}
```

### PLC 생산 완료 신호
```
factory/plc/{equipment_id}
```

### 설비 ID 목록
- EQ-001
- EQ-002
- EQ-003
- EQ-004

---

## 전송 주기

- **센서 데이터**: 모든 설비에 대해 1초 주기 전송
- **PLC 생산 완료 신호**: 설비별 사이클 타임 기준 전송

```python
CYCLE_TIMES = {
    'EQ-001': 8,
    'EQ-002': 10,
    'EQ-003': 5,
    'EQ-004': 15
}
```

---

## Payload 스키마 요약

### 센서 데이터 (`factory/sensor/{equipment_id}`)

| 필드명 | 설명 |
|------|------|
| equipment_id | 설비 ID |
| temperature | 온도 |
| pressure | 압력 |
| vibration | 진동 |
| humidity | 습도 |
| speed | RPM |
| timestamp | 문자열 타임스탬프 |
| timestamp_ms | epoch milliseconds |

---

### PLC 생산 완료 신호 (`factory/plc/{equipment_id}`)

| 필드명 | 설명 |
|------|------|
| equipment_id | 설비 ID |
| signal_type | 신호 타입 (`PRODUCTION_COMPLETE`) |
| count | 이벤트당 생산 수 |
| cumulative | 누적 생산량 |
| is_defect | 불량 여부 |
| cycle_time | 사이클 타임(초) |
| timestamp | 문자열 타임스탬프 |
| timestamp_ms | epoch milliseconds |

---

## 비정상 데이터 시뮬레이션

- 센서 데이터는 일정 확률로 비정상 값(온도 과열, 압력 과다)을 발생시켜
  알람 및 예외 처리 테스트가 가능하도록 구성되어 있습니다.
- PLC 생산 완료 이벤트에는 `is_defect` 필드를 포함하여 불량률 계산 및
  대시보드 시각화에 활용할 수 있습니다.

---

## 선생님 제공 코드와의 차이점

본 MQTT 시뮬레이터는 수업에서 제공된 예제 코드와 달리,
프론트엔드·백엔드 연동 및 데이터 시각화를 고려하여 수정된 부분이 있습니다..

> 과제 제출 및 평가 시 혼선 방지를 위한 설명입니다.

---

## 참고

- 본 시뮬레이터는 개발 및 테스트 목적이며, 실제 설비 제어용이 아닙니다.

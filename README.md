# Hospital Network Simulation

## 1. 프로젝트 개요

컴퓨터네트워크 교과목 최종 프로젝트로, 혼잡한 병원 무선 네트워크 환경에서 Critical Traffic을 보호하기 위한 QoS 및 Hybrid Wireless Network의 성능을 비교·분석하였다.

Python과 SimPy를 활용하여 패킷 단위의 이산사건 시뮬레이션을 구현하고, 트래픽 유형별 평균 End-to-End 지연과 패킷 손실률을 분석하였다.

## 2. 네트워크 비교 시나리오

| 시나리오 | 네트워크 구성 | 패킷 처리 방식 |
|---|---|---|
| A | Single Network | FIFO |
| B | Single Network | QoS |
| C | Hybrid Wireless Network | FIFO |
| D | Hybrid Wireless Network | QoS |

- 트래픽 유형: Alarm, ECG, General
- QoS 우선순위: Alarm > ECG > General
- Hybrid 경로 구성: Critical Traffic(5G), General Traffic(Wi-Fi)

실제 무선 프로토콜을 직접 구현하지 않고 독립적인 전송 경로로 추상화하였다.

## 3. 실험 구성

| 실험 | 실험 내용 | Single | Hybrid |
|---|---|---|---|
| 실험 1 | General Traffic 부하 증가 | 10 Mbps | 10 + 10 Mbps |
| 실험 2 | ECG 장치 수 증가 | 10 Mbps | 10 + 10 Mbps |
| 실험 3 | 총 전송 용량 통제 및 General Traffic 부하 증가 | 20 Mbps | 10 + 10 Mbps |
| 실험 4 | 총 전송 용량 통제 및 ECG 장치 수 증가 | 20 Mbps | 10 + 10 Mbps |

각 실험 조건에서 트래픽 생성 시간을 300초로 설정하고 10회씩 반복 실험을 수행하였다.

## 4. 프로젝트 파일 구성

| 파일명 | 기능 |
|---|---|
| traffic.py | 트래픽 생성 모델 |
| network.py | FIFO 및 QoS 네트워크 모델 |
| hybrid.py | Hybrid Wireless Network 모델 |
| main.py | 초기 모델 실행 및 성능 비교 |
| test_network.py | 네트워크 모델 동작 검증 |
| experiment.py | 실험 1 |
| experiment2.py | 실험 2 |
| experiment3.py | 실험 3 |
| experiment4.py | 실험 4 |
| analysis.py | 데이터 통합, 통계 분석, 성능 비교 및 시각화 |
| results/ | 실험 데이터 및 분석 결과 |

## 5. 실행 방법

### 라이브러리 설치

`python -m pip install simpy pandas matplotlib`

### 네트워크 모델 동작 검증

`python test_network.py`

### 성능 비교 실험

`python experiment.py`

`python experiment2.py`

`python experiment3.py`

`python experiment4.py`

### 실험 결과 분석

`python analysis.py`

실험 3과 4에서는 기존 실험과 조건이 동일한 시나리오 C, D의 결과를 재사용하므로 실험 1과 2의 결과가 필요하다.

## 6. 개발 이력 및 참고사항

프로젝트는 개발 환경 구성, 트래픽 생성 모델 구현, FIFO 및 QoS 모델 구현, Hybrid 모델 구현, 동작 검증, 반복 실험 및 결과 분석 순으로 진행하였다.

단계별 개발 및 수정 내역은 Git 커밋 이력을 통해 관리하였다.

세부 실험 결과 및 연구의 한계는 최종보고서에 기술하였다.
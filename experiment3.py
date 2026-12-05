# 총 전송 용량 통제 + 실험1(General 부하 증가 실험) 다시 진행
# 기존 실험에서는 Single과 Hybrid의 총 전송 용량이 달랐기 때문에 공정한 비교에 한계가 있었음
# 이번 실험에서는 총 전송 용량을 20Mbps로 통일

import simpy
import csv
import os

from traffic import generate_alarm, generate_ecg, generate_general
from network import FIFO_Network, QoS_Network
from hybrid import Hybrid_Network


# 실험 기본 설정
SIM_TIME = 300.0 # 시뮬레이션 시간 (초)
REPEAT = 10 # 반복 횟수
GENERAL_LOADS = [1, 3, 5, 7, 9, 11, 13, 17, 19, 21, 23] # General 트래픽 부하
ECG_DEVICES = 10 # ECG 장치 수
ALARM_DEVICES = 10 # Alarm 장치 수

OUTPUT_FILE = "results/raw/experiment3.csv"


# 시나리오별 네트워크 생성
def create_network(env, scenario):

    if scenario == "A":
        return FIFO_Network(env, rate_mbps=20)

    elif scenario == "B":
        return QoS_Network(env, rate_mbps=20)

    elif scenario == "C":
        return Hybrid_Network(env, use_qos=False)

    elif scenario == "D":
        return Hybrid_Network(env, use_qos=True)

    else:
        raise ValueError("잘못된 시나리오")


# 생성 시각에 맞춰 패킷 전달
def send_packets(env, network, packets):

    for packet in packets:
        yield env.timeout(max(0, packet[0] - env.now))
        network.arrive(packet)


# 개별 시나리오 실행 및 검증
def run_scenario(scenario, packets):

    env = simpy.Environment()
    network = create_network(env, scenario)

    env.process(send_packets(env, network, packets))
    env.run()

    received = network.received
    dropped = network.dropped

    # 전체 패킷 수 검증
    assert len(packets) == len(received) + len(dropped), \
        "패킷 수 불일치"

    return received, dropped


# 트래픽별 측정 결과(지연, 손실률) 계산
def calculate_metrics(packets, received, dropped, kind):

    generated_count = sum(
        1 for packet in packets if packet[1] == kind
    )

    delays = [
        delay for packet_kind, delay in received
        if packet_kind == kind
    ]

    received_count = len(delays)

    dropped_count = sum(
        1 for packet in dropped if packet[1] == kind
    )

    # 트래픽별 패킷 수 검증
    assert generated_count == received_count + dropped_count, \
        "트래픽별 패킷 수 불일치"

    # 평균 지연 계산 (ms)
    avg_delay = (
        sum(delays) / received_count * 1000
        if received_count > 0 else None
    )

    # 패킷 손실률 계산 (%)
    loss_ratio = (
        dropped_count / generated_count * 100
        if generated_count > 0 else None
    )

    return [
        generated_count,
        received_count,
        dropped_count,
        avg_delay,
        loss_ratio
    ]


# 실험 1 자동 실행
def main():

    os.makedirs("results/raw", exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file)

        # CSV 열 이름 작성
        writer.writerow([
            "scenario",
            "general_load_mbps",
            "ecg_devices",
            "alarm_devices",
            "repeat",
            "alarm_seed",
            "general_seed",
            "traffic_type",
            "generated",
            "received",
            "dropped",
            "avg_delay_ms",
            "loss_ratio_percent"
        ])

        # General 부하 변경
        for load in GENERAL_LOADS:

            # 조건별 반복 실행
            for repeat in range(REPEAT):

                alarm_seed = 100 + repeat
                general_seed = 200 + repeat

                # 동일 회차에서 사용할 패킷 생성
                alarm = generate_alarm(
                    SIM_TIME, ALARM_DEVICES, alarm_seed
                )

                ecg = generate_ecg(
                    SIM_TIME, ECG_DEVICES
                )

                general = generate_general(
                    SIM_TIME, load, general_seed
                )

                packets = sorted(alarm + ecg + general)

                # 13이하인 경우 C, D는 기존 실험과 네트워크 설정이 동일하므로 기존 데이터를 재사용
                if load <= 13:
                    scenarios = ["A", "B"]
                else: # 초과하는 경우 기존에 실험하지 않았던 부하 조건이므로 A~D 모두 실행
                    scenarios = ["A", "B", "C", "D"]

                for scenario in scenarios:

                    received, dropped = run_scenario(
                        scenario, packets
                    )

                    # 트래픽별 결과 저장
                    for kind in ["Alarm", "ECG", "General"]:

                        metrics = calculate_metrics(
                            packets, received, dropped, kind
                        )

                        writer.writerow([
                            scenario,
                            load,
                            ECG_DEVICES,
                            ALARM_DEVICES,
                            repeat + 1,
                            alarm_seed,
                            general_seed,
                            kind
                        ] + metrics)

                    file.flush()

                    print(
                        f"부하: {load}Mbps | "
                        f"반복: {repeat + 1}/{REPEAT} | "
                        f"시나리오: {scenario} 완료"
                    )

    print("\n실험 완료")
    print("결과 저장 위치:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
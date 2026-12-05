# 본실험에서는 여러 조건을 자동으로 변경하면서 반복 실행
# 실험2 - ECG 장치 수 증가에 따른 성능 비교
# => 의료 트래픽 자체의 혼잡이 발생했을 때 QoS와 Hybrid 네트워크가 얼마나 효과적인지 확인
# 실험1에서 동일한 결과를 보였던 시나리오 C와 D의 성능 차이를 확인하는 것이 핵심!

import simpy
import csv
import os

from traffic import generate_alarm, generate_ecg, generate_general
from network import FIFO_Network, QoS_Network
from hybrid import Hybrid_Network


# 실험 기본 설정
SIM_TIME = 300.0 # 시뮬레이션 시간 (초)
REPEAT = 10 # 반복 횟수
GENERAL_LOAD = 1 # General 트래픽 부하 (1Mbps)
ECG_DEVICE_COUNTS = [50, 100, 150, 200, 250, 300, 350] # ECG 장치 수
ALARM_DEVICES = 10 # Alarm 장치 수

OUTPUT_FILE = "results/raw/experiment2.csv"


# 시나리오별 네트워크 생성
def create_network(env, scenario):

    if scenario == "A":
        return FIFO_Network(env, rate_mbps=10)

    elif scenario == "B":
        return QoS_Network(env, rate_mbps=10)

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



# 실험 2 자동 실행
def main():

    os.makedirs("results/raw", exist_ok=True)

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file)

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

        # ECG 장치 수 변경
        for devices in ECG_DEVICE_COUNTS:

            # 조건별 반복 실행
            for repeat in range(REPEAT):

                alarm_seed = 100 + repeat
                general_seed = 200 + repeat

                alarm = generate_alarm(
                    SIM_TIME, ALARM_DEVICES, alarm_seed
                )

                ecg = generate_ecg(
                    SIM_TIME, devices
                )

                general = generate_general(
                    SIM_TIME, GENERAL_LOAD, general_seed
                )

                packets = sorted(alarm + ecg + general)

                # 동일한 패킷으로 A~D 실행
                for scenario in ["A", "B", "C", "D"]:

                    received, dropped = run_scenario(
                        scenario, packets
                    )

                    for kind in ["Alarm", "ECG", "General"]:

                        metrics = calculate_metrics(
                            packets, received, dropped, kind
                        )

                        writer.writerow([
                            scenario,
                            GENERAL_LOAD,
                            devices,
                            ALARM_DEVICES,
                            repeat + 1,
                            alarm_seed,
                            general_seed,
                            kind
                        ] + metrics)

                    file.flush()

                    print(
                        f"ECG 장치: {devices}대 | "
                        f"반복: {repeat + 1}/{REPEAT} | "
                        f"시나리오: {scenario} 완료"
                    )

    print("\n실험 완료")
    print("결과 저장 위치:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

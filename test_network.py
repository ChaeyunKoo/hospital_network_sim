# 검증 1단계
# 기존 네트워크의 동작을 검증하기 위한 코드
# 무작위로 수십만 개의 패킷을 생성하지 않고, 직접 지정한 패킷 4개만 전송
# 처리율은 임시로 0.1Mbps로 설정

# 검증 2단계
# 버퍼 용량 및 패킷 폐기 검증
# 현재 네트워크는 버퍼가 가득 차면 새로 도착한 패킷을 폐기하는 Tail Drop 방식 사용
# 검증을 쉽게 하기 위해 버퍼 크기를 100개 -> 2개로 임시 설정
# 처리율은 이전 검증과 동일하게 0.1Mbps로 설정

# 검증 3단계
# Hybrid 경로 분리 검증과 패킷 수 일치 검증
# 우리가 설계한 Hybrid 네트워크에서 패킷 종류에 따라 올바른 경로로 전달되는지 확인하는 과정

import simpy
from network import FIFO_Network, QoS_Network
from hybrid import Hybrid_Network

# 검증용 패킷 직접 설정
# (생성 시각, 종류, 크기, 장치 번호)
packets = [
    (0.000, "General", 1000, 0),
    (0.001, "General", 1000, 0),
    (0.002, "ECG", 500, 1),
    (0.003, "Alarm", 200, 2)
]


def send_packets(env, network):
    for packet in packets:
        # 패킷 생성 시각까지 대기
        yield env.timeout(packet[0] - env.now)

        # 네트워크에 패킷 전달
        network.arrive(packet)


def test_order(network_class, expected): # 전송 순서 검증
    env = simpy.Environment()

    # 검증을 위해 낮은 처리율 설정
    network = network_class(env, rate_mbps=0.1)

    env.process(send_packets(env, network))

    # 남은 이벤트가 없을 때까지 실행
    env.run()

    # 수신된 패킷의 종류를 순서대로 저장
    actual = [
        kind for kind, delay in network.received
    ]

    print("예상 순서:", " -> ".join(expected))
    print("실제 순서:", " -> ".join(actual))

    # 예상 순서와 실제 순서 비교
    assert actual == expected, "전송 순서 오류"
    assert len(network.dropped) == 0, "패킷 손실 발생"

    print("검증 성공")


print("[FIFO 검증]")
test_order(
    FIFO_Network,
    ["General", "General", "ECG", "Alarm"]
)

print("\n[QoS 및 비선점 방식 검증]")
test_order(
    QoS_Network,
    ["General", "Alarm", "ECG", "General"]
)


def test_buffer(network_class):
    env = simpy.Environment()

    network = network_class(
        env, rate_mbps=0.1, buffer_size=2
    )

    env.process(send_packets(env, network))
    env.run()

    received = len(network.received)
    dropped = len(network.dropped)

    print("생성 패킷:", len(packets))
    print("수신 패킷:", received)
    print("손실 패킷:", dropped)
    print("폐기된 패킷:", network.dropped)

    assert received == 3, "수신 패킷 수 오류"
    assert dropped == 1, "손실 패킷 수 오류"
    assert network.dropped[0] == packets[3], "폐기 대상 오류"

    print("검증 성공")


print("\n[FIFO 버퍼 검증]")
test_buffer(FIFO_Network)

print("\n[QoS 버퍼 검증]")
test_buffer(QoS_Network)


def test_hybrid(use_qos):
    env = simpy.Environment()
    network = Hybrid_Network(env, use_qos=use_qos)

    env.process(send_packets(env, network))
    env.run()

    critical = [
        kind for kind, delay in network.critical.received
    ]

    general = [
        kind for kind, delay in network.general.received
    ]

    print("5G 경로 수신:", critical)
    print("Wi-Fi 경로 수신:", general)

    assert sorted(critical) == ["Alarm", "ECG"], "5G 경로 분리 오류"
    assert general == ["General", "General"], "Wi-Fi 경로 분리 오류"
    assert len(network.dropped) == 0, "패킷 손실 발생"

    print("검증 성공")


print("\n[Hybrid + FIFO 경로 검증]")
test_hybrid(False)

print("\n[Hybrid + QoS 경로 검증]")
test_hybrid(True)


def test_packet_count(network):
    env = network.env

    env.process(send_packets(env, network))
    env.run()

    generated = len(packets)
    received = len(network.received)
    dropped = len(network.dropped)

    print("생성 패킷:", generated)
    print("수신 패킷:", received)
    print("손실 패킷:", dropped)

    # 모든 생성된 패킷 수 = 수신된 패킷 수 + 손실된 패킷 수
    # 위 조건이 성립하지 않으면 패킷 처리 과정에서 문제가 발생했음을 의미
    assert generated == received + dropped, "패킷 수 불일치" 

    print("검증 성공")


print("\n[A: Single + FIFO 패킷 수 검증]")
test_packet_count(
    FIFO_Network(simpy.Environment(), rate_mbps=0.1, buffer_size=2)
)

print("\n[B: Single + QoS 패킷 수 검증]")
test_packet_count(
    QoS_Network(simpy.Environment(), rate_mbps=0.1, buffer_size=2)
)

print("\n[C: Hybrid + FIFO 패킷 수 검증]")
test_packet_count(
    Hybrid_Network(simpy.Environment(), use_qos=False)
)

print("\n[D: Hybrid + QoS 패킷 수 검증]")
test_packet_count(
    Hybrid_Network(simpy.Environment(), use_qos=True)
)

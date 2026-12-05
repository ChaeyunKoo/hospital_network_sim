import pandas as pd
import os
import matplotlib.pyplot as plt


# 데이터 저장 경로
RAW_DIR = "results/raw"
PROCESSED_DIR = "results/processed"
FIGURE_DIR = "results/figures"

def merge_data():

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    # 기존 실험 데이터 불러오기
    exp1 = pd.read_csv(f"{RAW_DIR}/experiment1.csv")
    exp2 = pd.read_csv(f"{RAW_DIR}/experiment2.csv")
    exp3 = pd.read_csv(f"{RAW_DIR}/experiment3.csv")
    exp4 = pd.read_csv(f"{RAW_DIR}/experiment4.csv")

    # 실험 1, 2에서 재사용할 C, D 데이터 추출
    exp1_cd = exp1[exp1["scenario"].isin(["C", "D"])]
    exp2_cd = exp2[exp2["scenario"].isin(["C", "D"])]

    # 실험 3, 4 데이터 통합
    exp3_merged = pd.concat(
        [exp3, exp1_cd], ignore_index=True
    )

    exp4_merged = pd.concat(
        [exp4, exp2_cd], ignore_index=True
    )

    # 데이터 정렬
    exp3_merged = exp3_merged.sort_values(
        ["general_load_mbps", "repeat",
         "scenario", "traffic_type"]
    )

    exp4_merged = exp4_merged.sort_values(
        ["ecg_devices", "repeat",
         "scenario", "traffic_type"]
    )

    # 데이터 행 수 검증
    assert len(exp3_merged) == 1320, "실험 3 행 수 오류"
    assert len(exp4_merged) == 840, "실험 4 행 수 오류"

    # 중복 실험 조건 검증
    keys = [
        "scenario", "general_load_mbps",
        "ecg_devices", "alarm_devices",
        "repeat", "traffic_type"
    ]

    assert not exp3_merged.duplicated(keys).any(), \
        "실험 3 중복 데이터 발생"

    assert not exp4_merged.duplicated(keys).any(), \
        "실험 4 중복 데이터 발생"

    # 통합 데이터 저장
    exp3_merged.to_csv(
        f"{PROCESSED_DIR}/experiment3_merged.csv",
        index=False, encoding="utf-8-sig"
    )

    exp4_merged.to_csv(
        f"{PROCESSED_DIR}/experiment4_merged.csv",
        index=False, encoding="utf-8-sig"
    )

    print("실험 3 통합 데이터:", len(exp3_merged), "행")
    print("실험 4 통합 데이터:", len(exp4_merged), "행")
    print("데이터 통합 완료")


# 반복 실험 통계 처리
def calculate_statistics():

    # 분석 대상 파일
    experiment_files = {
        1: f"{RAW_DIR}/experiment1.csv",
        2: f"{RAW_DIR}/experiment2.csv",
        3: f"{PROCESSED_DIR}/experiment3_merged.csv",
        4: f"{PROCESSED_DIR}/experiment4_merged.csv"
    }

    # 동일 실험 조건을 구분하기 위한 기준
    group_columns = [
        "scenario",
        "general_load_mbps",
        "ecg_devices",
        "alarm_devices",
        "traffic_type"
    ]

    for exp_num, file_path in experiment_files.items():

        df = pd.read_csv(file_path)

        # 조건별 평균 및 표준편차 계산
        summary = df.groupby(
            group_columns, as_index=False
        ).agg(
            repeat_count=("repeat", "nunique"),

            delay_valid_count=("avg_delay_ms", "count"),
            delay_mean_ms=("avg_delay_ms", "mean"),
            delay_std_ms=("avg_delay_ms", "std"),

            loss_valid_count=("loss_ratio_percent", "count"),
            loss_mean_percent=("loss_ratio_percent", "mean"),
            loss_std_percent=("loss_ratio_percent", "std")
        )

        # 반복 횟수 검증
        assert (summary["repeat_count"] == 10).all(), \
            f"실험 {exp_num} 반복 횟수 오류"

        # 유효한 측정값 개수 확인
        if (
            (summary["delay_valid_count"] != 10).any()
            or (summary["loss_valid_count"] != 10).any()
        ):
            print(f"실험 {exp_num}: 일부 측정값 누락 확인 필요")

        # 통계 처리 결과 저장
        output_path = (
            f"{PROCESSED_DIR}/experiment{exp_num}_summary.csv"
        )

        summary.to_csv(
            output_path,
            index=False,
            encoding="utf-8-sig"
        )

        print(
            f"실험 {exp_num} 통계 처리 완료 | "
            f"{len(summary)}행"
        )

    print("\n전체 실험 통계 처리 완료")


# 최종보고서용 그래프 제작
def create_figures():

    os.makedirs(FIGURE_DIR, exist_ok=True)

    # 시나리오별 그래프 스타일
    styles = {
        "A": {
            "label": "A: Single + FIFO",
            "color": "#0072B2",
            "marker": "o",
            "linestyle": "-"
        },
        "B": {
            "label": "B: Single + QoS",
            "color": "#D55E00",
            "marker": "s",
            "linestyle": "--"
        },
        "C": {
            "label": "C: Hybrid + FIFO",
            "color": "#009E73",
            "marker": "^",
            "linestyle": "-."
        },
        "D": {
            "label": "D: Hybrid + QoS",
            "color": "#CC79A7",
            "marker": "D",
            "linestyle": ":"
        }
    }

    # 실험별 X축 설정
    experiments = {
        1: ("general_load_mbps", "General Load (Mbps)"),
        2: ("ecg_devices", "Number of ECG Devices"),
        3: ("general_load_mbps", "General Load (Mbps)"),
        4: ("ecg_devices", "Number of ECG Devices")
    }

    # 성능 지표별 설정
    metrics = [
        (
            "delay_mean_ms",
            "delay_std_ms",
            "Mean End-to-End Delay (ms)",
            "delay"
        ),
        (
            "loss_mean_percent",
            "loss_std_percent",
            "Packet Loss Ratio (%)",
            "loss"
        )
    ]

    # 실험별 그래프 제작
    for exp_num, (x_col, x_label) in experiments.items():

        df = pd.read_csv(
            f"{PROCESSED_DIR}/experiment{exp_num}_summary.csv"
        )

        exp_dir = f"{FIGURE_DIR}/experiment{exp_num}"
        os.makedirs(exp_dir, exist_ok=True)

        # 트래픽 종류별 그래프 제작
        for kind in ["Alarm", "ECG", "General"]:

            traffic_df = df[df["traffic_type"] == kind]

            for mean_col, std_col, y_label, metric_name in metrics:

                fig, ax = plt.subplots(figsize=(8, 5))

                # 시나리오별 데이터 표시
                for scenario in ["A", "B", "C", "D"]:

                    data = traffic_df[
                        traffic_df["scenario"] == scenario
                    ].sort_values(x_col)

                    ax.errorbar(
                        data[x_col],
                        data[mean_col],
                        yerr=data[std_col],
                        **styles[scenario],
                        linewidth=1.8,
                        markersize=5,
                        capsize=3,
                        alpha=0.9
                    )

                # 그래프 제목 및 축 설정
                ax.set_title(
                    f"Experiment {exp_num}: {kind} - {y_label}",
                    fontsize=13
                )

                ax.set_xlabel(x_label, fontsize=11)
                ax.set_ylabel(y_label, fontsize=11)

                ax.set_xticks(
                    sorted(traffic_df[x_col].unique())
                )

                # Y축 범위 설정
                if metric_name == "loss":
                    ax.set_ylim(0, 100)
                else:
                    ax.set_ylim(bottom=0)

                ax.grid(
                    True,
                    linestyle="--",
                    alpha=0.3
                )

                ax.legend(fontsize=9, loc="best")

                fig.tight_layout()

                # 그래프 파일 저장
                filename = (
                    f"{exp_dir}/"
                    f"exp{exp_num}_{kind.lower()}_{metric_name}"
                )

                fig.savefig(
                    f"{filename}.png",
                    dpi=300,
                    bbox_inches="tight"
                )

                fig.savefig(
                    f"{filename}.svg",
                    bbox_inches="tight"
                )

                # 실험 2의 General 지연 로그 스케일 그래프 추가
                if (
                    exp_num == 2
                    and kind == "General"
                    and metric_name == "delay"
                ):
                    ax.set_ylim(auto=True)
                    ax.set_yscale("log")
                    ax.autoscale(axis="y")

                    ax.set_ylabel(
                        "Mean End-to-End Delay (ms, log scale)",
                        fontsize=11
                    )

                    fig.tight_layout()

                    fig.savefig(
                        f"{filename}_log.png",
                        dpi=300,
                        bbox_inches="tight"
                    )

                    fig.savefig(
                        f"{filename}_log.svg",
                        bbox_inches="tight"
                    )
                plt.close(fig)

        print(f"실험 {exp_num} 그래프 6개 제작 완료")

    print("\n전체 그래프 제작 완료")


# 시나리오별 성능 개선율 계산
def compare_performance():

    comparisons = [
        ("A", "B"),
        ("C", "D"),
        ("A", "C"),
        ("B", "D"),
        ("A", "D")
    ]

    keys = [
        "general_load_mbps",
        "ecg_devices",
        "alarm_devices",
        "traffic_type"
    ]

    for exp_num in range(1, 5):

        df = pd.read_csv(
            f"{PROCESSED_DIR}/experiment{exp_num}_summary.csv"
        )

        results = []

        for base, target in comparisons:

            # 비교 대상 시나리오 추출
            base_df = df[df["scenario"] == base]
            target_df = df[df["scenario"] == target]

            # 동일 실험 조건끼리 결합
            merged = pd.merge(
                base_df,
                target_df,
                on=keys,
                suffixes=("_base", "_target"),
                validate="one_to_one"
            )

            for _, row in merged.iterrows():

                base_delay = row["delay_mean_ms_base"]
                target_delay = row["delay_mean_ms_target"]

                base_loss = row["loss_mean_percent_base"]
                target_loss = row["loss_mean_percent_target"]

                # 평균 전송 지연 감소율 (%)
                delay_reduction = (
                    (base_delay - target_delay)
                    / base_delay * 100
                    if base_delay > 0 else None
                )

                # 패킷 손실률 감소율 (%)
                loss_reduction = (
                    (base_loss - target_loss)
                    / base_loss * 100
                    if base_loss > 0 else None
                )

                # 패킷 손실률 감소폭 (%p)
                loss_difference = base_loss - target_loss

                results.append({
                    "comparison": f"{base}_to_{target}",
                    "general_load_mbps": row["general_load_mbps"],
                    "ecg_devices": row["ecg_devices"],
                    "alarm_devices": row["alarm_devices"],
                    "traffic_type": row["traffic_type"],
                    "base_delay_ms": base_delay,
                    "target_delay_ms": target_delay,
                    "delay_reduction_percent": delay_reduction,
                    "base_loss_percent": base_loss,
                    "target_loss_percent": target_loss,
                    "loss_reduction_percent": loss_reduction,
                    "loss_difference_pp": loss_difference
                })

        result_df = pd.DataFrame(results)

        # 예상 데이터 행 수 검증
        expected_rows = len(df) // 4 * len(comparisons)

        assert len(result_df) == expected_rows, \
            f"실험 {exp_num} 비교 데이터 행 수 오류"

        # 비교 결과 저장
        result_df.to_csv(
            f"{PROCESSED_DIR}/experiment{exp_num}_comparison.csv",
            index=False,
            encoding="utf-8-sig"
        )

        print(
            f"실험 {exp_num} 성능 비교 완료 | "
            f"{len(result_df)}행"
        )

    print("\n전체 실험 성능 비교 완료")

if __name__ == "__main__":
    # merge_data()
    # calculate_statistics()
    # create_figures()
    compare_performance()

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go


def show_analysis():
    st.title("물리량 관계 분석")

    st.write(
        "독립변인과 통제변인을 설정하여 "
        "탄성파의 전파 특성을 정량적으로 분석합니다."
    )

    st.divider()

    st.subheader("1. 탐구 주제 선택")

    topic = st.radio(
        "분석할 물리량의 관계",
        [
            "전단 탄성률과 전단파 속력",
            "매질의 밀도와 전단파 속력",
            "진동수와 파장",
            "전단파 속력과 전단 탄성률"
        ]
    )

    st.divider()
    st.subheader("2. 통제변인 설정")

    if topic == "전단 탄성률과 전단파 속력":

        rho = st.slider(
            "매질의 밀도 (kg/m³)",
            900, 1200, 1000, 10
        )

        x = np.linspace(0.5, 16, 32)
        y = np.sqrt(x * 1000 / rho)

        x_label = "전단 탄성률 (kPa)"
        y_label = "전단파 속력 (m/s)"

        formula = r"v=\sqrt{\frac{G}{\rho}}"

        conclusion = (
            "밀도가 일정할 때 전단파의 속력은 "
            "전단 탄성률의 제곱근에 비례합니다. "
            "따라서 전단 탄성률이 4배 증가하면 "
            "전파 속력은 2배 증가합니다."
        )

        independent = "전단 탄성률"
        dependent = "전단파 속력"
        control = f"밀도: {rho} kg/m³"

    elif topic == "매질의 밀도와 전단파 속력":

        G = st.slider(
            "전단 탄성률 (kPa)",
            0.5, 16.0, 4.0, 0.5
        )

        x = np.linspace(900, 1200, 31)
        y = np.sqrt(G * 1000 / x)

        x_label = "매질의 밀도 (kg/m³)"
        y_label = "전단파 속력 (m/s)"

        formula = r"v\propto\frac{1}{\sqrt{\rho}}"

        conclusion = (
            "전단 탄성률이 일정할 때 밀도가 증가하면 "
            "전단파의 속력은 감소합니다. "
            "속력은 밀도의 제곱근에 반비례합니다."
        )

        independent = "매질의 밀도"
        dependent = "전단파 속력"
        control = f"전단 탄성률: {G} kPa"

    elif topic == "진동수와 파장":

        col1, col2 = st.columns(2)

        with col1:
            G = st.slider(
                "전단 탄성률 (kPa)",
                0.5, 16.0, 4.0, 0.5
            )

        with col2:
            rho = st.slider(
                "매질의 밀도 (kg/m³)",
                900, 1200, 1000, 10
            )

        v = np.sqrt(G * 1000 / rho)

        x = np.linspace(20, 100, 41)
        y = v / x * 100

        x_label = "진동수 (Hz)"
        y_label = "파장 (cm)"

        formula = r"\lambda=\frac{v}{f}"

        conclusion = (
            "이상적인 탄성 매질에서 전파 속력이 일정하면 "
            "파장은 진동수에 반비례합니다. "
            "진동수가 2배 증가하면 파장은 절반으로 감소합니다."
        )

        independent = "진동수"
        dependent = "파장"
        control = f"탄성률: {G} kPa, 밀도: {rho} kg/m³"

    else:

        rho = st.slider(
            "매질의 밀도 (kg/m³)",
            900, 1200, 1000, 10
        )

        x = np.linspace(0.5, 4, 36)
        y = rho * x ** 2 / 1000

        x_label = "전단파 속력 (m/s)"
        y_label = "전단 탄성률 (kPa)"

        formula = r"G=\rho v^2"

        conclusion = (
            "밀도가 일정할 때 전단 탄성률은 "
            "전단파 속력의 제곱에 비례합니다. "
            "이는 파동의 속력으로 조직의 탄성률을 "
            "추정하는 기본적인 물리학적 원리입니다."
        )

        independent = "전단파 속력"
        dependent = "전단 탄성률"
        control = f"밀도: {rho} kg/m³"

    st.divider()
    st.subheader("3. 탐구 변인")

    col1, col2, col3 = st.columns(3)

    col1.info(f"독립변인\n\n{independent}")
    col2.info(f"종속변인\n\n{dependent}")
    col3.info(f"통제변인\n\n{control}")

    st.divider()
    st.subheader("4. 물리량 변화 그래프")

    st.latex(formula)

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",
            line=dict(
                color="#269DAB",
                width=3
            ),
            marker=dict(size=6),
            name=y_label
        )
    )

    fig.update_layout(
        title=topic,
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="plotly_white",
        height=450,
        hovermode="closest"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()
    st.subheader("5. 시뮬레이션 데이터")

    df = pd.DataFrame({
        x_label: np.round(x, 3),
        y_label: np.round(y, 4)
    })

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    csv = df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="분석 데이터 CSV 다운로드",
        data=csv,
        file_name="mre_analysis.csv",
        mime="text/csv"
    )

    st.divider()
    st.subheader("6. 탐구 결과 해석")

    st.success(conclusion)

    st.info(
        "본 그래프와 데이터는 실제 환자의 측정값이 아니라 "
        "균질한 선형 탄성 매질을 가정하여 계산한 이론값입니다. "
        "실제 뇌 조직의 점탄성과 파동 감쇠 등은 "
        "본 분석에 포함되지 않습니다."
    )

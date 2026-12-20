
import streamlit as st
import plotly.graph_objects as go
from seismic import calculate_seismic, generate_waves

# 페이지 기본 설정
st.set_page_config(
    page_title="지진파 항공 시뮬레이션",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ 지진파 항공 시뮬레이션")
st.markdown(
    "지진파의 전달 특성과 비행 중 지진 체감 가능성을 분석합니다."
)

# 사이드바
with st.sidebar:
    st.header("⚙️ 시뮬레이션 조건 설정")

    magnitude = st.slider(
        "지진 규모 (Mw)",
        3.0, 9.0, 5.0, 0.1
    )

    depth = st.slider(
        "진원의 깊이 (km)",
        5, 100, 10
    )

    distance = st.slider(
        "진앙까지의 수평 거리 (km)",
        0, 200, 20
    )

    altitude = st.slider(
        "항공기 고도 (m)",
        0, 12000, 10000, 100
    )

    run = st.button(
        "시뮬레이션 실행",
        type="primary",
        use_container_width=True
    )

# 현재 설정값 표시
col1, col2, col3, col4 = st.columns(4)

col1.metric("지진 규모", f"Mw {magnitude:.1f}")
col2.metric("진원 깊이", f"{depth} km")
col3.metric("수평 거리", f"{distance} km")
col4.metric("항공기 고도", f"{altitude:,} m")

st.divider()

# 지진파 전달 시뮬레이션
st.subheader("🌊 지진파 전달 시뮬레이션")

if run:

    # 지진파 계산
    result = calculate_seismic(
        magnitude,
        depth,
        distance
    )

    st.success("지진파 계산 완료")

    # 계산 결과 표시
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "진원까지의 거리",
        f"{result['radius']:.2f} km"
    )

    c2.metric(
        "방출 에너지",
        f"{result['energy']:.2e} J"
    )

    c3.metric(
        "P파 도달 시간",
        f"{result['p_arrival']:.2f}초"
    )

    c4.metric(
        "S파 도달 시간",
        f"{result['s_arrival']:.2f}초"
    )

    # 지진파 파형 생성
    time, p_wave, s_wave = generate_waves(
        result["p_arrival"],
        result["s_arrival"]
    )

    # 그래프 생성
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=time,
        y=p_wave,
        name="P파",
        mode="lines",
        line=dict(
            color="#3498db",
            width=2
        )
    ))

    fig.add_trace(go.Scatter(
        x=time,
        y=s_wave,
        name="S파",
        mode="lines",
        line=dict(
            color="#e74c3c",
            width=2
        )
    ))

    # P파 도달 시간 표시
    fig.add_vline(
        x=result["p_arrival"],
        line_dash="dash",
        line_color="#3498db",
        annotation_text="P파 도달"
    )

    # S파 도달 시간 표시
    fig.add_vline(
        x=result["s_arrival"],
        line_dash="dash",
        line_color="#e74c3c",
        annotation_text="S파 도달"
    )

    fig.update_layout(
        title="시간에 따른 지진파 전파",
        xaxis_title="시간 (초)",
        yaxis_title="정규화된 상대 진폭",
        height=450,
        template="plotly_white",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "위 파형은 전파 특성을 설명하기 위한 "
        "가상의 정규화 파형이며 실제 관측 데이터가 아닙니다."
    )

    # 지진파 도달 시간 차이
    time_difference = (
        result["s_arrival"] - result["p_arrival"]
    )

    st.info(
        f"P파가 S파보다 약 {time_difference:.2f}초 먼저 도달합니다."
    )

else:

    st.info(
        "왼쪽에서 지진 조건을 설정하고 "
        "시뮬레이션 실행 버튼을 눌러 주세요."
    )

st.divider()

# 항공기 진동 분석
st.subheader("✈️ 항공기 진동 분석")

left, right = st.columns(2)

with left:

    st.markdown("### 지상에 있는 항공기")
    st.metric("최대 진동 가속도", "계산 전")
    st.caption("지면과의 접촉을 통한 진동 전달")

with right:

    st.markdown("### 비행 중인 항공기")
    st.metric("최대 진동 가속도", "계산 전")
    st.caption("대기 압력파를 통한 간접적인 영향")

st.divider()

# 물리적 원리
with st.expander("📚 시뮬레이션에 적용된 물리적 원리"):

    st.markdown("#### 1. 지진 방출 에너지의 근사식")

    st.latex(r"E = 10^{1.5M+4.8}")

    st.markdown(
        "지진 규모가 증가할수록 방출되는 에너지가 "
        "지수적으로 증가합니다."
    )

    st.markdown("#### 2. 진원까지의 거리")

    st.latex(r"r = \sqrt{d^2+h^2}")

    st.markdown(
        "진원의 깊이와 진앙까지의 수평 거리를 "
        "이용하여 진원까지의 직선거리를 계산합니다."
    )

    st.markdown("#### 3. 파동의 도달 시간")

    st.latex(r"t = \frac{r}{v}")

    st.markdown(
        "P파와 S파의 속력 차이에 의해 "
        "도달 시간의 차이가 발생합니다."
    )

    st.warning(
        "현재 모델은 균일한 지각과 일정한 파동 속력을 "
        "가정한 교육용 단순화 모델입니다. "
        "항공기의 실제 진동 및 체감 가능성은 아직 계산하지 않습니다."
    )

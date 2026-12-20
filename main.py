
import streamlit as st

st.set_page_config(
    page_title="지진파 항공 시뮬레이션",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ 지진파 항공 시뮬레이션")

st.markdown(
    "지진파의 전달 특성과 비행 중 지진 체감 가능성을 분석합니다."
)

# 시뮬레이션 조건 설정
with st.sidebar:
    st.header("시뮬레이션 조건 설정")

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

# 설정값 표시
col1, col2, col3, col4 = st.columns(4)

col1.metric("지진 규모", f"Mw {magnitude:.1f}")
col2.metric("진원 깊이", f"{depth} km")
col3.metric("수평 거리", f"{distance} km")
col4.metric("항공기 고도", f"{altitude:,} m")

st.divider()

# 시뮬레이션 화면
st.subheader("지진파 전달 시뮬레이션")

if run:
    st.success("시뮬레이션 조건 설정이 완료되었습니다.")
    st.info("물리 계산과 애니메이션은 다음 단계에서 추가합니다.")
else:
    st.info("왼쪽에서 조건을 설정하고 시뮬레이션 실행 버튼을 눌러 주세요.")

st.divider()

# 분석 결과
st.subheader("시뮬레이션 분석 결과")

left, right = st.columns(2)

with left:
    st.markdown("### 지상")
    st.metric("최대 진동 가속도", "측정 전")

with right:
    st.markdown("### 비행 중")
    st.metric("최대 진동 가속도", "측정 전")


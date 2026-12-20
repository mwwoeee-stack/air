
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
import json

from flight import calculate_flight


st.set_page_config(
    page_title="Flight Earthquake Simulator",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Flight Earthquake Simulator")
st.markdown("비행 중 지진 체감 가능성 탐구")


# 시뮬레이션 변수 설정
with st.sidebar:

    st.header("시뮬레이션 설정")

    magnitude = st.slider(
        "지진 규모 (Mw)", 3.0, 9.0, 5.0, 0.1
    )

    depth = st.slider(
        "진원의 깊이 (km)", 5, 100, 10
    )

    distance = st.slider(
        "진앙까지의 수평 거리 (km)", 0, 200, 20
    )

    altitude = st.slider(
        "항공기 고도 (m)", 0, 12000, 10000, 100
    )

    sensitivity = st.slider(
        "화면 흔들림 확대 배율",
        1, 1000, 100
    )

    st.caption(
        "확대 배율은 화면에만 적용되며 "
        "물리 계산 결과에는 영향을 주지 않습니다."
    )


# 물리량 계산
result = calculate_flight(
    magnitude,
    depth,
    distance,
    altitude
)

peak = result["peak_acceleration"]

col1, col2, col3 = st.columns(3)

col1.metric("지진 규모", f"Mw {magnitude:.1f}")
col2.metric("항공기 고도", f"{altitude:,} m")
col3.metric("최대 수직 가속도", f"{peak:.6f} m/s²")


# 탑승자 시점
st.subheader("탑승자 시점 시뮬레이션")

html = """
<style>
    body {
        margin: 0;
        font-family: Arial, sans-serif;
        color: white;
        background: #16202e;
    }

    #viewport {
        position: relative;
        height: 360px;
        overflow: hidden;
        border-radius: 16px;
        background: #222b38;
    }

    #cabin {
        position: absolute;
        inset: -35px;
        background: linear-gradient(
            110deg, #54606d, #d0d5db, #75818e
        );
        display: flex;
        align-items: center;
        justify-content: center;
    }

    #window {
        width: 225px;
        height: 300px;
        border-radius: 105px;
        border: 22px solid #e5e7eb;
        box-shadow:
            0 0 0 7px #7c8591,
            inset 0 0 15px #475569;
        overflow: hidden;
        position: relative;
        background: linear-gradient(
            #468ad0, #c6e7ff
        );
    }

    #outside {
        position: absolute;
        inset: 0;
        background: linear-gradient(
            #4c92db 0%,
            #bce1fc 55%,
            #eef5fa 75%
        );
    }

    .cloud {
        position: absolute;
        background: white;
        border-radius: 50%;
        opacity: 0.85;
    }

    #wing {
        position: absolute;
        left: 5%;
        top: 50%;
        width: 110%;
        height: 30px;
        background: linear-gradient(
            #ffffff, #929fae
        );
        clip-path: polygon(
            0 100%, 95% 0, 100% 35%, 60% 100%
        );
    }

    #ground {
        position: absolute;
        bottom: 0;
        width: 100%;
        height: 40%;
        background: #555c61;
        border-top: 6px solid #edf0f3;
    }

    .controls {
        display: flex;
        gap: 10px;
        padding: 12px;
        align-items: center;
    }

    button {
        cursor: pointer;
        background: #2563eb;
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 14px;
    }

    #status {
        padding: 10px;
        font-size: 14px;
    }
</style>

<div id="viewport">

    <div id="cabin">

        <div id="window">

            <div id="outside">

                <div class="cloud"
                    style="width:150px;height:40px;
                    left:-20px;top:60%;">
                </div>

                <div class="cloud"
                    style="width:200px;height:55px;
                    left:40px;top:75%;">
                </div>

                GROUND_LAYER

                <div id="wing"></div>

            </div>

        </div>

    </div>

</div>

<div class="controls">

    <button onclick="start()">▶ 재생</button>
    <button onclick="stop()">■ 정지</button>

    <span id="clock">0.0초</span>

</div>

<div id="status">시뮬레이션 대기 중</div>

<script>

    const times = TIME_DATA;
    const acceleration = ACC_DATA;
    const sensitivity = SENSITIVITY;

    let frame = null;
    let startTime = null;

    const cabin = document.getElementById("cabin");

    function animate(now) {

        if (startTime === null) {
            startTime = now;
        }

        // 실제 모의시간의 3배속 재생
        const elapsed = (now - startTime) / 1000 * 3;

        const duration = times[times.length - 1];

        const index = Math.min(
            times.length - 1,
            Math.floor(
                elapsed / duration * (times.length - 1)
            )
        );

        const a = acceleration[index];

        // 가속도를 시각적 흔들림으로 변환
        const shift = Math.max(
            -28,
            Math.min(28, a * sensitivity * 10)
        );

        cabin.style.transform =
            `translateY(${shift}px)`;

        document.getElementById("clock").innerText =
            Math.min(elapsed, duration).toFixed(1) + "초";

        document.getElementById("status").innerText =
            "현재 수직 가속도: "
            + a.toFixed(6) + " m/s²";

        if (elapsed < duration) {
            frame = requestAnimationFrame(animate);
        } else {
            stop();
            document.getElementById("status").innerText =
                "시뮬레이션 완료";
        }
    }

    function start() {

        stop();
        startTime = null;
        frame = requestAnimationFrame(animate);

    }

    function stop() {

        if (frame !== null) {
            cancelAnimationFrame(frame);
            frame = null;
        }

        cabin.style.transform = "translateY(0px)";

        document.getElementById("status").innerText =
            "시뮬레이션 정지";
    }

</script>
"""

html = html.replace(
    "TIME_DATA",
    json.dumps(result["time"].tolist())
)

html = html.replace(
    "ACC_DATA",
    json.dumps(result["acceleration"].tolist())
)

html = html.replace(
    "SENSITIVITY",
    str(sensitivity)
)

html = html.replace(
    "GROUND_LAYER",
    '<div id="ground"></div>' if altitude == 0 else ""
)

components.html(html, height=470)

st.caption(
    "3배속 재생이며, 화면의 이동량은 가속도를 확대하여 "
    "시각화한 값입니다. 실제 항공기 변위를 의미하지 않습니다."
)

st.divider()


# 분석 결과
st.subheader("지상과 항공기의 진동 비교")

c1, c2, c3 = st.columns(3)

c1.metric(
    "지상 최대 가속도",
    f"{result['ground_peak']:.6f} m/s²"
)

c2.metric(
    "현재 위치 최대 가속도",
    f"{peak:.6f} m/s²"
)

c3.metric(
    "대기 압력 변화 추정",
    f"{result['pressure']:.6f} Pa"
)


# 가속도 비교 그래프
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=result["time"],
    y=result["ground_acceleration"],
    name="지면",
    line=dict(color="#e67e22")
))

fig.add_trace(go.Scatter(
    x=result["time"],
    y=result["acceleration"],
    name="현재 항공기 상태",
    line=dict(color="#3498db")
))

fig.update_layout(
    title="시간에 따른 수직 가속도 비교",
    xaxis_title="시간 (초)",
    yaxis_title="가속도 (m/s²)",
    template="plotly_white",
    height=400
)

st.plotly_chart(fig, use_container_width=True)


with st.expander("적용된 물리적 원리 및 모델의 한계"):

    st.markdown("### 항공기의 수직 가속도")

    st.latex(
        r"a=\frac{\rho VS C_{L_\alpha}w}{2m}"
    )

    st.markdown(
        "대기 압력파에 의한 공기의 수직 운동이 "
        "항공기의 양력 변화에 미치는 영향을 계산합니다."
    )

    st.markdown(
        "- 지반 진동은 가정한 기준값을 이용하여 추정합니다.\n"
        "- 대기 압력파는 수직 평면파로 단순화합니다.\n"
        "- 항공기의 질량과 날개 면적은 가정한 값입니다.\n"
        "- 지상 항공기는 지면 운동을 그대로 따른다고 가정합니다.\n"
        "- 실제 기체 구조, 기상, 자동조종장치 등은 고려하지 않습니다."
    )

    st.warning(
        "본 프로그램은 교육용 모의실험입니다. "
        "실제 항공기 진동이나 탑승자의 체감 여부를 "
        "확정적으로 예측할 수 없습니다."
    )


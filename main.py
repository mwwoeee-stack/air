import streamlit as st
import streamlit.components.v1 as components

# 페이지 기본 설정
st.set_page_config(
    page_title="지진 규모별 비행기 내부 시뮬레이터",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ 지진 규모에 따른 비행기 탑승자 시점 시뮬레이션")
st.markdown(
    "슬라이더로 **지진 규모(Magnitude)**를 조절하여, 해당 규모의 진동 에너지가 기내에 전달될 때 "
    "탑승자 시점에서 느껴지는 **흔들림, 조명 깜빡임, 산소마스크 낙하, 짐칸 흔들림**을 체험해 보세요."
)

# 사이드바 컨트롤 패널
st.sidebar.header("🎛️ 시뮬레이션 설정")
magnitude = st.sidebar.slider(
    "지진 규모 (Magnitude)",
    min_value=0.0,
    max_value=9.0,
    value=3.0,
    step=0.1,
    help="0.0은 평온한 비행 상태, 9.0은 극심한 진동 상태입니다."
)

flight_phase = st.sidebar.selectbox(
    "비행 상태 (배경)",
    ["순항 중 (주간)", "순항 중 (야간/노을)", "활주로 대기 (지상)"]
)

# 규모에 따른 상태 텍스트 및 파라미터 계산
if magnitude < 2.0:
    status = "🟢 평온함 (미세 진동 없음)"
    desc = "일반적인 순항 상태입니다. 기내 음료수가 잔잔합니다."
    shake_intensity = magnitude * 0.2
    alarm_level = 0
elif magnitude < 4.5:
    status = "🟡 약한 흔들림 (가벼운 난기류 수준)"
    desc = "좌석에 앉아있으면 미세한 진동이 느껴지며, 좌석 벨트 착용등이 켜질 수 있습니다."
    shake_intensity = (magnitude - 1.5) * 1.5
    alarm_level = 1
elif magnitude < 6.5:
    status = "🟠 강한 흔들림 (심한 난기류 수준)"
    desc = "기내가 크게 덜컹거리고 오버헤드 빈(짐칸)이 떨립니다. 걷기가 어렵습니다."
    shake_intensity = (magnitude - 3.0) * 4.5
    alarm_level = 2
else:
    status = "🔴 극심한 진동 (비상 상황)"
    desc = "기내 조명이 깜빡이고 산소마스크가 내려옵니다. 극도의 공포감이 느껴지는 수준입니다."
    shake_intensity = (magnitude - 4.0) * 9.0
    alarm_level = 3

st.sidebar.markdown("---")
st.sidebar.subheader(f"현재 상태: {status}")
st.sidebar.info(desc)

# 참고 정보
with st.sidebar.expander("💡 과학적 사실 체크"):
    st.write(
        "실제로 **공중을 비행 중인 비행기**는 지반과 떨어져 있어 지진파를 직접 느끼지 못합니다. "
        "다만 **지상 활주로에 있을 때**는 직접적인 영향을 받으며, 이 시뮬레이터는 지진 규모에 따른 "
        "진동 에너지를 체감하기 위해 기내 환경으로 시각화한 교육용 모델입니다."
    )

# 배경 색상 테마 설정
if flight_phase == "순항 중 (주간)":
    sky_top, sky_bottom = "#4A90E2", "#B3D4FC"
    cabin_filter = "rgba(0, 0, 0, 0)"
elif flight_phase == "순항 중 (야간/노을)":
    sky_top, sky_bottom = "#1B1F3B", "#C06C84"
    cabin_filter = "rgba(10, 15, 35, 0.35)"
else:  # 활주로 대기
    sky_top, sky_bottom = "#7F9BB2", "#DCE3E8"
    cabin_filter = "rgba(0, 0, 0, 0.05)"

is_ground = "true" if flight_phase == "활주로 대기 (지상)" else "false"

# HTML5 Canvas 시뮬레이션 코드
html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    margin: 0;
    padding: 0;
    background-color: #111;
    overflow: hidden;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 540px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }}
  canvas {{
    border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.6);
    background-color: #1c1f26;
  }}
</style>
</head>
<body>

<canvas id="simCanvas" width="960" height="520"></canvas>

<script>
const canvas = document.getElementById('simCanvas');
const ctx = canvas.getContext('2d');

const magnitude = {magnitude};
const shakeAmp = {shake_intensity};
const alarmLevel = {alarm_level};
const isGround = {is_ground};
const skyTop = "{sky_top}";
const skyBottom = "{sky_bottom}";
const cabinFilter = "{cabin_filter}";

let t = 0;
let clouds = [];
for (let i = 0; i < 8; i++) {{
  clouds.push({{
    x: Math.random() * 600,
    y: 40 + Math.random() * 140,
    w: 80 + Math.random() * 100,
    speed: 0.4 + Math.random() * 0.8
  }});
}}

// 산소마스크 상태
let maskY = -60;
const targetMaskY = alarmLevel === 3 ? 130 : -60;

// 컵 물결 상태
let waterTilt = 0;

function draw() {{
  t += 0.08;

  // 흔들림 계산 (저주파 + 고주파 합성)
  let dx = (Math.sin(t * 7.3) * 0.6 + (Math.random() - 0.5) * 0.8) * shakeAmp;
  let dy = (Math.cos(t * 6.1) * 0.6 + (Math.random() - 0.5) * 0.8) * shakeAmp;
  let rot = (Math.sin(t * 4.5) * 0.002 + (Math.random() - 0.5) * 0.002) * shakeAmp;

  // 산소마스크 자연스럽게 하강
  maskY += (targetMaskY - maskY) * 0.08;
  let maskSwing = Math.sin(t * 2.5) * (alarmLevel === 3 ? 0.25 + shakeAmp * 0.01 : 0);

  ctx.save();
  ctx.fillStyle = "#0f1115";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // 시점 흔들림 적용
  ctx.translate(canvas.width / 2 + dx, canvas.height / 2 + dy);
  ctx.rotate(rot);
  ctx.translate(-canvas.width / 2, -canvas.height / 2);

  // 1. 기내 기본 벽면
  ctx.fillStyle = "#e2e6eb";
  ctx.fillRect(-50, -50, canvas.width + 100, canvas.height + 100);

  // 2. 창문 (왼쪽)
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(140, 120, 220, 280, 70);
  ctx.clip();

  // 하늘 그라데이션
  let skyGrad = ctx.createLinearGradient(0, 120, 0, 400);
  skyGrad.addColorStop(0, skyTop);
  skyGrad.addColorStop(1, skyBottom);
  ctx.fillStyle = skyGrad;
  ctx.fillRect(140, 120, 220, 280);

  if (!isGround) {{
    // 구름 이동
    ctx.fillStyle = "rgba(255, 255, 255, 0.7)";
    clouds.forEach(c => {{
      c.x -= c.speed * (1 + magnitude * 0.1);
      if (c.x + c.w < 120) c.x = 380;
      ctx.beginPath();
      ctx.ellipse(c.x, 120 + c.y, c.w * 0.5, 22, 0, 0, Math.PI * 2);
      ctx.fill();
    }});
  }} else {{
    // 활주로 지상 배경
    ctx.fillStyle = "#555";
    ctx.fillRect(140, 290, 220, 110);
    ctx.fillStyle = "#ddd";
    for (let i = 0; i < 6; i++) {{
      ctx.fillRect(150 + i * 40, 330, 20, 6);
    }}
  }}

  // 비행기 날개
  ctx.fillStyle = "#cfd6df";
  ctx.beginPath();
  ctx.moveTo(140, 290);
  ctx.lineTo(360, 240);
  ctx.lineTo(360, 265);
  ctx.lineTo(140, 325);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = "#9aa4b2";
  ctx.stroke();

  ctx.restore();

  // 창문 프레임
  ctx.lineWidth = 18;
  ctx.strokeStyle = "#cfd5dc";
  ctx.beginPath();
  ctx.roundRect(140, 120, 220, 280, 70);
  ctx.stroke();
  ctx.lineWidth = 4;
  ctx.strokeStyle = "#adb5bd";
  ctx.stroke();

  // 3. 상단 오버헤드 빈 (짐칸)
  ctx.fillStyle = "#d5dbe2";
  ctx.fillRect(-40, -20, canvas.width + 80, 100);
  ctx.strokeStyle = "#9ba3ae";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(-40, 80);
  ctx.lineTo(canvas.width + 40, 80);
  ctx.stroke();

  // 좌석 벨트 착용등 패널
  ctx.fillStyle = "#2b303a";
  ctx.beginPath();
  ctx.roundRect(450, 30, 220, 40, 8);
  ctx.fill();

  // 벨트 사인 점등
  let beltOn = alarmLevel >= 1 && (alarmLevel < 3 || Math.sin(t * 6) > 0);
  ctx.fillStyle = beltOn ? "#ff4d4f" : "#444";
  ctx.font = "bold 14px sans-serif";
  ctx.fillText("FASTEN SEAT BELT", 495, 55);

  // 4. 앞 좌석 등받이 (1인칭 탑승자 시점)
  ctx.fillStyle = "#2c3e50";
  ctx.beginPath();
  ctx.roundRect(430, 210, 420, 340, 45);
  ctx.fill();
  ctx.strokeStyle = "#1a252f";
  ctx.lineWidth = 4;
  ctx.stroke();

  // 머리 받침대 커버
  ctx.fillStyle = "#f1f3f5";
  ctx.beginPath();
  ctx.roundRect(480, 215, 320, 65, 20);
  ctx.fill();

  // 접이식 테이블 & 물컵 (진동 시각화)
  ctx.fillStyle = "#dfe4ea";
  ctx.beginPath();
  ctx.roundRect(470, 360, 340, 120, 12);
  ctx.fill();
  ctx.strokeStyle = "#b0b8c1";
  ctx.stroke();

  // 테이블 위 물컵
  let cupX = 640 + (Math.random() - 0.5) * shakeAmp * 0.4;
  let cupY = 390;
  waterTilt = Math.sin(t * 5) * Math.min(0.45, shakeAmp * 0.03);

  ctx.save();
  ctx.translate(cupX, cupY);
  // 컵 외곽
  ctx.fillStyle = "rgba(255, 255, 255, 0.4)";
  ctx.strokeStyle = "#7f8c8d";
  ctx.lineWidth = 2;
  ctx.fillRect(-25, -40, 50, 70);
  ctx.strokeRect(-25, -40, 50, 70);

  // 컵 안의 물
  ctx.beginPath();
  ctx.rect(-23, -38, 46, 66);
  ctx.clip();
  ctx.save();
  ctx.rotate(waterTilt);
  ctx.fillStyle = "rgba(52, 152, 219, 0.85)";
  ctx.fillRect(-50, -5, 100, 60);
  ctx.restore();
  ctx.restore();

  // 5. 산소마스크 (규모 6.5 이상)
  if (maskY > -50) {{
    ctx.save();
    ctx.translate(560, 80);
    ctx.rotate(maskSwing);
    // 줄
    ctx.strokeStyle = "#888";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, maskY);
    ctx.stroke();
    // 마스크 본체 (노란색)
    ctx.fillStyle = "#f1c40f";
    ctx.beginPath();
    ctx.arc(0, maskY + 18, 22, 0, Math.PI, true);
    ctx.lineTo(18, maskY + 32);
    ctx.lineTo(-18, maskY + 32);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = "#d4ac0d";
    ctx.stroke();
    ctx.restore();
  }}

  // 6. 야간/노을 필터
  ctx.fillStyle = cabinFilter;
  ctx.fillRect(-50, -50, canvas.width + 100, canvas.height + 100);

  // 7. 비상시 조명 깜빡임
  if (alarmLevel === 3 && Math.random() < 0.15) {{
    ctx.fillStyle = "rgba(0, 0, 0, 0.55)";
    ctx.fillRect(-50, -50, canvas.width + 100, canvas.height + 100);
  }} else if (alarmLevel === 3) {{
    ctx.fillStyle = "rgba(255, 50, 50, 0.12)";
    ctx.fillRect(-50, -50, canvas.width + 100, canvas.height + 100);
  }}

  ctx.restore();

  // 좌측 상단 HUD
  ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
  ctx.beginPath();
  ctx.roundRect(20, 20, 210, 65, 10);
  ctx.fill();
  ctx.fillStyle = "#fff";
  ctx.font = "bold 20px sans-serif";
  ctx.fillText(`M ${{magnitude.toFixed(1)}}`, 35, 50);
  ctx.font = "13px sans-serif";
  ctx.fillStyle = "#ccc";
  ctx.fillText(`진동 진폭: ${{shakeAmp.toFixed(1)}} px`, 35, 72);

  requestAnimationFrame(draw);
}}

draw();
</script>
</body>
</html>
"""

# Streamlit에 HTML5 Canvas 렌더링
components.html(html_code, height=540)

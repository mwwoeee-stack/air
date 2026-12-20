import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="지진 규모별 비행기 탑승자 시점 시뮬레이터",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ 지진 규모에 따른 비행기 탑승자 시점 시뮬레이터")
st.caption(
    "실제 기내의 기본 엔진·공력 진동 위에 지진 규모(Magnitude)에 비례하는 진동 에너지가 더해질 때, "
    "탑승자 시점에서 느껴지는 **흔들림·G-force·날개 휨·비상 상황**을 체감할 수 있는 시뮬레이션입니다."
)

# 사이드바 설정
st.sidebar.header("🎛️ 시뮬레이션 제어판")
magnitude = st.sidebar.slider(
    "지진 규모 (Magnitude)",
    min_value=0.0,
    max_value=9.0,
    value=0.0,
    step=0.1,
    help="0.0은 기본 엔진 진동만 있는 평온한 상태입니다."
)

flight_phase = st.sidebar.selectbox(
    "비행 단계 / 조명 테마",
    ["순항 중 (주간)", "순항 중 (노을/야간)", "활주로 대기 (지상)"]
)

seat_position = st.sidebar.radio(
    "좌석 위치 (기본 진동 차이)",
    ["날개 근처 (진동 강함)", "기내 앞쪽 (진동 약함)"]
)

# 규모별 물리 파라미터 계산
if magnitude < 1.5:
    status = "🟢 평온함 (기본 기내 진동)"
    desc = "지진 영향은 없으며, 엔진 회전과 공기 저항에 의한 미세한 잔진동만 느껴집니다."
    quake_amp = magnitude * 0.25
    alarm_level = 0
    g_base = 0.02 if flight_phase != "활주로 대기 (지상)" else 0.01
elif magnitude < 4.0:
    status = "🟡 약한 흔들림 (가벼운 난기류)"
    desc = "좌석에 미세한 울림이 더해지고 물컵의 물결이 눈에 띄게 흔들립니다. 벨트 사인이 켜집니다."
    quake_amp = 0.5 + (magnitude - 1.5) * 1.4
    alarm_level = 1
    g_base = 0.08 + (magnitude - 1.5) * 0.05
elif magnitude < 6.5:
    status = "🟠 강한 흔들림 (심한 난기류)"
    desc = "기체가 크게 덜컹거리고 날개가 위아래로 휘어집니다. 오버헤드 빈과 테이블이 떨립니다."
    quake_amp = 4.0 + (magnitude - 4.0) * 3.8
    alarm_level = 2
    g_base = 0.25 + (magnitude - 4.0) * 0.14
else:
    status = "🔴 극심한 진동 (비상 상황)"
    desc = "조명이 깜빡이고 산소마스크가 낙하합니다. 강한 충격과 진동으로 정상적인 자세 유지가 어렵습니다."
    quake_amp = 13.5 + (magnitude - 6.5) * 7.0
    alarm_level = 3
    g_base = 0.65 + (magnitude - 6.5) * 0.35

# 기본 진동 (지상 vs 순항, 좌석 위치 반영)
if flight_phase == "활주로 대기 (지상)":
    base_vib = 0.35 if "날개" in seat_position else 0.2
    is_ground = "true"
    sky_top, sky_mid, sky_bot = "#6c8299", "#b7c9d9", "#dce5ec"
    mood_color = "rgba(220, 235, 255, 0.15)"
    cabin_dark = 0.05
elif flight_phase == "순항 중 (노을/야간)":
    base_vib = 0.9 if "날개" in seat_position else 0.55
    is_ground = "false"
    sky_top, sky_mid, sky_bot = "#0f172a", "#4c1d4b", "#f97316"
    mood_color = "rgba(139, 92, 246, 0.32)"
    cabin_dark = 0.32
else:
    base_vib = 0.9 if "날개" in seat_position else 0.55
    is_ground = "false"
    sky_top, sky_mid, sky_bot = "#1d4ed8", "#60a5fa", "#dbeafe"
    mood_color = "rgba(186, 230, 253, 0.22)"
    cabin_dark = 0.0

st.sidebar.markdown("---")
st.sidebar.subheader(status)
st.sidebar.info(desc)
st.sidebar.metric("기본 엔진/공력 진동", f"{base_vib:.2f} px")
st.sidebar.metric("추가 지진 진동", f"{quake_amp:.2f} px")

html_code = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 0;
    background: #0b0e14;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 600px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    overflow: hidden;
  }}
  .wrapper {{
    position: relative;
    width: 100%;
    max-width: 1040px;
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 20px 50px rgba(0,0,0,0.75);
    border: 1px solid rgba(255,255,255,0.08);
  }}
  canvas {{
    display: block;
    width: 100%;
    height: auto;
    background: #11151d;
  }}
  .audio-btn {{
    position: absolute;
    top: 16px;
    right: 16px;
    background: rgba(15, 23, 42, 0.78);
    color: #f8fafc;
    border: 1px solid rgba(255,255,255,0.2);
    padding: 8px 14px;
    border-radius: 999px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    backdrop-filter: blur(8px);
    transition: all 0.2s ease;
    z-index: 10;
  }}
  .audio-btn:hover {{
    background: rgba(30, 41, 59, 0.95);
  }}
  .audio-btn.active {{
    border-color: #38bdf8;
    color: #38bdf8;
  }}
</style>
</head>
<body>
<div class="wrapper">
  <button id="audioToggle" class="audio-btn">🔇 사운드 켜기</button>
  <canvas id="simCanvas" width="1040" height="580"></canvas>
</div>

<script>
const canvas = document.getElementById('simCanvas');
const ctx = canvas.getContext('2d');

const magnitude = {magnitude};
const baseVib = {base_vib};
const quakeAmp = {quake_amp};
const alarmLevel = {alarm_level};
const gBase = {g_base};
const isGround = {is_ground};
const skyTop = "{sky_top}";
const skyMid = "{sky_mid}";
const skyBot = "{sky_bot}";
const moodColor = "{mood_color}";
const cabinDark = {cabin_dark};

// 오디오 엔진 (Web Audio API)
let audioCtx = null;
let engineGain = null;
let engineOsc = null;
let audioOn = false;
let lastBeep = 0;

function initAudio() {{
  if (!audioCtx) {{
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    // 저주파 엔진 험(Hum)
    engineOsc = audioCtx.createOscillator();
    engineOsc.type = 'sawtooth';
    engineOsc.frequency.value = isGround ? 52 : 76;

    const filter = audioCtx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 140;

    engineGain = audioCtx.createGain();
    engineGain.gain.value = 0.0;

    engineOsc.connect(filter);
    filter.connect(engineGain);
    engineGain.connect(audioCtx.destination);
    engineOsc.start();
  }}
}}

function playBeep(freq = 880, dur = 0.12, vol = 0.06) {{
  if (!audioOn || !audioCtx) return;
  const osc = audioCtx.createOscillator();
  const g = audioCtx.createGain();
  osc.type = 'sine';
  osc.frequency.value = freq;
  g.gain.value = vol;
  osc.connect(g);
  g.connect(audioCtx.destination);
  osc.start();
  osc.stop(audioCtx.currentTime + dur);
}}

document.getElementById('audioToggle').addEventListener('click', (e) => {{
  initAudio();
  if (audioCtx.state === 'suspended') audioCtx.resume();
  audioOn = !audioOn;
  e.target.textContent = audioOn ? '🔊 사운드 끄기' : '🔇 사운드 켜기';
  e.target.classList.toggle('active', audioOn);
  if (engineGain) {{
    engineGain.gain.setTargetAtTime(audioOn ? (0.04 + Math.min(0.18, quakeAmp * 0.008)) : 0.0, audioCtx.currentTime, 0.1);
  }}
}});

// 구름 생성
const clouds = [];
for (let i = 0; i < 10; i++) {{
  clouds.push({{
    x: Math.random() * 520,
    y: Math.random() * 190,
    w: 70 + Math.random() * 130,
    h: 18 + Math.random() * 24,
    speed: 0.35 + Math.random() * 0.9,
    alpha: 0.45 + Math.random() * 0.35
  }});
}}

// 파형 버퍼 (지진계/진동계)
const waveLen = 140;
const waveBuf = new Array(waveLen).fill(0);

// 상태 변수
let t = 0;
let maskY = -90;
const targetMaskY = alarmLevel === 3 ? 135 : -90;

function draw() {{
  t += 0.075;

  // 1) 기본 엔진/공력 진동 (고주파 잔떨림)
  const baseDx = (Math.sin(t * 27.0) * 0.45 + (Math.random() - 0.5) * 0.55) * baseVib;
  const baseDy = (Math.cos(t * 31.0) * 0.45 + (Math.random() - 0.5) * 0.55) * baseVib;

  // 2) 지진 / 난기류 진동 (저주파 롤링 + 고주파 충격 합성)
  const burst = (alarmLevel >= 2 && Math.sin(t * 1.4) > 0.75) ? 1.5 : 1.0;
  const quakeDx = (Math.sin(t * 6.8) * 0.65 + (Math.random() - 0.5) * 0.9) * quakeAmp * burst;
  const quakeDy = (Math.cos(t * 5.7) * 0.7 + (Math.random() - 0.5) * 0.9) * quakeAmp * burst;

  const dx = baseDx + quakeDx;
  const dy = baseDy + quakeDy;
  const rot = ((Math.sin(t * 4.2) * 0.0018 + (Math.random() - 0.5) * 0.0016) * quakeAmp) + (Math.sin(t * 18) * 0.0002 * baseVib);

  // 현재 순간 G-force 근사
  const curG = Math.abs(gBase + (Math.abs(quakeDy) * 0.04) + (Math.abs(baseDy) * 0.01));

  // 파형 데이터 업데이트
  const rawSignal = (dy / 22.0);
  waveBuf.shift();
  waveBuf.push(Math.max(-1, Math.min(1, rawSignal)));

  // 비상 경보음
  if (audioOn && alarmLevel === 3 && t - lastBeep > 3.8) {{
    playBeep(920, 0.14, 0.07);
    lastBeep = t;
  }}

  // 산소마스크 낙하 보간
  maskY += (targetMaskY - maskY) * 0.07;
  const maskSwing = Math.sin(t * 2.7) * (alarmLevel === 3 ? 0.22 + Math.min(0.3, quakeAmp * 0.01) : 0);

  // 배경 클리어
  ctx.fillStyle = "#080b10";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  ctx.save();
  // 카메라 흔들림 적용 (탑승자 시점)
  ctx.translate(canvas.width / 2 + dx, canvas.height / 2 + dy);
  ctx.rotate(rot);
  ctx.translate(-canvas.width / 2, -canvas.height / 2);

  // ================= 기내 벽면 (곡면 그라데이션) =================
  const wallGrad = ctx.createLinearGradient(0, 0, canvas.width, 0);
  wallGrad.addColorStop(0, "#cfd6e0");
  wallGrad.addColorStop(0.35, "#e6ebf1");
  wallGrad.addColorStop(1, "#cfd7e2");
  ctx.fillStyle = wallGrad;
  ctx.fillRect(-80, -80, canvas.width + 160, canvas.height + 160);

  // 기내 패널 이음새 라인
  ctx.strokeStyle = "rgba(100, 116, 139, 0.28)";
  ctx.lineWidth = 2;
  for (let px = 40; px < 1000; px += 310) {{
    ctx.beginPath();
    ctx.moveTo(px, 60);
    ctx.quadraticCurveTo(px - 28, 300, px + 10, 620);
    ctx.stroke();
  }}

  // ================= 창문 (좌측 입체 프레임) =================
  const winX = 95, winY = 128, winW = 248, winH = 310;

  // 창문 외부 그림자 프레임
  ctx.fillStyle = "#b8c2ce";
  ctx.beginPath();
  ctx.roundRect(winX - 24, winY - 24, winW + 48, winH + 48, 92);
  ctx.fill();

  // 창문 안쪽 클리핑
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(winX, winY, winW, winH, 76);
  ctx.clip();

  // 하늘 그라데이션
  const skyGrad = ctx.createLinearGradient(0, winY, 0, winY + winH);
  skyGrad.addColorStop(0, skyTop);
  skyGrad.addColorStop(0.6, skyMid);
  skyGrad.addColorStop(1, skyBot);
  ctx.fillStyle = skyGrad;
  ctx.fillRect(winX, winY, winW, winH);

  // 창밖 원근 흔들림 + 날개 휘어짐(Wing Flex)
  const wingFlex = Math.sin(t * 5.2) * (baseVib * 1.4 + quakeAmp * 2.2);

  if (!isGround) {{
    // 구름층
    clouds.forEach(c => {{
      c.x -= c.speed * (1.2 + magnitude * 0.12);
      if (c.x + c.w < -40) c.x = winW + 60;
      ctx.fillStyle = `rgba(255, 255, 255, ${{c.alpha}})`;
      ctx.beginPath();
      ctx.ellipse(winX + c.x, winY + c.y + wingFlex * 0.15, c.w * 0.5, c.h * 0.5, 0, 0, Math.PI * 2);
      ctx.fill();
    }});
  }} else {{
    // 활주로 배경
    ctx.fillStyle = "#475569";
    ctx.fillRect(winX, winY + 210, winW, 110);
    ctx.fillStyle = "#e2e8f0";
    for (let i = 0; i < 6; i++) {{
      ctx.fillRect(winX + 10 + i * 44, winY + 252, 24, 5);
    }}
  }}

  // 날개 (동체 쪽 고정, 끝부분이 진동에 따라 휨)
  const wingGrad = ctx.createLinearGradient(winX, winY + 200, winX + winW, winY + 170 + wingFlex);
  wingGrad.addColorStop(0, "#e2e8f0");
  wingGrad.addColorStop(1, "#94a3b8");
  ctx.fillStyle = wingGrad;
  ctx.beginPath();
  ctx.moveTo(winX - 10, winY + 215);
  ctx.lineTo(winX + winW + 10, winY + 168 + wingFlex);
  ctx.lineTo(winX + winW + 10, winY + 190 + wingFlex);
  ctx.lineTo(winX - 10, winY + 258);
  ctx.closePath();
  ctx.fill();
  ctx.strokeStyle = "#64748b";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // 날개 끝 경고등 (점멸)
  if (Math.sin(t * 3.5) > 0.65) {{
    ctx.fillStyle = alarmLevel >= 2 ? "#ef4444" : "#22c55e";
    ctx.beginPath();
    ctx.arc(winX + winW - 8, winY + 177 + wingFlex, 4, 0, Math.PI * 2);
    ctx.fill();
  }}

  // 유리 반사광
  const glassGrad = ctx.createLinearGradient(winX, winY, winX + winW, winY + winH);
  glassGrad.addColorStop(0, "rgba(255,255,255,0.22)");
  glassGrad.addColorStop(0.4, "rgba(255,255,255,0.0)");
  glassGrad.addColorStop(1, "rgba(255,255,255,0.08)");
  ctx.fillStyle = glassGrad;
  ctx.fillRect(winX, winY, winW, winH);

  ctx.restore();

  // 창문 테두리
  ctx.lineWidth = 16;
  ctx.strokeStyle = "#cbd5e1";
  ctx.beginPath();
  ctx.roundRect(winX, winY, winW, winH, 76);
  ctx.stroke();
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = "#94a3b8";
  ctx.stroke();

  // 창문 블라인드 손잡이 (살짝 올라간 디테일)
  ctx.fillStyle = "#e2e8f0";
  ctx.fillRect(winX + 40, winY - 4, winW - 80, 14);
  ctx.fillStyle = "#64748b";
  ctx.fillRect(winX + winW / 2 - 22, winY + 4, 44, 5);

  // ================= 천장 무드등 & 오버헤드 빈 =================
  const binJitter = alarmLevel >= 2 ? (Math.random() - 0.5) * quakeAmp * 0.25 : 0;
  ctx.save();
  ctx.translate(0, binJitter);

  ctx.fillStyle = "#d3dae3";
  ctx.fillRect(-60, -40, canvas.width + 120, 128);
  ctx.fillStyle = "#b9c3cf";
  ctx.fillRect(-60, 74, canvas.width + 120, 14);

  // LED 무드등 스트립
  ctx.fillStyle = alarmLevel === 3 ? "rgba(239, 68, 68, 0.75)" : moodColor;
  ctx.fillRect(-40, 62, canvas.width + 80, 12);

  // 오버헤드 빈 도어 이음새 & 손잡이
  ctx.strokeStyle = "#8a96a6";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(410, -20);
  ctx.lineTo(410, 88);
  ctx.moveTo(860, -20);
  ctx.lineTo(860, 88);
  ctx.stroke();
  ctx.fillStyle = "#64748b";
  ctx.beginPath();
  ctx.roundRect(610, 38, 64, 14, 4);
  ctx.fill();

  // 벨트/금연 사인 패널
  ctx.fillStyle = "#1e293b";
  ctx.beginPath();
  ctx.roundRect(450, 96, 290, 42, 10);
  ctx.fill();
  ctx.strokeStyle = "#475569";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  const beltOn = alarmLevel >= 1 && (alarmLevel < 3 || Math.sin(t * 7) > -0.2);
  ctx.fillStyle = beltOn ? "#fb7185" : "#475569";
  ctx.font = "bold 14px sans-serif";
  ctx.fillText("FASTEN SEAT BELT", 495, 122);

  ctx.fillStyle = "#f43f5e";
  ctx.beginPath();
  ctx.arc(474, 117, 6, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();

  // ================= 앞 좌석 (입체 1인칭 시점) =================
  const seatX = 435, seatY = 185, seatW = 470, seatH = 420;
  // 좌석 그림자
  ctx.fillStyle = "rgba(15, 23, 42, 0.28)";
  ctx.beginPath();
  ctx.roundRect(seatX + 14, seatY + 12, seatW, seatH, 48);
  ctx.fill();

  // 좌석 등받이 본체
  const seatGrad = ctx.createLinearGradient(seatX, seatY, seatX + seatW, seatY + seatH);
  seatGrad.addColorStop(0, "#1e3a5f");
  seatGrad.addColorStop(1, "#0f172a");
  ctx.fillStyle = seatGrad;
  ctx.beginPath();
  ctx.roundRect(seatX, seatY, seatW, seatH, 48);
  ctx.fill();

  // 머리 받침대 커버
  ctx.fillStyle = "#f1f5f9";
  ctx.beginPath();
  ctx.roundRect(seatX + 68, seatY + 8, seatW - 136, 76, 18);
  ctx.fill();
  ctx.strokeStyle = "#cbd5e1";
  ctx.lineWidth = 2;
  ctx.stroke();

  // 접이식 테이블
  const tblX = seatX + 45, tblY = seatY + 185, tblW = seatW - 90, tblH = 148;
  ctx.fillStyle = "#e2e8f0";
  ctx.beginPath();
  ctx.roundRect(tblX, tblY, tblW, tblH, 14);
  ctx.fill();
  ctx.strokeStyle = "#94a3b8";
  ctx.lineWidth = 2;
  ctx.stroke();

  // 좌석 포켓 & 안전 안내 카드
  ctx.fillStyle = "#0b1220";
  ctx.beginPath();
  ctx.roundRect(tblX + 15, tblY + 155, tblW - 30, 80, 10);
  ctx.fill();
  ctx.fillStyle = "#f8fafc";
  ctx.fillRect(tblX + 48, tblY + 135, 92, 34);
  ctx.fillStyle = "#ef4444";
  ctx.fillRect(tblX + 48, tblY + 135, 92, 8);
  ctx.fillStyle = "#334155";
  ctx.font = "bold 9px sans-serif";
  ctx.fillText("SAFETY CARD", tblX + 58, tblY + 156);

  // ================= 테이블 위 물컵 (핵심 진동 체감 오브젝트) =================
  const cupJump = alarmLevel >= 2 ? Math.max(0, Math.sin(t * 9.5)) * (quakeAmp * 0.45) : 0;
  const cupSlide = (Math.random() - 0.5) * (quakeAmp * 0.45);
  const cupX = tblX + tblW * 0.5 + cupSlide;
  const cupY = tblY + 72 - cupJump;
  const waterTilt = Math.sin(t * 5.6) * Math.min(0.65, (baseVib * 0.6 + quakeAmp) * 0.032);
  const ripple = Math.sin(t * 14) * (baseVib * 1.2 + quakeAmp * 0.6);

  ctx.save();
  ctx.translate(cupX, cupY);

  // 컵 그림자
  ctx.fillStyle = "rgba(15, 23, 42, 0.22)";
  ctx.beginPath();
  ctx.ellipse(0, 34 + cupJump, 28, 8, 0, 0, Math.PI * 2);
  ctx.fill();

  // 컵 내부 물 클리핑
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(-24, -44);
  ctx.lineTo(24, -44);
  ctx.lineTo(19, 32);
  ctx.lineTo(-19, 32);
  ctx.closePath();
  ctx.clip();

  ctx.save();
  ctx.rotate(waterTilt);
  ctx.fillStyle = "rgba(56, 189, 248, 0.85)";
  ctx.fillRect(-60, -6 + ripple * 0.4, 120, 70);
  // 물 표면 하이라이트
  ctx.fillStyle = "rgba(224, 242, 254, 0.9)";
  ctx.fillRect(-60, -8 + ripple * 0.4, 120, 4);
  ctx.restore();
  ctx.restore();

  // 유리컵 외곽
  ctx.strokeStyle = "rgba(148, 163, 184, 0.9)";
  ctx.fillStyle = "rgba(255, 255, 255, 0.2)";
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(-25, -45);
  ctx.lineTo(25, -45);
  ctx.lineTo(20, 33);
  ctx.lineTo(-20, 33);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  ctx.restore();

  // ================= 산소마스크 (규모 6.5 이상) =================
  if (maskY > -80) {{
    [545, 675].forEach((mx, idx) => {{
      ctx.save();
      ctx.translate(mx, 88);
      ctx.rotate(maskSwing * (idx === 0 ? 1 : -0.85));
      ctx.strokeStyle = "#cbd5e1";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(0, maskY);
      ctx.stroke();

      ctx.fillStyle = "#facc15";
      ctx.beginPath();
      ctx.arc(0, maskY + 18, 22, 0, Math.PI, true);
      ctx.lineTo(18, maskY + 34);
      ctx.lineTo(-18, maskY + 34);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#ca8a04";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.restore();
    }});
  }}

  // ================= 야간 / 비상 조명 오버레이 =================
  if (cabinDark > 0) {{
    ctx.fillStyle = `rgba(10, 15, 30, ${{cabinDark}})`;
    ctx.fillRect(-80, -80, canvas.width + 160, canvas.height + 160);
  }}
  if (alarmLevel === 3) {{
    if (Math.random() < 0.14) {{
      ctx.fillStyle = "rgba(0, 0, 0, 0.58)";
      ctx.fillRect(-80, -80, canvas.width + 160, canvas.height + 160);
    }} else {{
      ctx.fillStyle = "rgba(239, 68, 68, 0.14)";
      ctx.fillRect(-80, -80, canvas.width + 160, canvas.height + 160);
    }}
  }}

  ctx.restore();

  // ================= 좌측 상단 HUD (규모 + G-Force + 실시간 파형) =================
  ctx.save();
  ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
  ctx.strokeStyle = "rgba(255,255,255,0.14)";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.roundRect(18, 18, 290, 92, 12);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = alarmLevel === 3 ? "#f87171" : (alarmLevel === 2 ? "#fb923c" : (alarmLevel === 1 ? "#facc15" : "#4ade80"));
  ctx.font = "bold 22px sans-serif";
  ctx.fillText(`M ${{magnitude.toFixed(1)}}`, 34, 48);

  ctx.fillStyle = "#e2e8f0";
  ctx.font = "bold 13px sans-serif";
  ctx.fillText(`G-FORCE: ${{curG.toFixed(2)}} G`, 34, 72);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "11px sans-serif";
  ctx.fillText(`BASE ${{baseVib.toFixed(2)}} + QUAKE ${{quakeAmp.toFixed(2)}} px`, 34, 92);

  // 실시간 진동 파형 그래프
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 2;
  ctx.beginPath();
  const gx = 152, gy = 60, gw = 140, gh = 34;
  for (let i = 0; i < waveLen; i++) {{
    const px = gx + (i / (waveLen - 1)) * gw;
    const py = gy - waveBuf[i] * gh;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }}
  ctx.stroke();
  ctx.restore();

  requestAnimationFrame(draw);
}}

draw();
</script>
</body>
</html>
"""

components.html(html_code, height=610)

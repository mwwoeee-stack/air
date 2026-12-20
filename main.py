import json
import numpy as np
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="지진과 비행", page_icon="✈️", layout="wide")
st.title("✈️ 비행 중 지진 체감 시뮬레이터")
st.caption("이동하는 항공기에 도달하는 대기 압력파와 수직 가속도를 비교하는 교육용 모델입니다.")

with st.sidebar:
    st.header("비행 및 지진 조건")
    flight_phase = st.selectbox("비행 단계 / 조명", ["순항 중 (주간)", "순항 중 (노을/야간)", "활주로 이동 (지상)"])
    ground = flight_phase == "활주로 이동 (지상)"
    magnitude = st.slider("지진 규모 Mw (0 = 지진 없음)", 0.0, 9.0, 5.0, 0.1)
    depth = st.slider("진원 깊이 (km)", 5, 100, 10)
    offset = st.slider("항로와 진앙의 최소 수평 거리 (km)", 0, 100, 5)
    approach = st.slider("발생 순간 최접근 지점까지 남은 거리 (km)", -30, 40, 10, help="양수: 접근 중, 음수: 이미 통과")
    altitude = 0 if ground else st.slider("고도 (m)", 1000, 12000, 10000, 500)
    speed = st.slider("이동 속력 (km/h)", 0 if ground else 400, 80 if ground else 1000, 25 if ground else 850, 5 if ground else 10)
    freq = st.slider("지표 진동 주파수 (Hz)", 0.5, 3.0, 1.0, 0.1)
    seat = st.radio("좌석 위치 (기본 진동 가정)", ["날개 근처", "기내 앞쪽"])
    baseline_on = st.checkbox("평상시 기내 진동 포함", True)
    zoom = st.select_slider("지진 흔들림 시각 확대", options=[1,5,10,20,50,100,200,500], value=20)
    rate = st.select_slider("재생 속도", options=[1,2,3,5], value=1)
    with st.expander("모델 가정 조절"):
        ref = st.number_input("Mw 5, 거리 20km 기준 지반 속도 (m/s)", 0.0001, 0.05, 0.005, 0.001, format="%.4f")
        duration = st.slider("파동 지속 시간 (초)", 5, 25, 12)
        mass = st.number_input("항공기 질량 (kg)", 30000, 200000, 65000, 5000)
        area = st.number_input("날개 면적 (m²)", 50, 400, 125, 5)
        slope = st.slider("양력계수 기울기 (rad⁻¹)", 3., 7., 5., 0.1)

V = speed / 3.6
rho0 = 1.225
rho = rho0 * np.exp(-altitude / 8500)
delay = altitude / 343
initial_r = np.sqrt(approach**2 + offset**2 + depth**2)
time = np.arange(0, max(45, initial_r/3.5 + delay + duration + 25), 0.025)
x = -approach + V*time/1000
distance = np.hypot(x, offset)
radius = np.hypot(distance, depth)
arrival_ground = radius/3.5
amp = np.zeros_like(time) if magnitude == 0 else ref*10**(0.75*(magnitude-5))*20/radius

def pulse(tau):
    z = np.clip(tau, 0, duration)
    mask = (tau >= 0) & (tau <= duration)
    env = np.sin(np.pi*z/duration)**2
    denv = (np.pi/duration)*np.sin(2*np.pi*z/duration)
    w = 2*np.pi*freq
    return (np.where(mask, env*np.sin(w*z), 0),
            np.where(mask, denv*np.sin(w*z)+w*env*np.cos(w*z), 0))

_, dground = pulse(time-arrival_ground)
ground_a = amp*dground
air_wave, _ = pulse(time-arrival_ground-delay)
# 수직 평면파에서 음향 에너지 흐름 보존, 흡수/굴절 생략
air_v = amp*air_wave*np.sqrt(rho0/rho)
# 준정상 돌풍-양력 모델
air_a = 0.5*rho*V*area*slope*air_v/mass
quake = ground_a if ground else air_a
base_level = (0.025 if seat == "날개 근처" else 0.015) if baseline_on else 0
base = base_level*(0.65*np.sin(2*np.pi*2.2*time)+0.35*np.sin(2*np.pi*3.7*time+0.7))
peak = float(np.max(np.abs(quake)))
ground_peak = float(np.max(np.abs(ground_a)))
active = time-arrival_ground-(0 if ground else delay) >= 0
arrival = float(time[np.argmax(active)]) if np.any(active) and magnitude > 0 else None
cols = st.columns(4)
cols[0].metric("이동 속력", f"{speed} km/h")
cols[1].metric("고도", f"{altitude:,} m")
cols[2].metric("최대 추가 가속도", f"{peak:.6f} m/s²")
cols[3].metric("파동 도달 시간", f"{arrival:.1f}초" if arrival is not None else "없음")
if magnitude >= 7:
    st.warning("큰 규모에서는 이 단순 진폭 모델의 불확실성이 큽니다. 실제 비행 안전이나 체감을 판정하지 않습니다.")
if ground:
    sky_top, sky_mid, sky_bot = "#6c8299", "#b7c9d9", "#dce5ec"
    mood_color, cabin_dark = "rgba(220,235,255,0.15)", 0.05
elif "노을" in flight_phase:
    sky_top, sky_mid, sky_bot = "#0f172a", "#4c1d4b", "#f97316"
    mood_color, cabin_dark = "rgba(139,92,246,0.32)", 0.32
else:
    sky_top, sky_mid, sky_bot = "#1d4ed8", "#60a5fa", "#dbeafe"
    mood_color, cabin_dark = "rgba(186,230,253,0.22)", 0.0

is_ground = "true" if ground else "false"
base_vib = base_level*25
payload = json.dumps(dict(a=quake.tolist(), base=base.tolist(), distance=distance.tolist(),
    dt=0.025, duration=float(time[-1]), arrival=arrival, speed=speed, zoom=zoom,
    rate=rate, peak=peak), allow_nan=False)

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
  <div style="position:absolute;bottom:12px;left:15px;right:15px;z-index:10;display:flex;gap:8px;align-items:center;flex-wrap:wrap;color:white;font-size:13px">
  <button id="play" style="padding:8px;cursor:pointer">▶ 재생</button>
  <button id="reset" style="padding:8px;cursor:pointer">↺ 처음</button>
  <button id="skip" style="padding:8px;cursor:pointer">파동 도달 직전</button>
  <span id="clock" style="background:#0f172ad9;padding:8px;border-radius:8px">0.0초</span>
  </div>
  <canvas id="simCanvas" width="1040" height="580"></canvas>
</div>

<script>
const canvas = document.getElementById('simCanvas');
const ctx = canvas.getContext('2d');

const magnitude = {magnitude};
const baseVib = {base_vib};
const model = {payload};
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

document.getElementById('audioToggle').addEventListener('click', (e) => {{
  initAudio();
  if (audioCtx.state === 'suspended') audioCtx.resume();
  audioOn = !audioOn;
  e.target.textContent = audioOn ? '🔊 사운드 끄기' : '🔇 사운드 켜기';
  e.target.classList.toggle('active', audioOn);
  if (engineGain) {{
    engineGain.gain.setTargetAtTime(audioOn ? 0.035 : 0.0, audioCtx.currentTime, 0.1);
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

let t = 0, running = false, lastFrame = null;
const play = document.getElementById('play');
const clock = document.getElementById('clock');
play.onclick = () => {{
  if (t >= model.duration) t = 0;
  running = !running;
  play.textContent = running ? 'Ⅱ 일시정지' : '▶ 재생';
}};
document.getElementById('reset').onclick = () => {{
  t=0; running=false; play.textContent='▶ 재생'; waveBuf.fill(0);
}};
const skip = document.getElementById('skip');
skip.disabled = model.arrival === null;
skip.onclick = () => {{
  if (model.arrival !== null) t=Math.max(0,model.arrival-1);
  waveBuf.fill(0); running=true; play.textContent='Ⅱ 일시정지';
}};
function sample(arr, sec) {{
  const n=Math.max(0,Math.min(arr.length-1,sec/model.dt));
  const i=Math.floor(n), j=Math.min(i+1,arr.length-1);
  return arr[i]+(arr[j]-arr[i])*(n-i);
}}
function draw(now=0) {{
  const dt=lastFrame===null?0:Math.min(0.05,(now-lastFrame)/1000);
  lastFrame=now;
  if(running) {{
    t=Math.min(model.duration,t+dt*model.rate);
    if(t>=model.duration) {{running=false; play.textContent='▶ 재생';}}
  }}
  const a=sample(model.a,t), ba=sample(model.base,t);
  const dy=Math.max(-28,Math.min(28,ba*25+a*25*model.zoom));
  const dx=0, rot=0;
  const curG=1+(a+ba)/9.81;
  if(running) {{waveBuf.shift();waveBuf.push(model.peak>0?a/model.peak:0);}}
  clock.textContent = t.toFixed(1)+'초 · 진앙 수평 거리 '+sample(model.distance,t).toFixed(2)+' km';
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
  const wingFlex = Math.sin(t * 5.2) * baseVib * 0.4;

  if (!isGround) {{
    // 구름층
    clouds.forEach(c => {{
      const cloudX = ((c.x-t*(model.speed/3.6)*c.speed*0.035)%(winW+220)+(winW+220))%(winW+220)-100;
      ctx.fillStyle = `rgba(255, 255, 255, ${{c.alpha}})`;
      ctx.beginPath();
      ctx.ellipse(winX + cloudX, winY + c.y + wingFlex * 0.15, c.w * 0.5, c.h * 0.5, 0, 0, Math.PI * 2);
      ctx.fill();
    }});
  }} else {{
    // 활주로 배경
    ctx.fillStyle = "#475569";
    ctx.fillRect(winX, winY + 210, winW, 110);
    ctx.fillStyle = "#e2e8f0";
    for (let i = 0; i < 6; i++) {{
      ctx.fillRect(winX+i*44-(t*model.speed/3.6*0.7)%44,winY+252,24,5);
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
    ctx.fillStyle = "#22c55e";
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
  const binJitter = 0;
  ctx.save();
  ctx.translate(0, binJitter);

  ctx.fillStyle = "#d3dae3";
  ctx.fillRect(-60, -40, canvas.width + 120, 128);
  ctx.fillStyle = "#b9c3cf";
  ctx.fillRect(-60, 74, canvas.width + 120, 14);

  // LED 무드등 스트립
  ctx.fillStyle = moodColor;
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

  const beltOn = true;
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
  const cupJump = 0;
  const cupSlide = 0;
  const cupX = tblX + tblW * 0.5 + cupSlide;
  const cupY = tblY + 72 - cupJump;
  const waterTilt = 0;
  const ripple = Math.max(-3,Math.min(3,(a+ba)*10));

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

  // ================= 야간 / 비상 조명 오버레이 =================
  if (cabinDark > 0) {{
    ctx.fillStyle = `rgba(10, 15, 30, ${{cabinDark}})`;
    ctx.fillRect(-80, -80, canvas.width + 160, canvas.height + 160);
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

  ctx.fillStyle = "#4ade80";
  ctx.font = "bold 22px sans-serif";
  ctx.fillText(`M ${{magnitude.toFixed(1)}}`, 34, 48);

  ctx.fillStyle = "#e2e8f0";
  ctx.font = "bold 13px sans-serif";
  ctx.fillText(`하중계수: ${{curG.toFixed(4)}} g`, 34, 72);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "11px sans-serif";
  ctx.fillText(`추가 가속도 ${{a.toFixed(5)}} m/s²`, 34, 92);

  // 실시간 진동 파형 그래프
  ctx.strokeStyle = "#38bdf8";
  ctx.lineWidth = 2;
  ctx.beginPath();
  const gx = 190, gy = 45, gw = 100, gh = 24;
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


st.caption(f"실제 시간의 {rate}배속, 지진 성분의 시각 확대 ×{zoom}. 화면 이동은 가속도의 시각화이며 실제 변위가 아닙니다.")
a,b,c=st.columns(3)
a.metric("지표면 최대 가속도", f"{ground_peak:.6f} m/s²")
b.metric("평상시 가상 진동 최대", f"{np.max(np.abs(base)):.6f} m/s²")
c.metric("공중 / 지상 최대 가속도 비율", f"{peak/ground_peak*100:.4f}%" if ground_peak>0 and not ground else "해당 없음")
st.subheader("시간별 수직 가속도")
stride=max(1,len(time)//1000)
st.line_chart({"시간 (초)":time[::stride], "지표면":ground_a[::stride], "항공기 지진 성분":quake[::stride]}, x="시간 (초)", y=["지표면","항공기 지진 성분"])
st.line_chart({"시간 (초)":time[::stride], "항공기 지진 성분":quake[::stride], "평상시 가상 진동":base[::stride]}, x="시간 (초)", y=["항공기 지진 성분","평상시 가상 진동"])
st.caption("두 번째 그래프는 미세한 지진 성분과 평상시 진동의 상대적인 크기 비교입니다. 평상시 진동도 교육용 가정이며 인간의 체감 기준이 아닙니다.")
st.download_button("모의실험 데이터 CSV", data="time_s,distance_km,ground_accel_ms2,aircraft_quake_accel_ms2,baseline_accel_ms2\n"+"\n".join(f"{t:.3f},{r:.5f},{g:.9g},{a:.9g},{b:.9g}" for t,r,g,a,b in zip(time,distance,ground_a,quake,base)), file_name="flight_simulation.csv", mime="text/csv")

with st.expander("물리 원리와 모델의 한계"):
    st.markdown("**이동 위치:** 직선 항로에서 무풍·일정 속력을 가정합니다.")
    st.latex(r"x(t)=x_0+Vt,\quad R(t)=\sqrt{x(t)^2+b^2+d^2}")
    st.markdown("**지표 운동:** 기준 진동 속도와 지진 에너지의 제곱근 비율, 1/r 기하학적 확산을 가정합니다. 실제 지반운동 예측식이 아닙니다.")
    st.latex(r"v_0=v_{ref}10^{0.75(M-5)}\frac{20\,km}{R}")
    st.markdown("**대기:** 항공기 아래 지표에서 수직 평면 압력파가 전파된다고 가정합니다. 대기 흡수와 굴절·바람·지형 효과는 생략합니다.")
    st.latex(r"t_{air}=R/c_s+h/c_{air},\quad p'=\rho c_{air}w")
    st.markdown("**항공기:** 준정상 돌풍-양력 모델입니다. 자동조종·구조 공진·좌석 응답은 생략합니다.")
    st.latex(r"\Delta a_z=\frac{\rho VS C_{L_\alpha}w}{2m}")
    st.info("지진에 따른 산소마스크 낙하, 비상 경보, 날개 변형, 사람의 체감 여부를 판정하지 않습니다. 정상 상황의 기내 진동 또한 실측값이 아닌 시각화용 예시입니다.")
    st.markdown("[USGS 지진 규모와 진도](https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity) · [대기 압력파 관측 연구](https://doi.org/10.1029/2022GL098844) · [NACA 돌풍 하중 이론](https://ntrs.nasa.gov/citations/19930081194)")


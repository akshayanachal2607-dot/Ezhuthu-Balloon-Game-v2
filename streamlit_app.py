import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ezhuthu Balloon Game", page_icon="🎈", layout="wide")

st.markdown(
    """
    <style>
      .block-container { padding-top: 0.5rem; padding-bottom: 0; max-width: 1100px; }
      header, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

GAME_HTML = r'''
<!DOCTYPE html>
<html lang="ta">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ezhuthu Balloon Game v2</title>
  <style>
* { box-sizing: border-box; }
body {
  font-family: system-ui, -apple-system, "Noto Sans Tamil", sans-serif;
  margin: 0; padding: 16px; background: #e0f2fe; color: #172554;
}
header { text-align: center; }
header h1 { margin: 4px 0; font-size: 38px; }
.version {
  font-size: 14px; background: #ea580c; color: #fff;
  padding: 4px 10px; border-radius: 999px; vertical-align: middle;
}
main {
  display: grid; grid-template-columns: minmax(0, 2fr) minmax(280px, 1fr);
  gap: 18px; max-width: 1180px; margin: 0 auto; align-items: start;
}
@media (max-width: 820px) { main { grid-template-columns: 1fr; } }
.stage {
  position: relative; aspect-ratio: 4 / 3; border-radius: 18px; overflow: hidden;
  background: linear-gradient(#7dd3fc, #e0f2fe); box-shadow: 0 8px 30px rgba(0,0,0,.18);
}
.stage video, .stage canvas { position: absolute; inset: 0; width: 100%; height: 100%; }
.stage video { object-fit: cover; transform: scaleX(-1); opacity: .55; }
.stage canvas { touch-action: none; cursor: pointer; }
#status { text-align: center; color: #33506e; font-weight: 600; }
.panel { background: #fff; border-radius: 18px; padding: 18px; box-shadow: 0 8px 30px rgba(0,0,0,.10); }
.target-card { text-align: center; background: #fff7ed; border-radius: 14px; padding: 10px; }
.label { color: #9a3412; font-weight: 700; }
#targetLetter { font-size: 92px; line-height: 1.15; font-weight: 900; color: #c2410c; }
#targetWord { font-size: 24px; font-weight: 700; }
.hud { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; text-align: center; margin: 14px 0; }
.hud div { background: #eff6ff; border-radius: 12px; padding: 8px 2px; color: #33506e; }
.hud strong { font-size: 20px; color: #172554; }
button, select { width: 100%; padding: 12px; border-radius: 12px; font-size: 16px; margin: 6px 0; }
button { border: 2px solid #bae6fd; background: #f0f9ff; cursor: pointer; font-weight: 800; }
button.primary { background: #ea580c; border-color: #ea580c; color: #fff; font-size: 19px; }
select { border: 2px solid #bae6fd; background: #fff; }
label { font-weight: 800; display: block; margin-top: 8px; }
.hint { color: #33506e; line-height: 1.5; }
#message { text-align: center; font-size: 22px; font-weight: 900; min-height: 34px; }

</style>
  <script src="https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js"></script>
</head>
<body>
  <header>
    <h1>🎈 Ezhuthu Balloon Game <span class="version">v2 GAME</span></h1>
    <p>Sound-la kekura Tamil letter balloon-a kaiyaala touch panni pop pannunga!</p>
  </header>

  <main>
    <section class="stage-wrap">
      <div class="stage">
        <video id="video" playsinline></video>
        <canvas id="canvas" width="960" height="720"></canvas>
      </div>
      <p id="status">Camera Start click pannunga. Camera illana mouse vechum play pannalam.</p>
    </section>

    <aside class="panel">
      <div class="target-card">
        <div class="label">Indha letter-a pop pannunga</div>
        <div id="targetLetter">?</div>
        <div id="targetWord">Start click pannunga</div>
      </div>

      <div class="hud">
        <div>Score<br><strong id="score">0</strong></div>
        <div>Combo<br><strong id="combo">x0</strong></div>
        <div>Time<br><strong id="time">60</strong></div>
        <div>Lives<br><strong id="lives">❤️❤️❤️</strong></div>
      </div>

      <button id="cameraBtn">📷 Camera Start</button>
      <button id="startBtn" class="primary">▶️ Game Start</button>
      <button id="listenBtn">🔊 Sound Marupadiyum Kekalam</button>

      <label for="setSelect">Ezhuthu Vagai</label>
      <select id="setSelect">
        <option value="uyir">Uyir Ezhuthu (அ – ஔ)</option>
        <option value="mei">Mei Ezhuthu (க் – ன்)</option>
        <option value="all">Ellame (30)</option>
      </select>

      <p class="hint">
        PC-la kai / mouse, phone-la finger touch. Balloon-a touch panna pop aagum.
        Correct balloon = points + combo. Wrong balloon = oru life pogum.
      </p>
      <div id="message" aria-live="polite"></div>
    </aside>
  </main>

  <script>
// Uyir ezhuthu (12 vowels) + Mei ezhuthu (18 consonants with pulli).
// Ovvoru letter-kum example word + pronunciation sound irukku.
window.LETTER_SETS = {
  uyir: [
    { letter: "அ", word: "அம்மா", sound: "a", wordSound: "ammaa" },
    { letter: "ஆ", word: "ஆடு", sound: "aa", wordSound: "aadu" },
    { letter: "இ", word: "இலை", sound: "i", wordSound: "ilai" },
    { letter: "ஈ", word: "ஈ", sound: "ee", wordSound: "ee" },
    { letter: "உ", word: "உரல்", sound: "u", wordSound: "ural" },
    { letter: "ஊ", word: "ஊஞ்சல்", sound: "oo", wordSound: "oonjal" },
    { letter: "எ", word: "எலி", sound: "e", wordSound: "eli" },
    { letter: "ஏ", word: "ஏணி", sound: "ae", wordSound: "aeni" },
    { letter: "ஐ", word: "ஐந்து", sound: "ai", wordSound: "aindhu" },
    { letter: "ஒ", word: "ஒட்டகம்", sound: "o", wordSound: "ottagam" },
    { letter: "ஓ", word: "ஓடம்", sound: "oa", wordSound: "oadam" },
    { letter: "ஔ", word: "ஔவையார்", sound: "au", wordSound: "auvaiyaar" },
  ],
  mei: [
    { letter: "க்", word: "பக்கம்", sound: "ik", wordSound: "pakkam" },
    { letter: "ங்", word: "சங்கு", sound: "ing", wordSound: "sangu" },
    { letter: "ச்", word: "பச்சை", sound: "ich", wordSound: "pachchai" },
    { letter: "ஞ்", word: "மஞ்சள்", sound: "inj", wordSound: "manjal" },
    { letter: "ட்", word: "பட்டம்", sound: "it", wordSound: "pattam" },
    { letter: "ண்", word: "கண்", sound: "in (hard)", wordSound: "kan" },
    { letter: "த்", word: "பத்து", sound: "ith", wordSound: "paththu" },
    { letter: "ந்", word: "பந்து", sound: "in (soft)", wordSound: "pandhu" },
    { letter: "ப்", word: "அப்பம்", sound: "ip", wordSound: "appam" },
    { letter: "ம்", word: "அம்மா", sound: "im", wordSound: "ammaa" },
    { letter: "ய்", word: "காய்", sound: "iy", wordSound: "kaai" },
    { letter: "ர்", word: "கார்", sound: "ir", wordSound: "kaar" },
    { letter: "ல்", word: "கால்", sound: "il", wordSound: "kaal" },
    { letter: "வ்", word: "செவ்வாய்", sound: "iv", wordSound: "sevvaai" },
    { letter: "ழ்", word: "வாழ்", sound: "izh", wordSound: "vaazh" },
    { letter: "ள்", word: "பள்ளி", sound: "il (hard)", wordSound: "palli" },
    { letter: "ற்", word: "காற்று", sound: "itr", wordSound: "kaatru" },
    { letter: "ன்", word: "அன்பு", sound: "in (soft)", wordSound: "anbu" },
  ],
};

window.LETTERS = window.LETTER_SETS.uyir;

</script>
  <script>
const canvas = document.getElementById("canvas");
const ctx = canvas.getContext("2d");
const video = document.getElementById("video");
const statusEl = document.getElementById("status");
const messageEl = document.getElementById("message");
const setSelect = document.getElementById("setSelect");

let letters = window.LETTER_SETS.uyir;
let target = null;
let balloons = [];
let particles = [];
let pointer = null;
let smoothPointer = null;
let playing = false;
let score = 0;
let combo = 0;
let lives = 3;
let timeLeft = 60;
let lastSpawnAt = 0;
let timerId = null;
let audioCtx = null;
let pointerType = "mouse";

const COLORS = ["#ef4444", "#f97316", "#eab308", "#22c55e", "#06b6d4", "#8b5cf6", "#ec4899"];

/* ---------- Sound ---------- */
function ensureAudio() {
  if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (audioCtx.state === "suspended") audioCtx.resume();
  return audioCtx;
}
function tone(freq, duration = 0.15, delay = 0, type = "sine", volume = 0.12) {
  const ac = ensureAudio();
  const osc = ac.createOscillator();
  const gain = ac.createGain();
  const start = ac.currentTime + delay;
  osc.type = type;
  osc.frequency.setValueAtTime(freq, start);
  gain.gain.setValueAtTime(volume, start);
  gain.gain.exponentialRampToValueAtTime(0.001, start + duration);
  osc.connect(gain).connect(ac.destination);
  osc.start(start);
  osc.stop(start + duration);
}
function popSound(good) {
  if (good) {
    tone(720, 0.1, 0, "triangle", 0.16);
    tone(1080, 0.16, 0.07, "triangle", 0.14);
  } else {
    tone(220, 0.22, 0, "sawtooth", 0.06);
  }
}
function speak(text) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "ta-IN";
  utterance.rate = 0.75;
  utterance.pitch = 1.1;
  const voice = speechSynthesis.getVoices().find((v) => v.lang?.toLowerCase().startsWith("ta"));
  if (voice) utterance.voice = voice;
  speechSynthesis.speak(utterance);
}
function speakTarget() {
  if (target) speak(`${target.letter}. ${target.word}`);
}

/* ---------- Game ---------- */
function pickTarget() {
  target = letters[Math.floor(Math.random() * letters.length)];
  document.getElementById("targetLetter").textContent = target.letter;
  document.getElementById("targetWord").textContent = `${target.letter} — ${target.word}`;
  speakTarget();
}

function spawnBalloon(now) {
  if (!playing || balloons.length >= 6 || now - lastSpawnAt < 850) return;
  lastSpawnAt = now;
  const hasTarget = balloons.some((b) => b.item.letter === target.letter);
  const makeTarget = !hasTarget || Math.random() < 0.3;
  const item = makeTarget
    ? target
    : letters[Math.floor(Math.random() * letters.length)];
  balloons.push({
    item,
    x: 90 + Math.random() * (canvas.width - 180),
    y: canvas.height + 90,
    r: 60 + Math.random() * 16,
    speed: 1.25 + Math.min(score / 120, 1.4) + Math.random() * 0.55,
    wobble: Math.random() * Math.PI * 2,
    color: COLORS[Math.floor(Math.random() * COLORS.length)],
  });
}

function burst(x, y, color) {
  for (let i = 0; i < 26; i++) {
    const angle = (Math.PI * 2 * i) / 26;
    particles.push({
      x, y,
      vx: Math.cos(angle) * (2 + Math.random() * 4),
      vy: Math.sin(angle) * (2 + Math.random() * 4),
      life: 34,
      color,
    });
  }
}

function updateHud() {
  document.getElementById("score").textContent = score;
  document.getElementById("combo").textContent = `x${combo}`;
  document.getElementById("time").textContent = timeLeft;
  document.getElementById("lives").textContent = "❤️".repeat(Math.max(lives, 0)) || "💔";
}

function popBalloon(balloon) {
  burst(balloon.x, balloon.y, balloon.color);
  if (balloon.item.letter === target.letter) {
    combo += 1;
    const points = 10 + (combo - 1) * 2;
    score += points;
    messageEl.textContent = `🎉 Correct! +${points} · ${target.letter} — ${target.word}`;
    popSound(true);
    balloons = balloons.filter((b) => b !== balloon);
    pickTarget();
  } else {
    combo = 0;
    lives -= 1;
    messageEl.textContent = `Oops! Adhu ${balloon.item.letter}. ${target.letter} pop pannunga`;
    popSound(false);
    balloons = balloons.filter((b) => b !== balloon);
    if (lives <= 0) endGame();
  }
  updateHud();
}

function checkCollisions() {
  if (!playing || !pointer) return;
  for (const balloon of [...balloons]) {
    const dist = Math.hypot(pointer.x - balloon.x, pointer.y - balloon.y);
    if (dist < balloon.r + (pointerType === "touch" ? 48 : 24)) {
      popBalloon(balloon);
      break;
    }
  }
}

function drawBalloon(b) {
  ctx.save();
  ctx.beginPath();
  ctx.ellipse(b.x, b.y, b.r * 0.82, b.r, 0, 0, Math.PI * 2);
  ctx.fillStyle = b.color;
  ctx.globalAlpha = 0.92;
  ctx.fill();
  ctx.globalAlpha = 1;
  ctx.beginPath();
  ctx.moveTo(b.x - 8, b.y + b.r - 2);
  ctx.lineTo(b.x + 8, b.y + b.r - 2);
  ctx.lineTo(b.x, b.y + b.r + 14);
  ctx.closePath();
  ctx.fillStyle = b.color;
  ctx.fill();
  ctx.strokeStyle = "rgba(255,255,255,.75)";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(b.x, b.y + b.r + 14);
  ctx.quadraticCurveTo(b.x + 14, b.y + b.r + 42, b.x, b.y + b.r + 68);
  ctx.stroke();
  ctx.fillStyle = "#fff";
  ctx.font = `900 ${b.r}px 'Noto Sans Tamil', sans-serif`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(b.item.letter, b.x, b.y + 4);
  ctx.restore();
}

function gameLoop(now) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  spawnBalloon(now);

  balloons = balloons.filter((b) => b.y > -130);
  for (const b of balloons) {
    if (playing) {
      b.y -= b.speed;
      b.wobble += 0.035;
      b.x += Math.sin(b.wobble) * 0.8;
    }
    drawBalloon(b);
  }

  particles = particles.filter((p) => p.life > 0);
  for (const p of particles) {
    p.x += p.vx;
    p.y += p.vy;
    p.vy += 0.12;
    p.life -= 1;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 5, 0, Math.PI * 2);
    ctx.fillStyle = p.color;
    ctx.fill();
  }

  checkCollisions();

  if (pointer) {
    ctx.beginPath();
    ctx.arc(pointer.x, pointer.y, 24, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255, 210, 63, .9)";
    ctx.fill();
    ctx.lineWidth = 5;
    ctx.strokeStyle = "#ea580c";
    ctx.stroke();
    ctx.font = "30px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("👆", pointer.x, pointer.y);
  }
  requestAnimationFrame(gameLoop);
}

function startGame() {
  ensureAudio();
  score = 0;
  combo = 0;
  lives = 3;
  timeLeft = 60;
  balloons = [];
  particles = [];
  playing = true;
  messageEl.textContent = "🎈 Game start! Correct balloon pop pannunga!";
  pickTarget();
  updateHud();
  clearInterval(timerId);
  timerId = setInterval(() => {
    timeLeft -= 1;
    updateHud();
    if (timeLeft <= 0) endGame();
  }, 1000);
}

function endGame() {
  if (!playing) return;
  playing = false;
  clearInterval(timerId);
  messageEl.textContent = `🏆 Game Over! Score: ${score}`;
  [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.22, i * 0.11, "triangle", 0.13));
  speak(`Game over. Score ${score}`);
  updateHud();
}

document.getElementById("startBtn").addEventListener("click", startGame);
document.getElementById("listenBtn").addEventListener("click", () => {
  ensureAudio();
  speakTarget();
});
setSelect.addEventListener("change", () => {
  letters = setSelect.value === "all"
    ? [...window.LETTER_SETS.uyir, ...window.LETTER_SETS.mei]
    : window.LETTER_SETS[setSelect.value];
  if (playing) pickTarget();
});

/* Mouse / touch fallback */
function setPointer(event) {
  pointerType = event.pointerType || "mouse";
  const rect = canvas.getBoundingClientRect();
  pointer = {
    x: ((event.clientX - rect.left) / rect.width) * canvas.width,
    y: ((event.clientY - rect.top) / rect.height) * canvas.height,
  };
}
canvas.addEventListener("pointerdown", (event) => {
  event.preventDefault();
  ensureAudio();
  setPointer(event);
});
canvas.addEventListener("pointermove", (event) => {
  if (event.pointerType === "touch") event.preventDefault();
  setPointer(event);
});
canvas.addEventListener("touchstart", (e) => e.preventDefault(), { passive: false });
canvas.addEventListener("touchmove", (e) => e.preventDefault(), { passive: false });

/* ---------- Webcam hand tracking ---------- */
let cameraRunning = false;
async function startCamera() {
  ensureAudio();
  if (cameraRunning) return;
  if (typeof Hands === "undefined") {
    statusEl.textContent = "MediaPipe load aagala. Internet check pannunga, illa mouse vechu play pannunga.";
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { width: 960, height: 720 },
      audio: false,
    });
    video.srcObject = stream;
    await video.play();

    const hands = new Hands({
      locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/hands/${file}`,
    });
    hands.setOptions({
      maxNumHands: 1,
      modelComplexity: 1,
      minDetectionConfidence: 0.6,
      minTrackingConfidence: 0.6,
    });
    hands.onResults((results) => {
      const landmarks = results.multiHandLandmarks?.[0];
      if (!landmarks) return;
      const tip = landmarks[8]; // index finger tip
      const raw = { x: (1 - tip.x) * canvas.width, y: tip.y * canvas.height };
      smoothPointer = smoothPointer
        ? {
            x: smoothPointer.x + (raw.x - smoothPointer.x) * 0.45,
            y: smoothPointer.y + (raw.y - smoothPointer.y) * 0.45,
          }
        : raw;
      pointer = smoothPointer;
    });

    cameraRunning = true;
    statusEl.textContent = "Camera ready ✅ Game Start click pannunga!";
    const loop = async () => {
      if (!cameraRunning) return;
      await hands.send({ image: video });
      requestAnimationFrame(loop);
    };
    loop();
  } catch {
    statusEl.textContent = "Camera permission kedakala. Mouse vechu play panna mudiyum.";
  }
}
document.getElementById("cameraBtn").addEventListener("click", startCamera);

if ("speechSynthesis" in window) speechSynthesis.getVoices();
updateHud();
requestAnimationFrame(gameLoop);

</script>
</body>
</html>

'''

components.html(GAME_HTML, height=980, scrolling=True)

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

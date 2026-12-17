import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ловец шариков: Миры", layout="centered")

html_code = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  body { margin: 0; background: #0d0d15; display: flex; flex-direction: column; align-items: center; color: #fff; font-family: sans-serif; overflow: hidden; touch-action: none; }
  canvas { width: 100%; max-width: 600px; height: auto; border: 3px solid #2a2a4a; border-radius: 12px; box-shadow: 0 0 25px rgba(0,0,0,0.7); cursor: none; box-sizing: border-box; }
  #ui { display: flex; justify-content: space-between; align-items: center; width: 100%; max-width: 600px; margin-bottom: 10px; font-size: clamp(13px, 3vw, 17px); font-weight: bold; background: rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 8px; box-sizing: border-box; }
  .lvl { color: #ffd369; }
  .best { color: #4ecca3; }
  #muteBtn { background: rgba(255,255,255,0.15); border: none; color: #fff; font-size: 16px; padding: 4px 8px; border-radius: 6px; cursor: pointer; }
  .hint { margin-top: 8px; font-size: 13px; color: #aaa; text-align: center; }
</style>
</head>
<body>
<div id="ui">
  <div>Очки: <span id="score">0</span> <span class="best">(Рекорд: <span id="best">0</span>)</span></div>
  <div class="lvl">Ур. <span id="level">1</span>: <span id="worldName">Космос</span></div>
  <div>❤️ <span id="lives">5</span> <button id="muteBtn" title="Звук">🔊</button></div>
</div>
<canvas id="c" width="600" height="500"></canvas>
<div class="hint">Управляйте мышью или пальцем! Нажмите на экран для звука.</div>
<script>
const c = document.getElementById('c'), ctx = c.getContext('2d');
const scoreEl = document.getElementById('score'), bestEl = document.getElementById('best'), livesEl = document.getElementById('lives'), levelEl = document.getElementById('level'), worldEl = document.getElementById('worldName'), muteBtn = document.getElementById('muteBtn');

let score = 0, lives = 5, level = 1, gameOver = false, lvlTimer = 0, spawnCooldown = 0, combo = 0, muted = false;
let highScores = JSON.parse(localStorage.getItem('ballCatcherScores') || '[]');
bestEl.textContent = highScores.length ? highScores[0].score : 0;

// Синтезатор звуков (Web Audio API)
const AudioCtx = window.AudioContext || window.webkitAudioContext;
let audioCtx = null;

function initAudio() {
  if (!audioCtx) audioCtx = new AudioCtx();
  if (audioCtx.state === 'suspended') audioCtx.resume();
}

function playTone(freq, type, duration, vol = 0.15, slideTo = null) {
  if (muted) return;
  initAudio();
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
  if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, audioCtx.currentTime + duration);
  gain.gain.setValueAtTime(vol, audioCtx.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
  osc.connect(gain);
  gain.connect(audioCtx.destination);
  osc.start();
  osc.stop(audioCtx.currentTime + duration);
}

const sfx = {
  catch: () => {
    const pitch = Math.min(900, 350 + combo * 35);
    playTone(pitch, 'sine', 0.15, 0.15, pitch * 1.3);
  },
  bomb: () => playTone(140, 'sawtooth', 0.35, 0.25, 40),
  miss: () => playTone(220, 'triangle', 0.25, 0.2, 110),
  lvlUp: () => {
    [440, 554, 659, 880].forEach((f, idx) => setTimeout(() => playTone(f, 'sine', 0.2, 0.15), idx * 80));
  },
  over: () => {
    [330, 293, 261, 196].forEach((f, idx) => setTimeout(() => playTone(f, 'triangle', 0.25, 0.18), idx * 120));
  }
};

muteBtn.addEventListener('click', () => {
  muted = !muted;
  muteBtn.textContent = muted ? '🔇' : '🔊';
});

const worlds = [
  { name: "Космос", top: "#0b0c10", bot: "#1f2833", pCol: "#fff", dir: 1, grid: false },
  { name: "Неон", top: "#1a0b2e", bot: "#3b185f", pCol: "#00f5d4", dir: 1, grid: true },
  { name: "Матрица", top: "#021406", bot: "#082e12", pCol: "#00ff41", dir: 1, grid: false },
  { name: "Пустыня", top: "#3d1e08", bot: "#7a3b0e", pCol: "#ffd166", dir: 0.5, grid: false },
  { name: "Вулкан", top: "#2b0505", bot: "#5c0a0a", pCol: "#ff5400", dir: -1.5, grid: false }
];

const pad = { baseW: 130, w: 130, h: 15, x: 235, y: 470, col: '#e94560' };
let balls = [], parts = [], bgParts = [];
const colors = ['#4ecca3', '#ffd369', '#00adb5', '#a8d8ea', '#ff9a9e'];

for (let i = 0; i < 60; i++) bgParts.push({ x: Math.random()*600, y: Math.random()*500, s: Math.random()*2.5+0.5, v: Math.random()*1.2+0.4 });
const getWorld = () => worlds[(level - 1) % worlds.length];

function movePad(clientX) {
  initAudio();
  const r = c.getBoundingClientRect();
  const x = (clientX - r.left) * (c.width / r.width);
  pad.x = Math.max(0, Math.min(600 - pad.w, x - pad.w / 2));
}

c.addEventListener('mousemove', e => movePad(e.clientX));
c.addEventListener('touchstart', e => {
  e.preventDefault();
  initAudio();
  if (gameOver) reset();
  else if (e.touches.length > 0) movePad(e.touches[0].clientX);
}, { passive: false });
c.addEventListener('touchmove', e => {
  e.preventDefault();
  if (!gameOver && e.touches.length > 0) movePad(e.touches[0].clientX);
}, { passive: false });
c.addEventListener('click', () => { initAudio(); if (gameOver) reset(); });

function saveRecord() {
  if (score > 0) {
    highScores.push({ score, level, date: new Date().toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' }) });
    highScores.sort((a, b) => b.score - a.score);
    highScores = highScores.slice(0, 5);
    localStorage.setItem('ballCatcherScores', JSON.stringify(highScores));
    bestEl.textContent = highScores[0].score;
  }
}

function triggerGameOver() {
  gameOver = true;
  c.style.cursor = 'pointer';
  sfx.over();
  saveRecord();
}

function spawn() {
  const isBomb = Math.random() < Math.min(0.30, 0.10 + (level - 1) * 0.03);
  const r = isBomb ? 14 : Math.random() * 6 + 12;
  const speed = Math.random() * 0.8 + 1.4 + (level - 1) * 0.35;
  balls.push({ x: Math.random()*(600-r*2)+r, y: -r, r, v: speed, col: isBomb ? '#ff2e63' : colors[Math.floor(Math.random()*colors.length)], isBomb });
  spawnCooldown = Math.max(35, 75 - (level - 1) * 5);
}

function boom(x, y, col) {
  for (let i = 0; i < 12; i++) parts.push({ x, y, vx: (Math.random()-0.5)*6, vy: (Math.random()-0.5)*6, r: Math.random()*3+1, col, a: 1 });
}

function update() {
  if (gameOver) return;
  if (lvlTimer > 0) lvlTimer--;
  if (spawnCooldown > 0) spawnCooldown--;
  
  const w = getWorld();
  bgParts.forEach(p => {
    p.y += p.v * w.dir * (1 + level * 0.08);
    if (p.y > 500) { p.y = 0; p.x = Math.random()*600; }
    if (p.y < 0) { p.y = 500; p.x = Math.random()*600; }
  });
  
  if (spawnCooldown <= 0) spawn();

  for (let i = balls.length - 1; i >= 0; i--) {
    let b = balls[i];
    b.y += b.v;
    if (b.y + b.r >= pad.y && b.y - b.r <= pad.y + pad.h && b.x + b.r*0.5 >= pad.x && b.x - b.r*0.5 <= pad.x + pad.w) {
      if (b.isBomb) {
        combo = 0; lives--; livesEl.textContent = lives; boom(b.x, b.y, '#ff2e63'); sfx.bomb();
        if (lives <= 0) triggerGameOver();
      } else {
        combo++; score += 10; scoreEl.textContent = score; boom(b.x, b.y, b.col); sfx.catch();
        let newLvl = Math.floor(score / 100) + 1;
        if (newLvl > level) {
          level = newLvl; levelEl.textContent = level; worldEl.textContent = getWorld().name;
          lvlTimer = 100; pad.w = Math.max(70, pad.baseW - (level - 1) * 5);
          balls = balls.filter(x => !x.isBomb); sfx.lvlUp();
        }
      }
      balls.splice(i, 1); continue;
    }
    if (b.y - b.r > 500) {
      if (!b.isBomb) {
        combo = 0; lives--; livesEl.textContent = lives; sfx.miss();
        if (lives <= 0) triggerGameOver();
      }
      balls.splice(i, 1);
    }
  }
  for (let i = parts.length - 1; i >= 0; i--) {
    let p = parts[i]; p.x += p.vx; p.y += p.vy; p.a -= 0.03;
    if (p.a <= 0) parts.splice(i, 1);
  }
}

function draw() {
  const w = getWorld();
  const g = ctx.createLinearGradient(0, 0, 0, 500);
  g.addColorStop(0, w.top); g.addColorStop(1, w.bot);
  ctx.fillStyle = g; ctx.fillRect(0, 0, 600, 500);

  if (w.grid) {
    ctx.strokeStyle = 'rgba(0,245,212,0.12)'; ctx.lineWidth = 1;
    for (let x = 0; x < 600; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 500); ctx.stroke(); }
    for (let y = 0; y < 500; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(600, y); ctx.stroke(); }
  }

  ctx.fillStyle = w.pCol; ctx.globalAlpha = 0.5;
  bgParts.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, p.s, 0, Math.PI*2); ctx.fill(); });
  ctx.globalAlpha = 1;

  ctx.shadowBlur = 10; ctx.shadowColor = pad.col; ctx.fillStyle = pad.col;
  ctx.beginPath(); ctx.roundRect(pad.x, pad.y, pad.w, pad.h, 8); ctx.fill();
  ctx.shadowBlur = 0;

  balls.forEach(b => {
    ctx.beginPath(); ctx.arc(b.x, b.y, b.r, 0, Math.PI*2); ctx.fillStyle = b.col; ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.3)'; ctx.beginPath(); ctx.arc(b.x - b.r*0.3, b.y - b.r*0.3, b.r*0.25, 0, Math.PI*2); ctx.fill();
    if (b.isBomb) {
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 2; ctx.beginPath();
      ctx.moveTo(b.x-5, b.y-5); ctx.lineTo(b.x+5, b.y+5); ctx.moveTo(b.x+5, b.y-5); ctx.lineTo(b.x-5, b.y+5); ctx.stroke();
    }
  });

  parts.forEach(p => {
    ctx.save(); ctx.globalAlpha = p.a; ctx.fillStyle = p.col;
    ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI*2); ctx.fill(); ctx.restore();
  });

  if (lvlTimer > 0 && !gameOver) {
    ctx.save(); ctx.fillStyle = '#ffd369'; ctx.font = 'bold 34px sans-serif'; ctx.textAlign = 'center';
    ctx.globalAlpha = Math.min(1, lvlTimer / 30);
    ctx.fillText(`УРОВЕНЬ ${level}`, 300, 235);
    ctx.fillStyle = '#fff'; ctx.font = '20px sans-serif'; ctx.fillText(w.name, 300, 270); ctx.restore();
  }

  if (gameOver) {

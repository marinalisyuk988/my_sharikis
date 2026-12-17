import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ловец шариков: Миры", layout="centered")

p1 = """<!DOCTYPE html><html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
  body { margin: 0; background: #0d0d15; display: flex; flex-direction: column; align-items: center; color: #fff; font-family: sans-serif; overflow: hidden; touch-action: none; }
  canvas { width: 100%; max-width: 600px; height: auto; border: 3px solid #2a2a4a; border-radius: 12px; box-shadow: 0 0 25px rgba(0,0,0,0.7); cursor: none; box-sizing: border-box; }
  #ui { display: flex; justify-content: space-between; align-items: center; width: 100%; max-width: 600px; margin-bottom: 10px; font-size: clamp(13px, 3vw, 17px); font-weight: bold; background: rgba(255,255,255,0.08); padding: 8px 14px; border-radius: 8px; box-sizing: border-box; }
  .lvl { color: #ffd369; } .best { color: #4ecca3; }
  #muteBtn { background: rgba(255,255,255,0.15); border: none; color: #fff; font-size: 14px; padding: 4px 8px; border-radius: 6px; cursor: pointer; }
  .hint { margin-top: 8px; font-size: 13px; color: #aaa; text-align: center; }
</style></head><body>
<div id="ui">
  <div>Очки: <span id="score">0</span> <span class="best">(Рекорд: <span id="best">0</span>)</span></div>
  <div class="lvl">Ур. <span id="level">1</span>: <span id="worldName">Космос</span></div>
  <div>Жизни: <span id="lives">5</span> <button id="muteBtn">Звук: ВКЛ</button></div>
</div>
<canvas id="c" width="600" height="500"></canvas>
<div class="hint">Управляйте мышью или пальцем! Нажмите на экран для звука.</div>
<script>
const c = document.getElementById('c'), ctx = c.getContext('2d');
const scoreEl = document.getElementById('score'), bestEl = document.getElementById('best'), livesEl = document.getElementById('lives'), levelEl = document.getElementById('level'), worldEl = document.getElementById('worldName'), muteBtn = document.getElementById('muteBtn');
let score = 0, lives = 5, level = 1, gameOver = false, lvlTimer = 0, spawnCd = 0, combo = 0, muted = false;
let highScores = JSON.parse(localStorage.getItem('ballScores') || '[]');
bestEl.textContent = highScores.length ? highScores[0].score : 0;

const AudioCtx = window.AudioContext || window.webkitAudioContext;
let audioCtx = null;
function initAudio() { if (!audioCtx) audioCtx = new AudioCtx(); if (audioCtx.state === 'suspended') audioCtx.resume(); }
function playTone(freq, type, dur, vol, slide) {
  if (muted) return; initAudio();
  const osc = audioCtx.createOscillator(), gain = audioCtx.createGain();
  osc.type = type; osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
  if (slide) osc.frequency.exponentialRampToValueAtTime(slide, audioCtx.currentTime + dur);
  gain.gain.setValueAtTime(vol || 0.15, audioCtx.currentTime); gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
  osc.connect(gain); gain.connect(audioCtx.destination); osc.start(); osc.stop(audioCtx.currentTime + dur);
}
const sfx = {
  catch: () => { const p = Math.min(900, 350 + combo * 35); playTone(p, 'sine', 0.15, 0.15, p * 1.3); },
  bomb: () => playTone(140, 'sawtooth', 0.35, 0.25, 40),
  miss: () => playTone(220, 'triangle', 0.25, 0.2, 110),
  lvlUp: () => [440, 554, 659, 880].forEach((f, i) => setTimeout(() => playTone(f, 'sine', 0.2, 0.15), i * 80)),
  over: () => [330, 293, 261, 196].forEach((f, i) => setTimeout(() => playTone(f, 'triangle', 0.25, 0.18), i * 120))
};
muteBtn.onclick = () => { muted = !muted; muteBtn.textContent = muted ? 'Звук: ВЫКЛ' : 'Звук: ВКЛ'; };
const worlds = [
  { name: "Космос", top: "#0b0c10", bot: "#1f2833", pCol: "#fff", dir: 1, grid: false },
  { name: "Неон", top: "#1a0b2e", bot: "#3b185f", pCol: "#00f5d4", dir: 1, grid: true },
  { name: "Матрица", top: "#021406", bot: "#082e12", pCol: "#00ff41", dir: 1, grid: false },
  { name: "Пустыня", top: "#3d1e08", bot: "#7a3b0e", pCol: "#ffd166", dir: 0.5, grid: false },
  { name: "Вулкан", top: "#2b0505", bot: "#5c0a0a", pCol: "#ff5400", dir: -1.5, grid: false }
];
const pad = { baseW: 130, w: 130, h: 15, x: 235, y: 470, col: '#e94560' };
let balls = new Array(), parts = new Array(), bgParts = new Array();
const colors = ['#4ecca3', '#ffd369', '#00adb5', '#a8d8ea', '#ff9a9e'];
for (let i = 0; i < 60; i++) bgParts.push({ x: Math.random()*600, y: Math.random()*500, s: Math.random()*2.5+0.5, v: Math.random()*1.2+0.4 });
const getWorld = () => worlds[(level - 1) % worlds.length];
"""

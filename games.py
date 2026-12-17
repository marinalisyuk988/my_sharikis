import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ловец шариков: Миры", layout="centered")

html_code = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            background-color: #0d0d15;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow: hidden;
        }
        canvas {
            border: 3px solid #2a2a4a;
            border-radius: 12px;
            box-shadow: 0 0 25px rgba(0, 0, 0, 0.7);
            cursor: none;
        }
        #ui {
            display: flex;
            justify-content: space-between;
            width: 600px;
            margin-bottom: 10px;
            font-size: 19px;
            font-weight: bold;
            background: rgba(255, 255, 255, 0.05);
            padding: 10px 15px;
            border-radius: 8px;
            box-sizing: border-box;
        }
        .level-badge {
            color: #ffd369;
        }
        .hint {
            margin-top: 10px;
            font-size: 14px;
            color: #aaa;
        }
    </style>
</head>
<body>

    <div id="ui">
        <div>Очки: <span id="score">0</span></div>
        <div class="level-badge">Уровень <span id="level">1</span>: <span id="worldName">Космос</span></div>
        <div>Жизни: <span id="lives">3</span></div>
    </div>
    <canvas id="gameCanvas" width="600" height="500"></canvas>
    <div class="hint">Каждые 100 очков — новый мир и повышенная сложность!</div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('score');
        const livesEl = document.getElementById('lives');
        const levelEl = document.getElementById('level');
        const worldNameEl = document.getElementById('worldName');

        let score = 0;
        let lives = 3;
        let level = 1;
        let gameOver = false;
        let levelUpTimer = 0;

        // Настройки миров для разных уровней
        const worlds = [
            { name: "Глубокий космос", bgTop: "#0b0c10", bgBot: "#1f2833", particleColor: "#ffffff", dir: 1, grid: false },
            { name: "Неоновый город", bgTop: "#1a0b2e", bgBot: "#3b185f", particleColor: "#00f5d4", dir: 1, grid: true },
            { name: "Цифровая матрица", bgTop: "#021406", bgBot: "#082e12", particleColor: "#00ff41", dir: 1, grid: false },
            { name: "Золотая пустыня", bgTop: "#3d1e08", bgBot: "#7a3b0e", particleColor: "#ffd166", dir: 0.5, grid: false },
            { name: "Ядро вулкана", bgTop: "#2b0505", bgBot: "#5c0a0a", particleColor: "#ff5400", dir: -1.5, grid: false }
        ];

        const paddle = {
            baseWidth: 110,
            width: 110,
            height: 15,
            x: canvas.width / 2 - 55,
            y: canvas.height - 30,
            color: '#e94560'
        };

        let balls = [];
        let particles = [];
        let bgParticles = []; // Частицы для живого фона (звезды, угольки)
        const colors = ['#4ecca3', '#ffd369', '#00adb5', '#a8d8ea', '#ff9a9e'];

        // Создаем фоновые элементы (звезды/пылинки)
        function initBgParticles() {
            bgParticles = [];
            for (let i = 0; i < 60; i++) {
                bgParticles.push({
                    x: Math.random() * canvas.width,
                    y: Math.random() * canvas.height,
                    size: Math.random() * 2.5 + 0.5,
                    speed: Math.random() * 1.5 + 0.5
                });
            }
        }

        function getCurrentWorld() {
            return worlds[(level - 1) % worlds.length];
        }

        canvas.addEventListener('mousemove', (e) => {
            const rect = canvas.getBoundingClientRect();
            const mouseX = e.clientX - rect.left;
            paddle.x = mouseX - paddle.width / 2;

            if (paddle.x < 0) paddle.x = 0;
            if (paddle.x + paddle.width > canvas.width) paddle.x = canvas.width - paddle.width;
        });

        canvas.addEventListener('click', () => {
            if (gameOver) {
                resetGame();
            }
        });

        function checkLevelUp() {
            const newLevel = Math.floor(score / 100) + 1;
            if (newLevel > level) {
                level = newLevel;
                const world = getCurrentWorld();
                levelEl.textContent = level;
                worldNameEl.textContent = world.name;
                levelUpTimer = 100;
                paddle.width = Math.max(50, paddle.baseWidth - (level - 1) * 7);
                balls = balls.filter(b => !b.isBomb);
            }
        }

        function spawnBall() {
            const bombChance = Math.min(0.45, 0.15 + (level - 1) * 0.04);
            const isBomb = Math.random() < bombChance;
            const radius = isBomb ? 14 : Math.random() * 7 + 10;
            const baseSpeed = 2 + (level - 1) * 0.65;
            
            balls.push({
                x: Math.random() * (canvas.width - radius * 2) + radius,
                y: -radius,
                radius: radius,
                speed: Math.random() * 1.5 + baseSpeed,
                color: isBomb ? '#ff2e63' : colors[Math.floor(Math.random() * colors.length)],
                isBomb: isBomb
            });
        }

        function createParticles(x, y, color) {
            for (let i = 0; i < 12; i++) {
                particles.push({
                    x: x,
                    y: y,
                    vx: (Math.random() - 0.5) * 6,
                    vy: (Math.random() - 0.5) * 6,
                    radius: Math.random() * 3 + 1,
                    color: color,
                    alpha: 1
                });
            }
        }

        function update() {
            if (gameOver) return;

            if (levelUpTimer > 0) levelUpTimer--;

            const world = getCurrentWorld();

            // Движение фоновых частиц
            bgParticles.forEach(bp => {
                bp.y += bp.speed * world.dir * (1 + level * 0.1);
                if (bp.y > canvas.height) {
                    bp.y = 0;
                    bp.x = Math.random() * canvas.width;
                } else if (bp.y < 0) {
                    bp.y = canvas.height;
                    bp.x = Math.random() * canvas.width;
                }
            });

            const spawnRate = Math.min(0.08, 0.025 + (level - 1) * 0.006);
            if (Math.random() < spawnRate) {
                spawnBall();
            }

            for (let i = balls.length - 1; i >= 0; i--) {
                let b = balls[i];
                b.y += b.speed;

                if (b.y + b.radius >= paddle.y &&
                    b.y - b.radius <= paddle.y + paddle.height &&
                    b.x >= paddle.x &&
                    b.x <= paddle.x + paddle.width) {
                    
                    if (b.isBomb) {
                        lives--;
                        livesEl.textContent = lives;
                        createParticles(b.x, b.y, '#ff2e63');
                        if (lives <= 0) endGame();
                    } else {
                        score += 10;
                        scoreEl.textContent = score;
                        createParticles(b.x, b.y, b.color);
                        checkLevelUp();
                    }
                    balls.splice(i, 1);
                    continue;
                }

                if (b.y - b.radius > canvas.height) {
                    if (!b.isBomb) {
                        lives--;
                        livesEl.textContent = lives;
                        if (lives <= 0) endGame();
                    }
                    balls.splice(i, 1);
                }
            }

            for (let i = particles.length - 1; i >= 0; i--) {
                let p = particles[i];
                p.x += p.vx;
                p.y += p.vy;
                p.alpha -= 0.03;
                if (p.alpha <= 0) {
                    particles.splice(i, 1);
                }
            }
        }

        function drawBackground() {
            const world = getCurrentWorld();
            
            // Градиентное небо мира
            const grad = ctx.createLinearGradient(0, 0, 0, canvas.height);
            grad.addColorStop(0, world.bgTop);
            grad.addColorStop(1, world.bgBot);
            ctx.fillStyle = grad;
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            // Неоновая сетка для 2-го уровня
            if (world.grid) {
                ctx.strokeStyle = 'rgba(0, 245, 212, 0.12)';
                ctx.lineWidth = 1;
                for (let x = 0; x < canvas.width; x += 40) {
                    ctx.beginPath();
                    ctx.moveTo(x, 0);
                    ctx.lineTo(x, canvas.height);
                    ctx.stroke();
                }
                for (let y = 0; y < canvas.height; y += 40) {
                    ctx.beginPath();
                    ctx.moveTo(0, y);
                    ctx.lineTo(canvas.width, y);
                    ctx.stroke();
                }
            }

            // Фоновые частицы (звезды / угольки)
            ctx.fillStyle = world.particleColor;
            bgParticles.forEach(bp => {
                ctx.globalAlpha = 0.5;
                ctx.beginPath();
                ctx.arc(bp.x, bp.y, bp.size, 0, Math.PI * 2);
                ctx.fill();
            });
            ctx.globalAlpha = 1.0;
        }

        function draw() {
            drawBackground();

            // Платформа со свечением
            ctx.shadowBlur = 10;
            ctx.shadowColor = paddle.color;
            ctx.fillStyle = paddle.color;
            ctx.beginPath();

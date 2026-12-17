import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Ловец шариков", layout="centered")

html_code = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <style>
        body {
            margin: 0;
            background-color: #1a1a2e;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            overflow: hidden;
        }
        canvas {
            background-color: #16213e;
            border: 3px solid #0f3460;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0, 0, 0, 0.5);
            cursor: none;
        }
        #ui {
            display: flex;
            justify-content: space-between;
            width: 600px;
            margin-bottom: 10px;
            font-size: 20px;
            font-weight: bold;
        }
        .level-badge {
            color: #ffd369;
        }
        .hint {
            margin-top: 10px;
            font-size: 14px;
            color: #888;
        }
    </style>
</head>
<body>

    <div id="ui">
        <div>Очки: <span id="score">0</span></div>
        <div class="level-badge">Уровень: <span id="level">1</span></div>
        <div>Жизни: <span id="lives">3</span></div>
    </div>
    <canvas id="gameCanvas" width="600" height="500"></canvas>
    <div class="hint">Каждые 100 очков — новый уровень! Уворачивайтесь от красных бомб.</div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreEl = document.getElementById('score');
        const livesEl = document.getElementById('lives');
        const levelEl = document.getElementById('level');

        let score = 0;
        let lives = 3;
        let level = 1;
        let gameOver = false;
        let levelUpTimer = 0;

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
        const colors = ['#4ecca3', '#ffd369', '#00adb5', '#a8d8ea', '#aa96da'];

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
                levelEl.textContent = level;
                levelUpTimer = 90;
                paddle.width = Math.max(50, paddle.baseWidth - (level - 1) * 8);
                balls = balls.filter(b => !b.isBomb);
            }
        }

        function spawnBall() {
            const bombChance = Math.min(0.45, 0.15 + (level - 1) * 0.04);
            const isBomb = Math.random() < bombChance;
            const radius = isBomb ? 14 : Math.random() * 7 + 10;
            const baseSpeed = 2 + (level - 1) * 0.7;
            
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

            if (levelUpTimer > 0) {
                levelUpTimer--;
            }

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

        function draw() {
            ctx.fillStyle = 'rgba(22, 33, 62, 0.4)';
            ctx.fillRect(0, 0, canvas.width, canvas.height);

            ctx.fillStyle = paddle.color;
            ctx.beginPath();
            ctx.roundRect(paddle.x, paddle.y, paddle.width, paddle.height, 8);
            ctx.fill();

            balls.forEach(b => {
                ctx.beginPath();
                ctx.arc(b.x, b.y, b.radius, 0, Math.PI * 2);
                ctx.fillStyle = b.color;
                ctx.fill();

                if (b.isBomb) {
                    ctx.strokeStyle = '#fff';
                    ctx.lineWidth = 2;
                    ctx.beginPath();
                    ctx.moveTo(b.x - 5, b.y - 5);
                    ctx.lineTo(b.x + 5, b.y + 5);
                    ctx.moveTo(b.x + 5, b.y - 5);
                    ctx.lineTo(b.x - 5, b.y + 5);
                    ctx.stroke();
                }
            });

            particles.forEach(p => {
                ctx.save();
                ctx.globalAlpha = p.alpha;
                ctx.fillStyle = p.color;
                ctx.beginPath();
                ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
                ctx.fill();
                ctx.restore();
            });

            if (levelUpTimer > 0 && !gameOver) {
                ctx.save();
                ctx.fillStyle = '#ffd369';
                ctx.font = 'bold 36px sans-serif';
                ctx.textAlign = 'center';
                ctx.globalAlpha = Math.min(1, levelUpTimer / 30);
                ctx.fillText(`УРОВЕНЬ ${level}!`, canvas.width / 2, canvas.height / 2);
                ctx.restore();
            }

            if (gameOver) {
                ctx.fillStyle = 'rgba(0, 0, 0, 0.75)';
                ctx.fillRect(0, 0, canvas.width, canvas.height);

                ctx.fillStyle = '#fff';
                ctx.font = 'bold 40px sans-serif';
                ctx.textAlign = 'center';
                ctx.fillText('ИГРА ОКОНЧЕНА', canvas.width / 2, canvas.height / 2 - 40);

                ctx.font = '22px sans-serif';
                ctx.fillStyle = '#ffd369';
                ctx.fillText(`Достигнутый уровень: ${level}`, canvas.width / 2, canvas.height / 2 + 5);

                ctx.fillStyle = '#fff';
                ctx.fillText(`Итоговый счет: ${score}`, canvas.width / 2, canvas.height / 2 + 40);
                
                ctx.font = '18px sans-serif';
                ctx.fillStyle = '#4ecca3';
                ctx.fillText('Кликните мышью, чтобы начать заново', canvas.width / 2, canvas.height / 2 + 85);
            }
        }

        function endGame() {
            gameOver = true;
            canvas.style.cursor = 'pointer';
        }

        function resetGame() {
            score = 0;
            lives = 3;
            level = 1;
            levelUpTimer = 0;
            paddle.width = paddle.baseWidth;
            balls = [];
            particles = [];
            gameOver = false;
            scoreEl.textContent = score;
            livesEl.textContent = lives;
            levelEl.textContent = level;
            canvas.style.cursor = 'none';
        }

        function gameLoop() {
            update();
            draw();
            requestAnimationFrame(gameLoop);
        }

        gameLoop();
    </script>
</body>
</html>
"""

# Встраиваем игру на страницу Streamlit
components.html(html_code, height=600)

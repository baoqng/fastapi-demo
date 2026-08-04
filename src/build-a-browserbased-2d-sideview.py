# bloom-deps: flask==3.*

import os
import sys
from flask import Flask, Response

app = Flask(__name__)

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pickleball</title>
<style>
  body {
    background: #1a1a2e;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    margin: 0;
    font-family: Arial, sans-serif;
  }
  #scoreboard {
    color: #fff;
    font-size: 24px;
    margin-bottom: 8px;
    letter-spacing: 2px;
  }
  #gameCanvas {
    border: 3px solid #444;
    background: #16213e;
    display: block;
  }
  #playAgainBtn {
    display: none;
    margin-top: 16px;
    padding: 12px 32px;
    font-size: 20px;
    background: #e94560;
    color: #fff;
    border: none;
    border-radius: 8px;
    cursor: pointer;
  }
  #playAgainBtn:hover {
    background: #c73652;
  }
</style>
</head>
<body>
<div id="scoreboard">P1: 0 &nbsp;&nbsp;&nbsp; P2: 0</div>
<canvas id="gameCanvas" width="800" height="400"></canvas>
<button id="playAgainBtn">Play Again</button>
<script>
(function() {
  const canvas = document.getElementById('gameCanvas');
  const ctx = canvas.getContext('2d');
  const scoreboard = document.getElementById('scoreboard');
  const playAgainBtn = document.getElementById('playAgainBtn');

  const WIDTH = 800;
  const HEIGHT = 400;
  const NET_X = WIDTH / 2;
  const NET_WIDTH = 4;
  const PADDLE_WIDTH = 10;
  const PADDLE_HEIGHT = 60;
  const BALL_RADIUS = 8;
  const BASE_SPEED = 5;
  const SPEED_INCREMENT = 0.5;
  const MAX_PADDLE_SPEED = 5;
  const WIN_SCORE = 11;
  const PADDLE_SPEED = 6;

  let score1 = 0;
  let score2 = 0;
  let gameOver = false;
  let winner = 0;
  let animationId = null;

  // Paddles
  let p1 = { x: 20, y: HEIGHT / 2 - PADDLE_HEIGHT / 2, vy: 0, prevY: HEIGHT / 2 - PADDLE_HEIGHT / 2 };
  let p2 = { x: WIDTH - 20 - PADDLE_WIDTH, y: HEIGHT / 2 - PADDLE_HEIGHT / 2, vy: 0, prevY: HEIGHT / 2 - PADDLE_HEIGHT / 2 };

  // Ball
  let ball = { x: 0, y: 0, vx: 0, vy: 0, speed: BASE_SPEED };

  // Keys
  const keys = {};

  document.addEventListener('keydown', function(e) {
    keys[e.key] = true;
    // Prevent arrow keys from scrolling
    if (['ArrowUp', 'ArrowDown', ' '].includes(e.key)) {
      e.preventDefault();
    }
  });
  document.addEventListener('keyup', function(e) {
    keys[e.key] = false;
  });

  function serveBall() {
    ball.x = WIDTH / 2;
    ball.y = HEIGHT / 2;
    ball.speed = BASE_SPEED;
    // Random side, 45 degrees
    const goRight = Math.random() < 0.5;
    ball.vx = goRight ? ball.speed * Math.cos(Math.PI / 4) : -ball.speed * Math.cos(Math.PI / 4);
    ball.vy = (Math.random() < 0.5 ? 1 : -1) * ball.speed * Math.sin(Math.PI / 4);
  }

  function resetGame() {
    score1 = 0;
    score2 = 0;
    gameOver = false;
    winner = 0;
    p1.y = HEIGHT / 2 - PADDLE_HEIGHT / 2;
    p1.prevY = p1.y;
    p1.vy = 0;
    p2.y = HEIGHT / 2 - PADDLE_HEIGHT / 2;
    p2.prevY = p2.y;
    p2.vy = 0;
    playAgainBtn.style.display = 'none';
    updateScoreboard();
    serveBall();
    if (!animationId) {
      animationId = requestAnimationFrame(gameLoop);
    }
  }

  function updateScoreboard() {
    scoreboard.textContent = 'P1: ' + score1 + '   P2: ' + score2;
  }

  function checkWin() {
    if (score1 >= WIN_SCORE && score1 - score2 >= 2) {
      return 1;
    }
    if (score2 >= WIN_SCORE && score2 - score1 >= 2) {
      return 2;
    }
    return 0;
  }

  function clamp(val, min, max) {
    return Math.max(min, Math.min(max, val));
  }

  function updatePaddles() {
    p1.prevY = p1.y;
    p2.prevY = p2.y;

    if (keys['w'] || keys['W']) {
      p1.y -= PADDLE_SPEED;
    }
    if (keys['s'] || keys['S']) {
      p1.y += PADDLE_SPEED;
    }
    if (keys['ArrowUp']) {
      p2.y -= PADDLE_SPEED;
    }
    if (keys['ArrowDown']) {
      p2.y += PADDLE_SPEED;
    }

    p1.y = clamp(p1.y, 0, HEIGHT - PADDLE_HEIGHT);
    p2.y = clamp(p2.y, 0, HEIGHT - PADDLE_HEIGHT);

    p1.vy = p1.y - p1.prevY;
    p2.vy = p2.y - p2.prevY;
  }

  function updateBall() {
    if (gameOver) return;

    ball.x += ball.vx;
    ball.y += ball.vy;

    // Wall bounce top/bottom
    if (ball.y - BALL_RADIUS <= 0) {
      ball.y = BALL_RADIUS;
      ball.vy = Math.abs(ball.vy);
    }
    if (ball.y + BALL_RADIUS >= HEIGHT) {
      ball.y = HEIGHT - BALL_RADIUS;
      ball.vy = -Math.abs(ball.vy);
    }

    // Paddle collision P1 (left paddle)
    if (
      ball.vx < 0 &&
      ball.x - BALL_RADIUS <= p1.x + PADDLE_WIDTH &&
      ball.x - BALL_RADIUS >= p1.x &&
      ball.y + BALL_RADIUS >= p1.y &&
      ball.y - BALL_RADIUS <= p1.y + PADDLE_HEIGHT
    ) {
      ball.x = p1.x + PADDLE_WIDTH + BALL_RADIUS;
      ball.speed += SPEED_INCREMENT;
      ball.vx = ball.speed * Math.cos(Math.PI / 4);
      let paddleVy = clamp(p1.vy, -MAX_PADDLE_SPEED, MAX_PADDLE_SPEED);
      if (paddleVy !== 0) {
        ball.vy = paddleVy;
      }
    }

    // Paddle collision P2 (right paddle)
    if (
      ball.vx > 0 &&
      ball.x + BALL_RADIUS >= p2.x &&
      ball.x + BALL_RADIUS <= p2.x + PADDLE_WIDTH &&
      ball.y + BALL_RADIUS >= p2.y &&
      ball.y - BALL_RADIUS <= p2.y + PADDLE_HEIGHT
    ) {
      ball.x = p2.x - BALL_RADIUS;
      ball.speed += SPEED_INCREMENT;
      ball.vx = -ball.speed * Math.cos(Math.PI / 4);
      let paddleVy = clamp(p2.vy, -MAX_PADDLE_SPEED, MAX_PADDLE_SPEED);
      if (paddleVy !== 0) {
        ball.vy = paddleVy;
      }
    }

    // Scoring
    if (ball.x < 0) {
      score2 += 1;
      updateScoreboard();
      let w = checkWin();
      if (w) {
        triggerWin(w);
      } else {
        serveBall();
      }
    } else if (ball.x > WIDTH) {
      score1 += 1;
      updateScoreboard();
      let w = checkWin();
      if (w) {
        triggerWin(w);
      } else {
        serveBall();
      }
    }
  }

  function triggerWin(w) {
    gameOver = true;
    winner = w;
    ball.vx = 0;
    ball.vy = 0;
    playAgainBtn.style.display = 'inline-block';
  }

  function drawNet() {
    ctx.save();
    ctx.setLineDash([12, 8]);
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = NET_WIDTH;
    ctx.beginPath();
    ctx.moveTo(NET_X, 0);
    ctx.lineTo(NET_X, HEIGHT);
    ctx.stroke();
    ctx.restore();
  }

  function drawPaddle(paddle) {
    ctx.save();
    ctx.fillStyle = '#e94560';
    ctx.shadowColor = '#e94560';
    ctx.shadowBlur = 8;
    ctx.beginPath();
    ctx.roundRect(paddle.x, paddle.y, PADDLE_WIDTH, PADDLE_HEIGHT, 3);
    ctx.fill();
    ctx.restore();
  }

  function drawBall() {
    ctx.save();
    ctx.fillStyle = '#f5f5f5';
    ctx.shadowColor = '#ffffff';
    ctx.shadowBlur = 12;
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, BALL_RADIUS, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawWinScreen() {
    ctx.save();
    ctx.fillStyle = 'rgba(0, 0, 0, 0.55)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#ffd700';
    ctx.font = 'bold 56px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.shadowColor = '#ffd700';
    ctx.shadowBlur = 20;
    ctx.fillText('Player ' + winner + ' Wins!', WIDTH / 2, HEIGHT / 2);
    ctx.restore();
  }

  function draw() {
    ctx.clearRect(0, 0, WIDTH, HEIGHT);

    // Court background lines
    ctx.save();
    ctx.strokeStyle = 'rgba(255,255,255,0.05)';
    ctx.lineWidth = 1;
    ctx.strokeRect(2, 2, WIDTH - 4, HEIGHT - 4);
    ctx.restore();

    drawNet();
    drawPaddle(p1);
    drawPaddle(p2);
    drawBall();

    if (gameOver) {
      drawWinScreen();
    }
  }

  function gameLoop() {
    updatePaddles();
    updateBall();
    draw();
    animationId = requestAnimationFrame(gameLoop);
  }

  playAgainBtn.addEventListener('click', function() {
    if (animationId) {
      cancelAnimationFrame(animationId);
      animationId = null;
    }
    resetGame();
  });

  // Start
  resetGame();
})();
</script>
</body>
</html>
"""


@app.route('/')
def index():
    return Response(HTML_CONTENT, mimetype='text/html')


@app.route('/health')
def health():
    return Response('ok', mimetype='text/plain')


def create_app():
    return app


def main():
    port = 5000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Invalid port: {sys.argv[1]}", file=sys.stderr)
            sys.exit(1)
    host = '0.0.0.0'
    if len(sys.argv) > 2:
        host = sys.argv[2]
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    main()
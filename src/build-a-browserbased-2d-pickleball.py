# bloom-deps: flask==3.*

import os
import sys
from flask import Flask, send_from_directory
import tempfile

app = Flask(__name__)

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pickleball</title>
<style>
  body {
    margin: 0;
    background: #1a1a2e;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    font-family: Arial, sans-serif;
  }
  canvas {
    display: block;
    border: 2px solid #444;
  }
</style>
</head>
<body>
<canvas id="gameCanvas" width="800" height="500"></canvas>
<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const WIDTH = 800;
const HEIGHT = 500;
const PADDLE_WIDTH = 10;
const PADDLE_HEIGHT = 60;
const BALL_RADIUS = 6;
const INITIAL_BALL_SPEED = 4;
const SERVE_SPEED = 4;
const SPEED_INCREMENT = 0.5;
const WINNING_SCORE = 11;

const COURT_MARGIN_TOP = 40;
const COURT_MARGIN_BOTTOM = 10;
const COURT_LEFT = 50;
const COURT_RIGHT = 750;
const COURT_TOP = COURT_MARGIN_TOP;
const COURT_BOTTOM = HEIGHT - COURT_MARGIN_BOTTOM;
const COURT_WIDTH = COURT_RIGHT - COURT_LEFT;
const COURT_HEIGHT = COURT_BOTTOM - COURT_TOP;
const COURT_CENTER_X = (COURT_LEFT + COURT_RIGHT) / 2;
const COURT_CENTER_Y = (COURT_TOP + COURT_BOTTOM) / 2;

const KITCHEN_DEPTH = COURT_WIDTH * 0.154;

let keys = {};
let gameState = {
  p1Score: 0,
  p2Score: 0,
  gameOver: false,
  winner: 0
};

let p1 = {
  x: COURT_LEFT + 15,
  y: COURT_CENTER_Y - PADDLE_HEIGHT / 2,
  score: 0
};

let p2 = {
  x: COURT_RIGHT - 15 - PADDLE_WIDTH,
  y: COURT_CENTER_Y - PADDLE_HEIGHT / 2,
  score: 0
};

let ball = {
  x: COURT_CENTER_X,
  y: COURT_CENTER_Y,
  vx: 0,
  vy: 0,
  speed: SERVE_SPEED
};

function resetBall(direction) {
  ball.x = COURT_CENTER_X;
  ball.y = COURT_CENTER_Y;
  ball.speed = SERVE_SPEED;
  let angle = (Math.random() * Math.PI / 3) - Math.PI / 6;
  let dir = direction || (Math.random() < 0.5 ? 1 : -1);
  ball.vx = dir * ball.speed * Math.cos(angle);
  ball.vy = ball.speed * Math.sin(angle);
}

function resetGame() {
  p1.score = 0;
  p2.score = 0;
  p1.y = COURT_CENTER_Y - PADDLE_HEIGHT / 2;
  p2.y = COURT_CENTER_Y - PADDLE_HEIGHT / 2;
  gameState.gameOver = false;
  gameState.winner = 0;
  resetBall(1);
}

function checkWin() {
  if (p1.score >= WINNING_SCORE && p1.score - p2.score >= 2) {
    gameState.gameOver = true;
    gameState.winner = 1;
  } else if (p2.score >= WINNING_SCORE && p2.score - p1.score >= 2) {
    gameState.gameOver = true;
    gameState.winner = 2;
  }
}

function update() {
  if (gameState.gameOver) return;

  const PADDLE_SPEED = 5;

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

  p1.y = Math.max(COURT_TOP, Math.min(COURT_BOTTOM - PADDLE_HEIGHT, p1.y));
  p2.y = Math.max(COURT_TOP, Math.min(COURT_BOTTOM - PADDLE_HEIGHT, p2.y));

  ball.x += ball.vx;
  ball.y += ball.vy;

  if (ball.y - BALL_RADIUS <= COURT_TOP) {
    ball.y = COURT_TOP + BALL_RADIUS;
    ball.vy = Math.abs(ball.vy);
  }
  if (ball.y + BALL_RADIUS >= COURT_BOTTOM) {
    ball.y = COURT_BOTTOM - BALL_RADIUS;
    ball.vy = -Math.abs(ball.vy);
  }

  if (
    ball.vx < 0 &&
    ball.x - BALL_RADIUS <= p1.x + PADDLE_WIDTH &&
    ball.x - BALL_RADIUS >= p1.x &&
    ball.y >= p1.y &&
    ball.y <= p1.y + PADDLE_HEIGHT
  ) {
    ball.speed += SPEED_INCREMENT;
    let hitPos = (ball.y - (p1.y + PADDLE_HEIGHT / 2)) / (PADDLE_HEIGHT / 2);
    let bounceAngle = hitPos * (Math.PI / 3);
    ball.vx = ball.speed * Math.cos(bounceAngle);
    ball.vy = ball.speed * Math.sin(bounceAngle);
    ball.x = p1.x + PADDLE_WIDTH + BALL_RADIUS;
  }

  if (
    ball.vx > 0 &&
    ball.x + BALL_RADIUS >= p2.x &&
    ball.x + BALL_RADIUS <= p2.x + PADDLE_WIDTH &&
    ball.y >= p2.y &&
    ball.y <= p2.y + PADDLE_HEIGHT
  ) {
    ball.speed += SPEED_INCREMENT;
    let hitPos = (ball.y - (p2.y + PADDLE_HEIGHT / 2)) / (PADDLE_HEIGHT / 2);
    let bounceAngle = hitPos * (Math.PI / 3);
    ball.vx = -ball.speed * Math.cos(bounceAngle);
    ball.vy = ball.speed * Math.sin(bounceAngle);
    ball.x = p2.x - BALL_RADIUS;
  }

  if (ball.x - BALL_RADIUS < COURT_LEFT) {
    p2.score += 1;
    checkWin();
    if (!gameState.gameOver) resetBall(1);
    return;
  }
  if (ball.x + BALL_RADIUS > COURT_RIGHT) {
    p1.score += 1;
    checkWin();
    if (!gameState.gameOver) resetBall(-1);
    return;
  }
}

function drawCourt() {
  ctx.fillStyle = '#2d5a1b';
  ctx.fillRect(COURT_LEFT, COURT_TOP, COURT_WIDTH, COURT_HEIGHT);

  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 2;
  ctx.strokeRect(COURT_LEFT, COURT_TOP, COURT_WIDTH, COURT_HEIGHT);

  ctx.beginPath();
  ctx.moveTo(COURT_CENTER_X, COURT_TOP);
  ctx.lineTo(COURT_CENTER_X, COURT_BOTTOM);
  ctx.stroke();

  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 2;

  let k1x = COURT_LEFT + KITCHEN_DEPTH;
  ctx.beginPath();
  ctx.moveTo(k1x, COURT_TOP);
  ctx.lineTo(k1x, COURT_BOTTOM);
  ctx.stroke();

  let k2x = COURT_RIGHT - KITCHEN_DEPTH;
  ctx.beginPath();
  ctx.moveTo(k2x, COURT_TOP);
  ctx.lineTo(k2x, COURT_BOTTOM);
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(COURT_LEFT, COURT_CENTER_Y);
  ctx.lineTo(k1x, COURT_CENTER_Y);
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(k2x, COURT_CENTER_Y);
  ctx.lineTo(COURT_RIGHT, COURT_CENTER_Y);
  ctx.stroke();
}

function drawPaddle(player, color) {
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.roundRect(player.x, player.y, PADDLE_WIDTH, PADDLE_HEIGHT, 3);
  ctx.fill();
}

function drawBall() {
  ctx.fillStyle = '#f5e642';
  ctx.beginPath();
  ctx.arc(ball.x, ball.y, BALL_RADIUS, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#c8b800';
  ctx.lineWidth = 1;
  ctx.stroke();
}

function drawScore() {
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 22px Arial';
  ctx.textAlign = 'center';

  ctx.fillText('Player 1: ' + p1.score, COURT_CENTER_X - 150, 28);
  ctx.fillText('Player 2: ' + p2.score, COURT_CENTER_X + 150, 28);

  ctx.fillStyle = '#aaaaaa';
  ctx.font = '13px Arial';
  ctx.fillText('W/S', COURT_CENTER_X - 150, 15);
  ctx.fillText('↑/↓', COURT_CENTER_X + 150, 15);
}

let playAgainBtn = {
  x: WIDTH / 2 - 70,
  y: HEIGHT / 2 + 40,
  width: 140,
  height: 44
};

function drawOverlay() {
  if (!gameState.gameOver) return;

  ctx.fillStyle = 'rgba(0, 0, 0, 0.65)';
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  ctx.fillStyle = '#ffd700';
  ctx.font = 'bold 40px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('Player ' + gameState.winner + ' wins!', WIDTH / 2, HEIGHT / 2 - 20);

  ctx.fillStyle = '#4caf50';
  ctx.beginPath();
  ctx.roundRect(playAgainBtn.x, playAgainBtn.y, playAgainBtn.width, playAgainBtn.height, 8);
  ctx.fill();

  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 20px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('Play Again', WIDTH / 2, playAgainBtn.y + 29);
}

function draw() {
  ctx.fillStyle = '#111111';
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  drawCourt();
  drawPaddle(p1, '#4fc3f7');
  drawPaddle(p2, '#ef9a9a');
  drawBall();
  drawScore();
  drawOverlay();
}

function gameLoop() {
  update();
  draw();
  requestAnimationFrame(gameLoop);
}

document.addEventListener('keydown', function(e) {
  keys[e.key] = true;
  if (['ArrowUp', 'ArrowDown', ' '].includes(e.key)) {
    e.preventDefault();
  }
});

document.addEventListener('keyup', function(e) {
  keys[e.key] = false;
});

canvas.addEventListener('click', function(e) {
  if (!gameState.gameOver) return;
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  if (
    mx >= playAgainBtn.x &&
    mx <= playAgainBtn.x + playAgainBtn.width &&
    my >= playAgainBtn.y &&
    my <= playAgainBtn.y + playAgainBtn.height
  ) {
    resetGame();
  }
});

resetBall(1);
gameLoop();
</script>
</body>
</html>
"""

STATIC_DIR = None

def create_app(static_dir=None):
    global STATIC_DIR
    if static_dir is not None:
        STATIC_DIR = static_dir
    else:
        STATIC_DIR = tempfile.mkdtemp()

    html_path = os.path.join(STATIC_DIR, 'index.html')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(HTML_CONTENT)

    return app


@app.route('/')
def index():
    global STATIC_DIR
    if STATIC_DIR is None:
        STATIC_DIR = tempfile.mkdtemp()
        html_path = os.path.join(STATIC_DIR, 'index.html')
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(HTML_CONTENT)
    return send_from_directory(STATIC_DIR, 'index.html')


@app.route('/game')
def game():
    return index()


@app.route('/health')
def health():
    return {'status': 'ok', 'game': 'pickleball'}


def get_html_content():
    return HTML_CONTENT


def save_html(path):
    path = str(path)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(HTML_CONTENT)
    return path


if __name__ == '__main__':
    port = 5000
    host = '127.0.0.1'

    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == '--port' and i + 1 < len(args):
            port = int(args[i + 1])
        elif arg == '--host' and i + 1 < len(args):
            host = args[i + 1]
        elif arg == '--save' and i + 1 < len(args):
            out_path = args[i + 1]
            save_html(out_path)
            print(f'Saved pickleball game to {out_path}')
            sys.exit(0)

    static_dir = tempfile.mkdtemp()
    create_app(static_dir)
    print(f'Pickleball game running at http://{host}:{port}/')
    print(f'Static files in: {static_dir}')
    try:
        app.run(host=host, port=port, debug=False)
    except KeyboardInterrupt:
        print('\nShutting down.')
        sys.exit(0)
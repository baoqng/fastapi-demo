# bloom-deps: pytest==7.*

import os
import sys

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Pickleball</title>
<style>
  body { background: #1a1a2e; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; margin: 0; font-family: Arial, sans-serif; }
  canvas { border: 2px solid #e94560; display: block; }
</style>
</head>
<body>
<canvas id="gameCanvas" width="800" height="600"></canvas>
<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const WIDTH = 800;
const HEIGHT = 600;
const PADDLE_W = 80;
const PADDLE_H = 12;
const BALL_RADIUS = 8;
const PLAYER_SPEED = 6;
const CPU_SPEED = 4;
const BALL_SPEED = 5;
const NET_Y = HEIGHT / 2;
const KITCHEN_H = 80;
const PLAYER_KITCHEN_TOP = NET_Y + 1;
const PLAYER_KITCHEN_BOTTOM = NET_Y + KITCHEN_H;
const CPU_KITCHEN_TOP = NET_Y - KITCHEN_H;
const CPU_KITCHEN_BOTTOM = NET_Y - 1;
const PLAYER_PADDLE_Y = HEIGHT - 40;
const CPU_PADDLE_Y = 40;
const WIN_SCORE = 11;

let keys = {};
let gameState = {};

function initState() {
  gameState = {
    playerX: WIDTH / 2 - PADDLE_W / 2,
    cpuX: WIDTH / 2 - PADDLE_W / 2,
    ball: { x: WIDTH / 2, y: HEIGHT / 2, vx: 0, vy: 0, active: false },
    playerScore: 0,
    cpuScore: 0,
    serving: 'player',
    gameOver: false,
    winner: '',
    kitchenBounced: false,
    kitchenViolation: false,
    lastHitter: null,
    served: false,
  };
  resetBall();
}

function resetBall() {
  const s = gameState;
  s.ball.active = false;
  s.kitchenBounced = false;
  s.kitchenViolation = false;
  s.lastHitter = null;
  s.served = false;
  if (s.serving === 'player') {
    s.ball.x = s.playerX + PADDLE_W / 2;
    s.ball.y = PLAYER_PADDLE_Y - BALL_RADIUS - 2;
    s.ball.vx = 0;
    s.ball.vy = 0;
  } else {
    s.ball.x = s.cpuX + PADDLE_W / 2;
    s.ball.y = CPU_PADDLE_Y + PADDLE_H + BALL_RADIUS + 2;
    s.ball.vx = 0;
    s.ball.vy = 0;
  }
}

function serve() {
  const s = gameState;
  if (s.ball.active || s.gameOver) return;
  if (s.serving === 'player') {
    s.ball.vx = (Math.random() - 0.5) * 2;
    s.ball.vy = -BALL_SPEED;
    s.lastHitter = 'player';
  } else {
    s.ball.vx = (Math.random() - 0.5) * 2;
    s.ball.vy = BALL_SPEED;
    s.lastHitter = 'cpu';
  }
  s.ball.active = true;
  s.served = true;
  normalizeSpeed();
}

function normalizeSpeed() {
  const b = gameState.ball;
  const speed = Math.sqrt(b.vx * b.vx + b.vy * b.vy);
  if (speed === 0) return;
  b.vx = (b.vx / speed) * BALL_SPEED;
  b.vy = (b.vy / speed) * BALL_SPEED;
}

function checkKitchen(x, y) {
  return (y >= PLAYER_KITCHEN_TOP && y <= PLAYER_KITCHEN_BOTTOM) ||
         (y >= CPU_KITCHEN_TOP && y <= CPU_KITCHEN_BOTTOM);
}

function awardPoint(scorer) {
  const s = gameState;
  if (scorer === 'player') {
    s.playerScore++;
  } else {
    s.cpuScore++;
  }
  checkWin();
  if (!s.gameOver) {
    s.serving = scorer;
    resetBall();
  }
}

function checkWin() {
  const s = gameState;
  if ((s.playerScore >= WIN_SCORE || s.cpuScore >= WIN_SCORE) &&
      Math.abs(s.playerScore - s.cpuScore) >= 2) {
    s.gameOver = true;
    s.winner = s.playerScore > s.cpuScore ? 'Player' : 'CPU';
  }
}

function update() {
  if (gameState.gameOver) return;
  const s = gameState;

  // Player movement
  if (keys['ArrowLeft'] || keys['a'] || keys['A']) {
    s.playerX = Math.max(0, s.playerX - PLAYER_SPEED);
  }
  if (keys['ArrowRight'] || keys['d'] || keys['D']) {
    s.playerX = Math.min(WIDTH - PADDLE_W, s.playerX + PLAYER_SPEED);
  }

  // CPU AI
  if (s.ball.active) {
    const cpuCenter = s.cpuX + PADDLE_W / 2;
    if (cpuCenter < s.ball.x - 2) {
      s.cpuX = Math.min(WIDTH - PADDLE_W, s.cpuX + CPU_SPEED);
    } else if (cpuCenter > s.ball.x + 2) {
      s.cpuX = Math.max(0, s.cpuX - CPU_SPEED);
    }
  }

  if (!s.ball.active) {
    // Keep ball on serving paddle
    if (s.serving === 'player') {
      s.ball.x = s.playerX + PADDLE_W / 2;
      s.ball.y = PLAYER_PADDLE_Y - BALL_RADIUS - 2;
    } else {
      s.ball.x = s.cpuX + PADDLE_W / 2;
      s.ball.y = CPU_PADDLE_Y + PADDLE_H + BALL_RADIUS + 2;
    }
    return;
  }

  const b = s.ball;

  // Move ball
  b.x += b.vx;
  b.y += b.vy;

  // Wall reflection left/right
  if (b.x - BALL_RADIUS < 0) {
    b.x = BALL_RADIUS;
    b.vx = Math.abs(b.vx);
  }
  if (b.x + BALL_RADIUS > WIDTH) {
    b.x = WIDTH - BALL_RADIUS;
    b.vx = -Math.abs(b.vx);
  }

  // Check kitchen bounce
  if (checkKitchen(b.x, b.y)) {
    s.kitchenBounced = true;
  }

  // Player paddle collision (ball moving down)
  if (b.vy > 0 &&
      b.y + BALL_RADIUS >= PLAYER_PADDLE_Y &&
      b.y - BALL_RADIUS <= PLAYER_PADDLE_Y + PADDLE_H &&
      b.x >= s.playerX - BALL_RADIUS &&
      b.x <= s.playerX + PADDLE_W + BALL_RADIUS) {

    // Kitchen rule: serving cpu, ball must bounce in kitchen first
    if (s.lastHitter === 'cpu' && !s.kitchenBounced) {
      // Violation: cpu gets the point
      awardPoint('cpu');
      return;
    }

    b.y = PLAYER_PADDLE_Y - BALL_RADIUS;
    const offset = (b.x - (s.playerX + PADDLE_W / 2)) / (PADDLE_W / 2);
    b.vx = offset * BALL_SPEED * 0.8;
    b.vy = -Math.abs(b.vy);
    s.lastHitter = 'player';
    s.kitchenBounced = false;
    normalizeSpeed();
  }

  // CPU paddle collision (ball moving up)
  if (b.vy < 0 &&
      b.y - BALL_RADIUS <= CPU_PADDLE_Y + PADDLE_H &&
      b.y + BALL_RADIUS >= CPU_PADDLE_Y &&
      b.x >= s.cpuX - BALL_RADIUS &&
      b.x <= s.cpuX + PADDLE_W + BALL_RADIUS) {

    // Kitchen rule: serving player, ball must bounce in kitchen first
    if (s.lastHitter === 'player' && !s.kitchenBounced) {
      // Violation: player gets the point
      awardPoint('player');
      return;
    }

    b.y = CPU_PADDLE_Y + PADDLE_H + BALL_RADIUS;
    const offset = (b.x - (s.cpuX + PADDLE_W / 2)) / (PADDLE_W / 2);
    b.vx = offset * BALL_SPEED * 0.8;
    b.vy = Math.abs(b.vy);
    s.lastHitter = 'cpu';
    s.kitchenBounced = false;
    normalizeSpeed();
  }

  // Ball exits bottom (player misses)
  if (b.y - BALL_RADIUS > HEIGHT) {
    awardPoint('cpu');
    return;
  }

  // Ball exits top (cpu misses)
  if (b.y + BALL_RADIUS < 0) {
    awardPoint('player');
    return;
  }
}

function draw() {
  // Background
  ctx.fillStyle = '#2d5a27';
  ctx.fillRect(0, 0, WIDTH, HEIGHT);

  // Court outline
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 2;
  ctx.strokeRect(0, 0, WIDTH, HEIGHT);

  // Net
  ctx.fillStyle = '#cccccc';
  ctx.fillRect(0, NET_Y - 3, WIDTH, 6);

  // Kitchen zones
  ctx.strokeStyle = 'rgba(255,255,255,0.5)';
  ctx.lineWidth = 1;
  // Player kitchen (below net)
  ctx.strokeRect(0, PLAYER_KITCHEN_TOP, WIDTH, KITCHEN_H);
  // CPU kitchen (above net)
  ctx.strokeRect(0, CPU_KITCHEN_TOP, WIDTH, KITCHEN_H);

  // Kitchen labels
  ctx.fillStyle = 'rgba(255,255,255,0.3)';
  ctx.font = '14px Arial';
  ctx.textAlign = 'center';
  ctx.fillText('Kitchen', WIDTH / 2, PLAYER_KITCHEN_TOP + KITCHEN_H / 2);
  ctx.fillText('Kitchen', WIDTH / 2, CPU_KITCHEN_TOP + KITCHEN_H / 2);

  // Center line (vertical)
  ctx.setLineDash([5, 10]);
  ctx.strokeStyle = 'rgba(255,255,255,0.3)';
  ctx.beginPath();
  ctx.moveTo(WIDTH / 2, 0);
  ctx.lineTo(WIDTH / 2, HEIGHT);
  ctx.stroke();
  ctx.setLineDash([]);

  const s = gameState;

  // Player paddle
  ctx.fillStyle = '#e94560';
  ctx.fillRect(s.playerX, PLAYER_PADDLE_Y, PADDLE_W, PADDLE_H);

  // CPU paddle
  ctx.fillStyle = '#0f3460';
  ctx.fillRect(s.cpuX, CPU_PADDLE_Y, PADDLE_W, PADDLE_H);

  // Ball
  ctx.beginPath();
  ctx.arc(s.ball.x, s.ball.y, BALL_RADIUS, 0, Math.PI * 2);
  ctx.fillStyle = '#f5f5f5';
  ctx.fill();
  ctx.strokeStyle = '#aaaaaa';
  ctx.lineWidth = 1;
  ctx.stroke();

  // Score
  ctx.fillStyle = '#ffffff';
  ctx.font = 'bold 24px Arial';
  ctx.textAlign = 'center';
  ctx.fillText(`${s.playerScore} - ${s.cpuScore}`, WIDTH / 2, 30);

  // Labels
  ctx.font = '14px Arial';
  ctx.fillStyle = '#e94560';
  ctx.fillText('Player', WIDTH / 2, HEIGHT - 15);
  ctx.fillStyle = '#6699cc';
  ctx.fillText('CPU', WIDTH / 2, 20);

  // Serve prompt
  if (!s.ball.active && !s.gameOver) {
    ctx.fillStyle = 'rgba(255,255,255,0.8)';
    ctx.font = '18px Arial';
    ctx.fillText('Press SPACE to serve', WIDTH / 2, HEIGHT / 2);
  }

  // Game over overlay
  if (s.gameOver) {
    ctx.fillStyle = 'rgba(0,0,0,0.7)';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 48px Arial';
    ctx.textAlign = 'center';
    ctx.fillText(`${s.winner} Wins!`, WIDTH / 2, HEIGHT / 2 - 60);

    ctx.font = '28px Arial';
    ctx.fillText(`${s.playerScore} - ${s.cpuScore}`, WIDTH / 2, HEIGHT / 2 - 10);

    // Play Again button
    const btnW = 180;
    const btnH = 50;
    const btnX = WIDTH / 2 - btnW / 2;
    const btnY = HEIGHT / 2 + 30;
    ctx.fillStyle = '#e94560';
    ctx.fillRect(btnX, btnY, btnW, btnH);
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 22px Arial';
    ctx.fillText('Play Again', WIDTH / 2, btnY + 33);

    gameState._btnBounds = { x: btnX, y: btnY, w: btnW, h: btnH };
  }
}

function gameLoop() {
  update();
  draw();
  requestAnimationFrame(gameLoop);
}

document.addEventListener('keydown', (e) => {
  keys[e.key] = true;
  if (e.key === ' ' || e.key === 'Space') {
    e.preventDefault();
    serve();
  }
  if (['ArrowLeft', 'ArrowRight'].includes(e.key)) {
    e.preventDefault();
  }
});

document.addEventListener('keyup', (e) => {
  keys[e.key] = false;
});

canvas.addEventListener('click', (e) => {
  if (!gameState.gameOver || !gameState._btnBounds) return;
  const rect = canvas.getBoundingClientRect();
  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;
  const b = gameState._btnBounds;
  if (mx >= b.x && mx <= b.x + b.w && my >= b.y && my <= b.y + b.h) {
    initState();
  }
});

initState();
gameLoop();
</script>
</body>
</html>
"""


def get_html_content() -> str:
    """Return the complete HTML game content."""
    return HTML_CONTENT


def write_game_file(path: str) -> None:
    """Write the pickleball game HTML to the specified path."""
    with open(str(path), 'w', encoding='utf-8') as f:
        f.write(HTML_CONTENT)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    output_path = 'pickleball.html'
    if argv:
        output_path = argv[0]

    write_game_file(output_path)
    print(f'Game written to: {output_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
# bloom-deps: pytest==7.*

import sys
import os

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Pickleball</title>
<style>
  body {
    margin: 0;
    background: #222;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
  }
  canvas {
    display: block;
    background: black;
  }
</style>
</head>
<body>
<canvas id="gameCanvas" width="800" height="600"></canvas>
<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

const CANVAS_W = 800;
const CANVAS_H = 600;
const PADDLE_W = 10;
const PADDLE_H = 80;
const BALL_SIZE = 10;
const PADDLE_SPEED = 5;
const BALL_START_VX = 4;
const BALL_START_VY = 3;
const SPEED_INCREASE = 0.3;
const WIN_SCORE = 11;

let score1 = 0;
let score2 = 0;
let gameOver = false;
let winner = 0;
let animFrameId = null;

let paddle1 = { x: 20, y: (CANVAS_H - PADDLE_H) / 2 };
let paddle2 = { x: 780 - PADDLE_W, y: (CANVAS_H - PADDLE_H) / 2 };

let ball = {};
let keys = {};

function resetBall(serveToPlayer) {
  ball.x = 395;
  ball.y = 295;
  let vx = BALL_START_VX;
  // serve toward player who conceded (lost the point)
  // serveToPlayer=1 means P1 conceded, serve toward P1 (left), so vx negative
  // serveToPlayer=2 means P2 conceded, serve toward P2 (right), so vx positive
  ball.vx = (serveToPlayer === 1) ? -vx : vx;
  ball.vy = (Math.random() < 0.5) ? BALL_START_VY : -BALL_START_VY;
}

function resetGame() {
  score1 = 0;
  score2 = 0;
  gameOver = false;
  winner = 0;
  paddle1.y = (CANVAS_H - PADDLE_H) / 2;
  paddle2.y = (CANVAS_H - PADDLE_H) / 2;
  resetBall(Math.random() < 0.5 ? 1 : 2);
}

function drawDashedCenterLine() {
  ctx.save();
  ctx.strokeStyle = 'white';
  ctx.lineWidth = 2;
  ctx.setLineDash([10, 10]);
  ctx.beginPath();
  ctx.moveTo(CANVAS_W / 2, 0);
  ctx.lineTo(CANVAS_W / 2, CANVAS_H);
  ctx.stroke();
  ctx.restore();
}

function drawScores() {
  ctx.save();
  ctx.fillStyle = 'white';
  ctx.font = '24px monospace';
  ctx.textAlign = 'left';
  ctx.fillText('P1: ' + score1, 20, 30);
  ctx.textAlign = 'right';
  ctx.fillText('P2: ' + score2, CANVAS_W - 20, 30);
  ctx.restore();
}

function drawPaddles() {
  ctx.fillStyle = 'white';
  ctx.fillRect(paddle1.x, paddle1.y, PADDLE_W, PADDLE_H);
  ctx.fillRect(paddle2.x, paddle2.y, PADDLE_W, PADDLE_H);
}

function drawBall() {
  ctx.fillStyle = 'white';
  ctx.fillRect(ball.x, ball.y, BALL_SIZE, BALL_SIZE);
}

function drawWinScreen() {
  ctx.save();
  ctx.fillStyle = 'white';
  ctx.font = '48px monospace';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('Player ' + winner + ' Wins!', CANVAS_W / 2, CANVAS_H / 2 - 30);
  ctx.font = '24px monospace';
  ctx.fillText('Press Enter to restart', CANVAS_W / 2, CANVAS_H / 2 + 30);
  ctx.restore();
}

function updatePaddles() {
  if (keys['w'] || keys['W']) {
    paddle1.y -= PADDLE_SPEED;
  }
  if (keys['s'] || keys['S']) {
    paddle1.y += PADDLE_SPEED;
  }
  if (keys['ArrowUp']) {
    paddle2.y -= PADDLE_SPEED;
  }
  if (keys['ArrowDown']) {
    paddle2.y += PADDLE_SPEED;
  }
  // Clamp paddles
  paddle1.y = Math.max(0, Math.min(CANVAS_H - PADDLE_H, paddle1.y));
  paddle2.y = Math.max(0, Math.min(CANVAS_H - PADDLE_H, paddle2.y));
}

function updateBall() {
  ball.x += ball.vx;
  ball.y += ball.vy;

  // Top wall bounce
  if (ball.y <= 0) {
    ball.y = 0;
    ball.vy = -ball.vy;
  }
  // Bottom wall bounce
  if (ball.y + BALL_SIZE >= CANVAS_H) {
    ball.y = CANVAS_H - BALL_SIZE;
    ball.vy = -ball.vy;
  }

  // Collision with paddle1 (left paddle)
  // Paddle1: x=20, width=10, so right edge at 30
  // Ball left edge must be >= paddle1.x and <= paddle1.x + PADDLE_W
  // Ball must overlap vertically with paddle
  if (ball.vx < 0 &&
      ball.x <= paddle1.x + PADDLE_W &&
      ball.x + BALL_SIZE >= paddle1.x &&
      ball.y + BALL_SIZE >= paddle1.y &&
      ball.y <= paddle1.y + PADDLE_H) {
    ball.vx = -(ball.vx) + (ball.vx < 0 ? -SPEED_INCREASE : SPEED_INCREASE);
    // Negate and increase magnitude
    ball.vx = Math.abs(ball.vx) + SPEED_INCREASE;
    ball.x = paddle1.x + PADDLE_W; // push ball out
  }

  // Collision with paddle2 (right paddle)
  // Paddle2: x=770, width=10, so left edge at 770
  if (ball.vx > 0 &&
      ball.x + BALL_SIZE >= paddle2.x &&
      ball.x <= paddle2.x + PADDLE_W &&
      ball.y + BALL_SIZE >= paddle2.y &&
      ball.y <= paddle2.y + PADDLE_H) {
    ball.vx = -(Math.abs(ball.vx) + SPEED_INCREASE);
    ball.x = paddle2.x - BALL_SIZE; // push ball out
  }

  // Scoring
  if (ball.x < 0) {
    // Ball exited left: Player 2 scores
    score2++;
    if (score2 >= WIN_SCORE) {
      gameOver = true;
      winner = 2;
    } else {
      resetBall(1); // serve toward P1 (who conceded)
    }
  } else if (ball.x + BALL_SIZE > CANVAS_W) {
    // Ball exited right: Player 1 scores
    score1++;
    if (score1 >= WIN_SCORE) {
      gameOver = true;
      winner = 1;
    } else {
      resetBall(2); // serve toward P2 (who conceded)
    }
  }
}

function gameLoop() {
  ctx.clearRect(0, 0, CANVAS_W, CANVAS_H);

  drawDashedCenterLine();
  drawScores();
  drawPaddles();
  drawBall();

  if (!gameOver) {
    updatePaddles();
    updateBall();
    animFrameId = requestAnimationFrame(gameLoop);
  } else {
    drawWinScreen();
  }
}

document.addEventListener('keydown', function(e) {
  keys[e.key] = true;
  if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
    e.preventDefault();
  }
  if (e.key === 'Enter' && gameOver) {
    resetGame();
    animFrameId = requestAnimationFrame(gameLoop);
  }
});

document.addEventListener('keyup', function(e) {
  keys[e.key] = false;
});

// Start game
resetGame();
animFrameId = requestAnimationFrame(gameLoop);
</script>
</body>
</html>
"""


def get_html_content():
    return HTML_CONTENT


def write_html_file(path):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(HTML_CONTENT)
    return path


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    output_path = 'pickleball.html'
    if argv:
        output_path = argv[0]

    write_html_file(output_path)
    print(f'Game written to: {output_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
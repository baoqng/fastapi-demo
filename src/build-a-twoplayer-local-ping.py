# bloom-deps: flask==3.*

import sys
import os
from flask import Flask, Response

app = Flask(__name__)

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Ping Pong</title>
<style>
  body {
    margin: 0;
    background: #000;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    overflow: hidden;
  }
  canvas {
    display: block;
    background: #000;
  }
</style>
</head>
<body>
<canvas id="gameCanvas" width="800" height="600"></canvas>
<script>
(function() {
  const canvas = document.getElementById('gameCanvas');
  const ctx = canvas.getContext('2d');

  const WIDTH = 800;
  const HEIGHT = 600;

  const PADDLE_WIDTH = 10;
  const PADDLE_HEIGHT = 80;
  const PADDLE_SPEED = 5;

  const BALL_SIZE = 10;
  const BALL_INITIAL_SPEED = 4;
  const BALL_MAX_SPEED = 12;
  const BALL_SPEED_INCREASE = 1.1;

  const WINNING_SCORE = 7;

  let scores = [0, 0];
  let gameOver = false;
  let winner = 0;

  let leftPaddle = {
    x: 20,
    y: HEIGHT / 2 - PADDLE_HEIGHT / 2,
    width: PADDLE_WIDTH,
    height: PADDLE_HEIGHT
  };

  let rightPaddle = {
    x: WIDTH - 20 - PADDLE_WIDTH,
    y: HEIGHT / 2 - PADDLE_HEIGHT / 2,
    width: PADDLE_WIDTH,
    height: PADDLE_HEIGHT
  };

  function resetBall() {
    let angle = Math.PI / 4;
    let dirX = Math.random() < 0.5 ? 1 : -1;
    let dirY = Math.random() < 0.5 ? 1 : -1;
    ball.x = WIDTH / 2 - BALL_SIZE / 2;
    ball.y = HEIGHT / 2 - BALL_SIZE / 2;
    ball.speed = BALL_INITIAL_SPEED;
    ball.vx = dirX * ball.speed * Math.cos(angle);
    ball.vy = dirY * ball.speed * Math.sin(angle);
  }

  let ball = {
    x: 0,
    y: 0,
    width: BALL_SIZE,
    height: BALL_SIZE,
    speed: BALL_INITIAL_SPEED,
    vx: 0,
    vy: 0
  };

  resetBall();

  let keys = {};

  document.addEventListener('keydown', function(e) {
    keys[e.key] = true;
    if (['ArrowUp', 'ArrowDown', ' '].indexOf(e.key) !== -1) {
      e.preventDefault();
    }
  });

  document.addEventListener('keyup', function(e) {
    keys[e.key] = false;
  });

  function updatePaddles() {
    if (keys['w'] || keys['W']) {
      leftPaddle.y -= PADDLE_SPEED;
    }
    if (keys['s'] || keys['S']) {
      leftPaddle.y += PADDLE_SPEED;
    }
    if (keys['ArrowUp']) {
      rightPaddle.y -= PADDLE_SPEED;
    }
    if (keys['ArrowDown']) {
      rightPaddle.y += PADDLE_SPEED;
    }

    leftPaddle.y = Math.max(0, Math.min(HEIGHT - PADDLE_HEIGHT, leftPaddle.y));
    rightPaddle.y = Math.max(0, Math.min(HEIGHT - PADDLE_HEIGHT, rightPaddle.y));
  }

  function rectsOverlap(ax, ay, aw, ah, bx, by, bw, bh) {
    return ax < bx + bw && ax + aw > bx && ay < by + bh && ay + ah > by;
  }

  function updateBall() {
    ball.x += ball.vx;
    ball.y += ball.vy;

    if (ball.y <= 0) {
      ball.y = 0;
      ball.vy = Math.abs(ball.vy);
    }
    if (ball.y + ball.height >= HEIGHT) {
      ball.y = HEIGHT - ball.height;
      ball.vy = -Math.abs(ball.vy);
    }

    if (rectsOverlap(ball.x, ball.y, ball.width, ball.height,
                     leftPaddle.x, leftPaddle.y, leftPaddle.width, leftPaddle.height)) {
      ball.x = leftPaddle.x + leftPaddle.width;
      ball.vx = Math.abs(ball.vx);
      ball.speed = Math.min(ball.speed * BALL_SPEED_INCREASE, BALL_MAX_SPEED);
      let ratio = ball.speed / Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
      ball.vx *= ratio;
      ball.vy *= ratio;
    }

    if (rectsOverlap(ball.x, ball.y, ball.width, ball.height,
                     rightPaddle.x, rightPaddle.y, rightPaddle.width, rightPaddle.height)) {
      ball.x = rightPaddle.x - ball.width;
      ball.vx = -Math.abs(ball.vx);
      ball.speed = Math.min(ball.speed * BALL_SPEED_INCREASE, BALL_MAX_SPEED);
      let ratio = ball.speed / Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
      ball.vx *= ratio;
      ball.vy *= ratio;
    }

    if (ball.x + ball.width < 0) {
      scores[1] += 1;
      if (scores[1] >= WINNING_SCORE) {
        gameOver = true;
        winner = 2;
      } else {
        resetBall();
      }
    } else if (ball.x > WIDTH) {
      scores[0] += 1;
      if (scores[0] >= WINNING_SCORE) {
        gameOver = true;
        winner = 1;
      } else {
        resetBall();
      }
    }
  }

  function drawCenterLine() {
    ctx.setLineDash([10, 10]);
    ctx.strokeStyle = '#fff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(WIDTH / 2, 0);
    ctx.lineTo(WIDTH / 2, HEIGHT);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  function drawPaddle(paddle) {
    ctx.fillStyle = '#fff';
    ctx.fillRect(paddle.x, paddle.y, paddle.width, paddle.height);
  }

  function drawBall() {
    ctx.fillStyle = '#fff';
    ctx.fillRect(ball.x, ball.y, ball.width, ball.height);
  }

  function drawScores() {
    ctx.fillStyle = '#fff';
    ctx.font = '32px monospace';
    ctx.textAlign = 'center';
    ctx.fillText(scores[0], WIDTH / 4, 50);
    ctx.fillText(scores[1], 3 * WIDTH / 4, 50);
  }

  function drawWinner() {
    ctx.fillStyle = '#fff';
    ctx.font = '48px monospace';
    ctx.textAlign = 'center';
    ctx.fillText('Player ' + winner + ' Wins!', WIDTH / 2, HEIGHT / 2);
  }

  function render() {
    ctx.clearRect(0, 0, WIDTH, HEIGHT);
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, WIDTH, HEIGHT);

    drawCenterLine();
    drawPaddle(leftPaddle);
    drawPaddle(rightPaddle);
    drawBall();
    drawScores();

    if (gameOver) {
      drawWinner();
    }
  }

  function gameLoop() {
    if (!gameOver) {
      updatePaddles();
      updateBall();
    }
    render();
    requestAnimationFrame(gameLoop);
  }

  requestAnimationFrame(gameLoop);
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


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    host = '0.0.0.0'
    port = 5000
    debug = False

    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == '--host' and i + 1 < len(argv):
            host = argv[i + 1]
            i += 2
        elif arg == '--port' and i + 1 < len(argv):
            try:
                port = int(argv[i + 1])
            except ValueError:
                print(f"Invalid port: {argv[i + 1]}", file=sys.stderr)
                sys.exit(1)
            i += 2
        elif arg == '--debug':
            debug = True
            i += 1
        else:
            i += 1

    print(f"Starting ping pong server on {host}:{port}")
    print(f"Open http://localhost:{port}/ in your browser to play")
    sys.stdout.flush()

    try:
        app.run(host=host, port=port, debug=debug)
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
        sys.exit(1)

    return 0


if __name__ == '__main__':
    sys.exit(main())
# bloom-deps: pytest==7.*

import os
import textwrap

HTML_CONTENT = textwrap.dedent('''\
<!DOCTYPE html>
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
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100vh;
    font-family: Arial, sans-serif;
    overflow: hidden;
  }
  canvas {
    display: block;
    border: 3px solid #444;
  }
</style>
</head>
<body>
<canvas id="gameCanvas" width="800" height="600"></canvas>
<script>
(function() {
  "use strict";

  const canvas = document.getElementById("gameCanvas");
  const ctx = canvas.getContext("2d");

  const W = 800;
  const H = 600;

  const PADDLE_WIDTH = 12;
  const PADDLE_HEIGHT = 80;
  const BALL_RADIUS = 8;
  const PADDLE_SPEED = 300;
  const BALL_BASE_SPEED = 400;
  const SPEED_INCREASE = 1.10;
  const WIN_SCORE = 11;
  const SCORE_PAUSE_MS = 1000;

  const KITCHEN_DEPTH = 80;
  const NET_X = W / 2;
  const COURT_TOP = 40;
  const COURT_BOTTOM = H - 40;
  const COURT_HEIGHT = COURT_BOTTOM - COURT_TOP;

  const STATES = {
    IDLE: "idle",
    PLAYING: "playing",
    POINT_PAUSE: "point_pause",
    GAME_OVER: "game_over"
  };

  let state = STATES.IDLE;
  let score1 = 0;
  let score2 = 0;
  let rallyHits = 0;
  let pointPauseTimer = 0;
  let lastTimestamp = null;

  let paddle1 = {
    x: 30,
    y: H / 2 - PADDLE_HEIGHT / 2,
    w: PADDLE_WIDTH,
    h: PADDLE_HEIGHT
  };

  let paddle2 = {
    x: W - 30 - PADDLE_WIDTH,
    y: H / 2 - PADDLE_HEIGHT / 2,
    w: PADDLE_WIDTH,
    h: PADDLE_HEIGHT
  };

  let ball = {
    x: W / 2,
    y: H / 2,
    vx: 0,
    vy: 0,
    radius: BALL_RADIUS
  };

  const keys = {};

  document.addEventListener("keydown", function(e) {
    keys[e.code] = true;
    if (e.code === "Space") {
      e.preventDefault();
      onSpace();
    }
    if (["ArrowUp","ArrowDown","KeyW","KeyS"].indexOf(e.code) !== -1) {
      e.preventDefault();
    }
  });

  document.addEventListener("keyup", function(e) {
    keys[e.code] = false;
  });

  function onSpace() {
    if (state === STATES.IDLE) {
      startGame();
    } else if (state === STATES.GAME_OVER) {
      resetGame();
      startGame();
    }
  }

  function resetGame() {
    score1 = 0;
    score2 = 0;
  }

  function startGame() {
    serve();
    state = STATES.PLAYING;
  }

  function serve() {
    ball.x = W / 2;
    ball.y = H / 2;
    rallyHits = 0;

    const angle = (Math.random() * 0.8 - 0.4);
    const toPlayer2 = Math.random() < 0.5;
    const speed = BALL_BASE_SPEED;

    if (toPlayer2) {
      ball.vx = speed * Math.cos(angle);
    } else {
      ball.vx = -speed * Math.cos(angle);
    }
    ball.vy = speed * Math.sin(angle);
  }

  function clampPaddle(paddle, minX, maxX) {
    if (paddle.y < COURT_TOP) paddle.y = COURT_TOP;
    if (paddle.y + paddle.h > COURT_BOTTOM) paddle.y = COURT_BOTTOM - paddle.h;
    if (paddle.x < minX) paddle.x = minX;
    if (paddle.x > maxX) paddle.x = maxX;
  }

  function rectOverlapsBall(paddle) {
    const closestX = Math.max(paddle.x, Math.min(ball.x, paddle.x + paddle.w));
    const closestY = Math.max(paddle.y, Math.min(ball.y, paddle.y + paddle.h));
    const dx = ball.x - closestX;
    const dy = ball.y - closestY;
    return (dx * dx + dy * dy) <= (ball.radius * ball.radius);
  }

  function currentSpeed() {
    return Math.sqrt(ball.vx * ball.vx + ball.vy * ball.vy);
  }

  function checkWin() {
    if ((score1 >= WIN_SCORE || score2 >= WIN_SCORE) &&
        Math.abs(score1 - score2) >= 2) {
      return true;
    }
    return false;
  }

  function update(dt) {
    if (state === STATES.PLAYING) {
      // Move paddles
      if (keys["KeyW"]) paddle1.y -= PADDLE_SPEED * dt;
      if (keys["KeyS"]) paddle1.y += PADDLE_SPEED * dt;
      if (keys["ArrowUp"]) paddle2.y -= PADDLE_SPEED * dt;
      if (keys["ArrowDown"]) paddle2.y += PADDLE_SPEED * dt;

      clampPaddle(paddle1, 0, W / 2 - paddle1.w);
      clampPaddle(paddle2, W / 2, W - paddle2.w);

      // Move ball
      ball.x += ball.vx * dt;
      ball.y += ball.vy * dt;

      // Wall bounce top/bottom
      if (ball.y - ball.radius < COURT_TOP) {
        ball.y = COURT_TOP + ball.radius;
        ball.vy = Math.abs(ball.vy);
      }
      if (ball.y + ball.radius > COURT_BOTTOM) {
        ball.y = COURT_BOTTOM - ball.radius;
        ball.vy = -Math.abs(ball.vy);
      }

      // Paddle 1 collision
      if (ball.vx < 0 && rectOverlapsBall(paddle1)) {
        ball.x = paddle1.x + paddle1.w + ball.radius;
        rallyHits++;
        const speed = BALL_BASE_SPEED * Math.pow(SPEED_INCREASE, rallyHits);
        const hitAngle = ((ball.y - (paddle1.y + paddle1.h / 2)) / (paddle1.h / 2)) * 0.7;
        ball.vx = speed * Math.cos(hitAngle);
        ball.vy = speed * Math.sin(hitAngle);
      }

      // Paddle 2 collision
      if (ball.vx > 0 && rectOverlapsBall(paddle2)) {
        ball.x = paddle2.x - ball.radius;
        rallyHits++;
        const speed = BALL_BASE_SPEED * Math.pow(SPEED_INCREASE, rallyHits);
        const hitAngle = ((ball.y - (paddle2.y + paddle2.h / 2)) / (paddle2.h / 2)) * 0.7;
        ball.vx = -speed * Math.cos(hitAngle);
        ball.vy = speed * Math.sin(hitAngle);
      }

      // Score points
      if (ball.x - ball.radius < 0) {
        score2++;
        triggerPointPause();
      } else if (ball.x + ball.radius > W) {
        score1++;
        triggerPointPause();
      }

    } else if (state === STATES.POINT_PAUSE) {
      pointPauseTimer -= dt * 1000;
      if (pointPauseTimer <= 0) {
        if (checkWin()) {
          state = STATES.GAME_OVER;
        } else {
          serve();
          state = STATES.PLAYING;
        }
      }
    }
  }

  function triggerPointPause() {
    state = STATES.POINT_PAUSE;
    pointPauseTimer = SCORE_PAUSE_MS;
    ball.vx = 0;
    ball.vy = 0;
  }

  function drawCourt() {
    // Background (court surface)
    ctx.fillStyle = "#2d6a4f";
    ctx.fillRect(0, COURT_TOP, W, COURT_HEIGHT);

    // Outer border
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 3;
    ctx.strokeRect(0, COURT_TOP, W, COURT_HEIGHT);

    // Sidelines (inner boundaries at top and bottom edges already done)
    // Center line (net)
    ctx.fillStyle = "#888888";
    ctx.fillRect(NET_X - 3, COURT_TOP, 6, COURT_HEIGHT);

    // Net top/bottom posts
    ctx.fillStyle = "#cccccc";
    ctx.fillRect(NET_X - 3, COURT_TOP - 6, 6, 10);
    ctx.fillRect(NET_X - 3, COURT_BOTTOM - 4, 6, 10);

    // Kitchen lines (non-volley zone)
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    // Left kitchen
    ctx.beginPath();
    ctx.moveTo(KITCHEN_DEPTH, COURT_TOP);
    ctx.lineTo(KITCHEN_DEPTH, COURT_BOTTOM);
    ctx.stroke();
    // Right kitchen
    ctx.beginPath();
    ctx.moveTo(W - KITCHEN_DEPTH, COURT_TOP);
    ctx.lineTo(W - KITCHEN_DEPTH, COURT_BOTTOM);
    ctx.stroke();

    // Center service lines (horizontal center line within each kitchen area)
    const midY = COURT_TOP + COURT_HEIGHT / 2;
    // Left half center
    ctx.beginPath();
    ctx.moveTo(KITCHEN_DEPTH, midY);
    ctx.lineTo(NET_X, midY);
    ctx.stroke();
    // Right half center
    ctx.beginPath();
    ctx.moveTo(NET_X, midY);
    ctx.lineTo(W - KITCHEN_DEPTH, midY);
    ctx.stroke();
  }

  function drawPaddle(paddle, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.roundRect(paddle.x, paddle.y, paddle.w, paddle.h, 4);
    ctx.fill();
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 1;
    ctx.stroke();
  }

  function drawBall() {
    ctx.beginPath();
    ctx.arc(ball.x, ball.y, ball.radius, 0, Math.PI * 2);
    ctx.fillStyle = "#f4d03f";
    ctx.fill();
    ctx.strokeStyle = "#c9a227";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Holes pattern on ball
    ctx.strokeStyle = "#c9a227";
    ctx.lineWidth = 0.5;
    ctx.beginPath();
    ctx.arc(ball.x - 2, ball.y - 2, 2, 0, Math.PI * 2);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(ball.x + 2, ball.y + 2, 2, 0, Math.PI * 2);
    ctx.stroke();
  }

  function drawScore() {
    const scoreText = score1 + "  \u2013  " + score2;
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 28px Arial";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(scoreText, W / 2, 20);
  }

  function drawOverlay(lines) {
    ctx.fillStyle = "rgba(0, 0, 0, 0.65)";
    ctx.fillRect(0, COURT_TOP, W, COURT_HEIGHT);

    ctx.textAlign = "center";
    ctx.textBaseline = "middle";

    const lineHeight = 50;
    const startY = H / 2 - (lines.length - 1) * lineHeight / 2;
    lines.forEach(function(line, i) {
      ctx.fillStyle = "#f4d03f";
      ctx.font = "bold 36px Arial";
      ctx.fillText(line, W / 2, startY + i * lineHeight);
    });
  }

  function draw() {
    // Clear
    ctx.fillStyle = "#1a1a2e";
    ctx.fillRect(0, 0, W, H);

    drawCourt();
    drawPaddle(paddle1, "#e74c3c");
    drawPaddle(paddle2, "#3498db");
    drawBall();
    drawScore();

    if (state === STATES.IDLE) {
      drawOverlay(["PICKLEBALL", "Press Space to Start"]);
    } else if (state === STATES.GAME_OVER) {
      const winner = score1 > score2 ? "Player 1 Wins!" : "Player 2 Wins!";
      drawOverlay([winner, "Press Space to Restart"]);
    }
  }

  function gameLoop(timestamp) {
    if (lastTimestamp === null) lastTimestamp = timestamp;
    let dt = (timestamp - lastTimestamp) / 1000;
    lastTimestamp = timestamp;
    if (dt > 0.05) dt = 0.05;

    update(dt);
    draw();

    requestAnimationFrame(gameLoop);
  }

  // Check roundRect support, polyfill if needed
  if (!CanvasRenderingContext2D.prototype.roundRect) {
    CanvasRenderingContext2D.prototype.roundRect = function(x, y, w, h, r) {
      this.beginPath();
      this.moveTo(x + r, y);
      this.lineTo(x + w - r, y);
      this.quadraticCurveTo(x + w, y, x + w, y + r);
      this.lineTo(x + w, y + h - r);
      this.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      this.lineTo(x + r, y + h);
      this.quadraticCurveTo(x, y + h, x, y + h - r);
      this.lineTo(x, y + r);
      this.quadraticCurveTo(x, y, x + r, y);
      this.closePath();
    };
  }

  requestAnimationFrame(gameLoop);

})();
</script>
</body>
</html>
''')


def get_html() -> str:
    """Return the complete pickleball game HTML as a string."""
    return HTML_CONTENT


def write_html(path: str) -> None:
    """Write the pickleball game HTML to a file at the given path."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)


def get_game_config() -> dict:
    """Return the core game configuration constants as a dictionary."""
    return {
        "canvas_width": 800,
        "canvas_height": 600,
        "paddle_width": 12,
        "paddle_height": 80,
        "ball_radius": 8,
        "paddle_speed_px_per_sec": 300,
        "ball_base_speed_px_per_sec": 400,
        "speed_increase_factor": 1.10,
        "win_score": 11,
        "win_lead": 2,
        "score_pause_ms": 1000,
        "kitchen_depth_px": 80,
        "court_top": 40,
        "court_bottom": 560,
        "net_x": 400,
        "player1_controls": {"up": "KeyW", "down": "KeyS"},
        "player2_controls": {"up": "ArrowUp", "down": "ArrowDown"},
        "start_key": "Space",
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        output_path = sys.argv[1]
    else:
        output_path = "pickleball.html"

    write_html(output_path)
    print(f"Pickleball game written to: {output_path}")
    sys.exit(0)
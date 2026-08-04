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
    <title>Ping Pong</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            background-color: #000;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            overflow: hidden;
        }
        #gameContainer {
            position: relative;
        }
        #gameCanvas {
            display: block;
            background-color: #000;
            border: 2px solid #fff;
        }
        #overlay {
            display: none;
            position: absolute;
            top: 0;
            left: 0;
            width: 800px;
            height: 600px;
            background-color: rgba(0, 0, 0, 0.75);
            flex-direction: column;
            justify-content: center;
            align-items: center;
            color: #fff;
            font-family: Arial, sans-serif;
        }
        #overlay.visible {
            display: flex;
        }
        #winMessage {
            font-size: 48px;
            margin-bottom: 30px;
        }
        #restartBtn {
            font-size: 24px;
            padding: 12px 32px;
            background-color: #fff;
            color: #000;
            border: none;
            cursor: pointer;
            border-radius: 6px;
        }
        #restartBtn:hover {
            background-color: #ccc;
        }
    </style>
</head>
<body>
    <div id="gameContainer">
        <canvas id="gameCanvas" width="800" height="600"></canvas>
        <div id="overlay">
            <div id="winMessage"></div>
            <button id="restartBtn">Restart</button>
        </div>
    </div>
    <script>
        (function() {
            var canvas = document.getElementById('gameCanvas');
            var ctx = canvas.getContext('2d');
            var overlay = document.getElementById('overlay');
            var winMessage = document.getElementById('winMessage');
            var restartBtn = document.getElementById('restartBtn');

            var CANVAS_WIDTH = 800;
            var CANVAS_HEIGHT = 600;
            var PADDLE_WIDTH = 10;
            var PADDLE_HEIGHT = 80;
            var BALL_SIZE = 10;
            var PLAYER_X = 10;
            var AI_X = 780;
            var PLAYER_SPEED = 6;
            var AI_SPEED = 4;
            var BALL_SPEED_X = 4;
            var BALL_SPEED_Y = 4;
            var WIN_SCORE = 11;

            var keys = {};
            var animFrameId = null;
            var gameRunning = false;

            var playerY, aiY, ballX, ballY, ballDX, ballDY, playerScore, aiScore;

            function initState() {
                playerY = (CANVAS_HEIGHT - PADDLE_HEIGHT) / 2;
                aiY = (CANVAS_HEIGHT - PADDLE_HEIGHT) / 2;
                playerScore = 0;
                aiScore = 0;
                resetBall(1);
            }

            function resetBall(direction) {
                ballX = CANVAS_WIDTH / 2 - BALL_SIZE / 2;
                ballY = CANVAS_HEIGHT / 2 - BALL_SIZE / 2;
                ballDX = BALL_SPEED_X * direction;
                ballDY = BALL_SPEED_Y;
            }

            function clamp(val, min, max) {
                if (val < min) return min;
                if (val > max) return max;
                return val;
            }

            function update() {
                if (keys['w'] || keys['W']) {
                    playerY -= PLAYER_SPEED;
                }
                if (keys['s'] || keys['S']) {
                    playerY += PLAYER_SPEED;
                }
                playerY = clamp(playerY, 0, CANVAS_HEIGHT - PADDLE_HEIGHT);

                if (aiY + PADDLE_HEIGHT / 2 < ballY + BALL_SIZE / 2) {
                    aiY += AI_SPEED;
                } else {
                    aiY -= AI_SPEED;
                }
                aiY = clamp(aiY, 0, CANVAS_HEIGHT - PADDLE_HEIGHT);

                ballX += ballDX;
                ballY += ballDY;

                if (ballY <= 0) {
                    ballY = 0;
                    ballDY = -ballDY;
                }
                if (ballY + BALL_SIZE >= CANVAS_HEIGHT) {
                    ballY = CANVAS_HEIGHT - BALL_SIZE;
                    ballDY = -ballDY;
                }

                if (
                    ballDX < 0 &&
                    ballX <= PLAYER_X + PADDLE_WIDTH &&
                    ballX >= PLAYER_X &&
                    ballY + BALL_SIZE >= playerY &&
                    ballY <= playerY + PADDLE_HEIGHT
                ) {
                    ballX = PLAYER_X + PADDLE_WIDTH;
                    ballDX = -ballDX;
                }

                if (
                    ballDX > 0 &&
                    ballX + BALL_SIZE >= AI_X &&
                    ballX + BALL_SIZE <= AI_X + PADDLE_WIDTH &&
                    ballY + BALL_SIZE >= aiY &&
                    ballY <= aiY + PADDLE_HEIGHT
                ) {
                    ballX = AI_X - BALL_SIZE;
                    ballDX = -ballDX;
                }

                if (ballX + BALL_SIZE < 0) {
                    aiScore += 1;
                    if (aiScore >= WIN_SCORE) {
                        render();
                        showWin('AI wins!');
                        return false;
                    }
                    resetBall(-1);
                }

                if (ballX > CANVAS_WIDTH) {
                    playerScore += 1;
                    if (playerScore >= WIN_SCORE) {
                        render();
                        showWin('Player wins!');
                        return false;
                    }
                    resetBall(1);
                }

                return true;
            }

            function render() {
                ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

                ctx.fillStyle = '#fff';

                ctx.fillRect(PLAYER_X, playerY, PADDLE_WIDTH, PADDLE_HEIGHT);

                ctx.fillRect(AI_X, aiY, PADDLE_WIDTH, PADDLE_HEIGHT);

                ctx.fillRect(ballX, ballY, BALL_SIZE, BALL_SIZE);

                ctx.fillStyle = '#fff';
                ctx.font = '32px Arial';
                ctx.textAlign = 'center';
                ctx.fillText(playerScore + '   ' + aiScore, CANVAS_WIDTH / 2, 40);

                ctx.setLineDash([10, 10]);
                ctx.strokeStyle = 'rgba(255,255,255,0.3)';
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.moveTo(CANVAS_WIDTH / 2, 0);
                ctx.lineTo(CANVAS_WIDTH / 2, CANVAS_HEIGHT);
                ctx.stroke();
                ctx.setLineDash([]);
            }

            function showWin(message) {
                gameRunning = false;
                winMessage.textContent = message;
                overlay.classList.add('visible');
                if (animFrameId !== null) {
                    cancelAnimationFrame(animFrameId);
                    animFrameId = null;
                }
            }

            function gameLoop() {
                if (!gameRunning) return;
                var cont = update();
                render();
                if (cont && gameRunning) {
                    animFrameId = requestAnimationFrame(gameLoop);
                }
            }

            function startGame() {
                overlay.classList.remove('visible');
                initState();
                gameRunning = true;
                animFrameId = requestAnimationFrame(gameLoop);
            }

            document.addEventListener('keydown', function(e) {
                keys[e.key] = true;
                if (e.key === 'w' || e.key === 'W' || e.key === 's' || e.key === 'S') {
                    e.preventDefault();
                }
            });

            document.addEventListener('keyup', function(e) {
                keys[e.key] = false;
            });

            restartBtn.addEventListener('click', function() {
                if (animFrameId !== null) {
                    cancelAnimationFrame(animFrameId);
                    animFrameId = null;
                }
                startGame();
            });

            startGame();
        })();
    </script>
</body>
</html>
"""


@app.route('/')
def index() -> Response:
    return Response(HTML_CONTENT, mimetype='text/html')


@app.route('/game')
def game() -> Response:
    return Response(HTML_CONTENT, mimetype='text/html')


def create_app() -> Flask:
    return app


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    host = '127.0.0.1'
    port = 5000
    for i, arg in enumerate(argv):
        if arg == '--host' and i + 1 < len(argv):
            host = argv[i + 1]
        elif arg == '--port' and i + 1 < len(argv):
            try:
                port = int(argv[i + 1])
            except ValueError:
                print(f'Invalid port: {argv[i + 1]}', file=sys.stderr)
                return 1
    print(f'Starting Ping Pong server on http://{host}:{port}/')
    sys.stdout.flush()
    app.run(host=host, port=port, debug=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
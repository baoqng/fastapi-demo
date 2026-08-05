# bloom-deps: flask==3.* pytest==7.* pytest-asyncio==0.23.*

import random
import sys
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)

PHRASES = [
    "You are the reason I smile even on the darkest days.",
    "Every moment with you feels like a beautiful dream I never want to wake from.",
    "You make my heart feel at home wherever we are.",
    "In a world full of chaos, you are my calm.",
    "Loving you is the easiest thing I have ever done.",
    "You are my favorite hello and my hardest goodbye.",
    "With you, ordinary moments become extraordinary memories.",
    "You are the sunshine that brightens every corner of my life.",
    "My love for you grows deeper with every passing day.",
    "You are everything I never knew I always wanted.",
    "Being with you feels like finding the missing piece of my heart.",
    "You are the melody that plays in my heart all day long.",
    "Every star in the sky reminds me of a reason I love you.",
    "You are my greatest adventure and my safest place.",
    "Time stands still whenever I am lost in your eyes.",
    "You turned my world upside down and I would not have it any other way.",
    "Your laughter is the most beautiful sound I have ever heard.",
    "I fell in love with your soul before I even knew your name.",
    "You are the person I want to talk to at the end of every day.",
    "Loving you is not just something I do — it is who I am.",
    "You make every sunrise worth waking up for.",
    "You are proof that the universe has a wonderful sense of magic.",
]

POEMS = [
    """When morning breaks and light appears,
I think of you and all my fears
dissolve like mist into the air,
for love like yours is beyond compare.""",

    """You are the poem I never knew
how to write until I met you,
every word a heartbeat, every line
a quiet prayer that you are mine.""",

    """In the garden of my heart you bloom,
filling every quiet, shadowed room
with color, warmth, and gentle grace —
no lovelier flower in any place.""",

    """I searched the world from east to west,
through mountains high and valleys blessed,
and in the end I found you near —
the finest thing that I hold dear.""",

    """Like stars that guard the sleeping night,
like candles casting amber light,
like rain that coaxes flowers to grow,
your love is all I need to know.""",

    """Hold my hand and let us stay
just like this through every day,
watching time go rolling by,
you and I beneath one sky.""",

    """Your eyes contain the summer sea,
your smile holds what autumn means to me,
your voice is everything that spring
would say if it could only sing.""",

    """I wrote your name upon the sand
and watched the tides erase my hand's
small work — yet in my chest it stays,
carved deep beyond the ocean's gaze.""",

    """Two souls that wandered, lost and lone,
until one day they found their home
in one another's quiet embrace —
two hearts that found their resting place.""",

    """If love were light, then you would be
the sun that shines most brilliantly,
and I would be the grateful earth
that owes you everything of worth.""",

    """The night is soft, the stars are bright,
I whisper your name into the night,
and somehow, though you are not near,
I feel your warmth surround me here.""",

    """You are the verse I memorized
before I knew what love implied,
the song that hums inside my head —
the sweetest thing I've ever read.""",

    """Let the seasons come and go,
let winter bring its ice and snow,
my love for you will never fade —
it is the finest thing I've made.""",

    """I love you in the morning hush,
I love you in the evening rush,
I love you when the day is through
and there is nothing left but you.""",

    """Roses bloom along the lane,
the air is sweet with summer rain,
and every petal, every drop
reminds me love will never stop.""",

    """You gave my scattered days a name,
you turned a candle to a flame,
you made the ordinary bright —
and everything feels more than right.""",

    """If I could paint a portrait of
the clearest, truest kind of love,
I'd paint your face, I'd paint your hands,
I'd paint the way you understand.""",

    """Walk with me through every year,
through joy and sorrow, far and near,
and I will always choose this road —
the one where we both share the load.""",

    """You are the comma in my pause,
the reason underneath my cause,
the breath I take before I speak —
the very thing my whole heart seeks.""",

    """Beneath the wide and open sky,
with stars as witnesses on high,
I give to you this simple vow:
I love you then, I love you now.""",

    """Some say that love is hard to find,
a rare and fragile state of mind —
but when I look at you I know
that love is everywhere we go.""",
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Love Phrases & Poems</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: 'Georgia', serif;
            background: linear-gradient(135deg, #ffe0ec 0%, #fff0f5 50%, #ffe8f0 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }

        .container {
            max-width: 640px;
            width: 100%;
            text-align: center;
        }

        h1 {
            font-size: 2rem;
            color: #c0336a;
            margin-bottom: 8px;
            letter-spacing: 1px;
        }

        .subtitle {
            color: #9e4a6a;
            font-size: 0.95rem;
            margin-bottom: 32px;
            font-style: italic;
        }

        .toggle-group {
            display: inline-flex;
            background: #fff;
            border-radius: 50px;
            padding: 4px;
            box-shadow: 0 2px 12px rgba(192, 51, 106, 0.15);
            margin-bottom: 28px;
        }

        .toggle-btn {
            border: none;
            background: transparent;
            padding: 10px 28px;
            border-radius: 50px;
            font-size: 0.95rem;
            font-family: 'Georgia', serif;
            cursor: pointer;
            color: #9e4a6a;
            transition: all 0.25s ease;
        }

        .toggle-btn.active {
            background: linear-gradient(135deg, #e8607a, #c0336a);
            color: #fff;
            box-shadow: 0 2px 8px rgba(192, 51, 106, 0.35);
        }

        .generate-btn {
            display: inline-block;
            background: linear-gradient(135deg, #e8607a, #c0336a);
            color: #fff;
            border: none;
            padding: 14px 44px;
            border-radius: 50px;
            font-size: 1.05rem;
            font-family: 'Georgia', serif;
            cursor: pointer;
            box-shadow: 0 4px 18px rgba(192, 51, 106, 0.35);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            margin-bottom: 32px;
        }

        .generate-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 22px rgba(192, 51, 106, 0.45);
        }

        .generate-btn:active {
            transform: translateY(0);
        }

        .result-card {
            background: #fff;
            border-radius: 20px;
            padding: 32px 28px 24px;
            box-shadow: 0 4px 24px rgba(192, 51, 106, 0.12);
            margin-bottom: 20px;
            display: none;
            animation: fadeIn 0.4s ease;
        }

        .result-card.visible {
            display: block;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to   { opacity: 1; transform: translateY(0); }
        }

        .content-type-badge {
            display: inline-block;
            background: #ffe0ec;
            color: #c0336a;
            font-size: 0.75rem;
            padding: 4px 14px;
            border-radius: 50px;
            margin-bottom: 16px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        .content-text {
            font-size: 1.05rem;
            color: #3d1a2b;
            line-height: 1.9;
            white-space: pre-wrap;
            text-align: left;
        }

        .copy-btn {
            margin-top: 20px;
            border: 2px solid #e8607a;
            background: transparent;
            color: #c0336a;
            padding: 9px 26px;
            border-radius: 50px;
            font-size: 0.9rem;
            font-family: 'Georgia', serif;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .copy-btn:hover {
            background: #e8607a;
            color: #fff;
        }

        .copy-btn.copied {
            background: #4caf84;
            border-color: #4caf84;
            color: #fff;
        }

        .heart {
            font-size: 1.4rem;
            display: inline-block;
            animation: pulse 1.8s infinite;
        }

        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50%       { transform: scale(1.2); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1><span class="heart">♥</span> Love Generator</h1>
        <p class="subtitle">Tap the button to receive a message from the heart</p>

        <div class="toggle-group">
            <button class="toggle-btn active" id="btn-phrases" onclick="setType('phrases')">Phrases</button>
            <button class="toggle-btn" id="btn-poems" onclick="setType('poems')">Poems</button>
        </div>
        <br>

        <button class="generate-btn" onclick="generate()">✨ Generate</button>

        <div class="result-card" id="result-card">
            <span class="content-type-badge" id="badge">Phrase</span>
            <p class="content-text" id="content-text"></p>
            <button class="copy-btn" id="copy-btn" onclick="copyText()">Copy to Clipboard</button>
        </div>
    </div>

    <script>
        let currentType = 'phrases';

        function setType(type) {
            currentType = type;
            document.getElementById('btn-phrases').classList.toggle('active', type === 'phrases');
            document.getElementById('btn-poems').classList.toggle('active', type === 'poems');
        }

        async function generate() {
            try {
                const response = await fetch('/api/generate?type=' + currentType);
                const data = await response.json();

                const card = document.getElementById('result-card');
                const textEl = document.getElementById('content-text');
                const badge = document.getElementById('badge');
                const copyBtn = document.getElementById('copy-btn');

                textEl.textContent = data.content;
                badge.textContent = data.type === 'phrases' ? 'Phrase' : 'Poem';

                card.classList.remove('visible');
                void card.offsetWidth;
                card.classList.add('visible');

                copyBtn.textContent = 'Copy to Clipboard';
                copyBtn.classList.remove('copied');
            } catch (err) {
                console.error('Failed to fetch:', err);
            }
        }

        async function copyText() {
            const text = document.getElementById('content-text').textContent;
            try {
                await navigator.clipboard.writeText(text);
            } catch {
                const ta = document.createElement('textarea');
                ta.value = text;
                ta.style.position = 'fixed';
                ta.style.opacity = '0';
                document.body.appendChild(ta);
                ta.select();
                document.execCommand('copy');
                document.body.removeChild(ta);
            }
            const btn = document.getElementById('copy-btn');
            btn.textContent = '✓ Copied!';
            btn.classList.add('copied');
            setTimeout(() => {
                btn.textContent = 'Copy to Clipboard';
                btn.classList.remove('copied');
            }, 2000);
        }
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/generate")
def api_generate():
    from flask import request
    content_type = request.args.get("type", "phrases")
    if content_type == "poems":
        content = random.choice(POEMS)
        return jsonify({"type": "poems", "content": content})
    else:
        content = random.choice(PHRASES)
        return jsonify({"type": "phrases", "content": content})


@app.route("/api/phrases")
def api_phrases():
    return jsonify({"phrases": PHRASES, "count": len(PHRASES)})


@app.route("/api/poems")
def api_poems():
    return jsonify({"poems": POEMS, "count": len(POEMS)})


def create_app():
    return app


if __name__ == "__main__":
    port = 5000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"Invalid port: {sys.argv[1]}", file=sys.stderr)
            sys.exit(1)
    app.run(host="0.0.0.0", port=port, debug=False)
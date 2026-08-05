# bloom-deps: pytest==7.*

import sys
import os


HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>I Miss You</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            background-color: #FFE4E1;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
            font-family: Georgia, 'Times New Roman', serif;
            padding: 20px;
        }

        .container {
            text-align: center;
            max-width: 600px;
            width: 100%;
        }

        h1 {
            font-size: 2.5rem;
            color: #c0395a;
            margin-bottom: 24px;
            text-shadow: 1px 1px 2px rgba(192, 57, 90, 0.2);
        }

        .message {
            font-size: 1.15rem;
            color: #6b3040;
            line-height: 1.7;
            margin-bottom: 40px;
            max-width: 480px;
            margin-left: auto;
            margin-right: auto;
        }

        .heart {
            font-size: 4rem;
            display: inline-block;
            color: #e05270;
            animation: heartbeat 1.4s ease-in-out infinite;
            transform-origin: center;
        }

        @keyframes heartbeat {
            0%   { transform: scale(1);    }
            14%  { transform: scale(1.18); }
            28%  { transform: scale(1);    }
            42%  { transform: scale(1.12); }
            56%  { transform: scale(1);    }
            100% { transform: scale(1);    }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>I miss you so much, Alex</h1>
        <p class="message">
            Every day without you feels a little quieter than it should be.
            I find myself smiling at the smallest memories and wishing you were here.
        </p>
        <div class="heart">&#9829;</div>
    </div>
</body>
</html>"""


def get_html() -> str:
    """Return the full HTML content of the page."""
    return HTML_CONTENT


def write_html(path: str) -> None:
    """Write the HTML file to the given path."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]

    output_path = argv[0] if argv else "index.html"
    write_html(output_path)
    print(f"Written: {output_path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
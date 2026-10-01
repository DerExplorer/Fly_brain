"""Wrap live/page.html (artifact fragment) into live/index.html for a local http server."""
from pathlib import Path
live = Path(__file__).parent / "live"
body = (live / "page.html").read_text(encoding="utf-8")
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
(live / "index.html").write_text(head + body.replace("</style>", "</style>\n</head>\n<body>", 1) + "\n</body>\n</html>\n", encoding="utf-8")
print("ok")

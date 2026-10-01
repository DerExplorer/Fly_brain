@echo off
rem Starts a small local web server for this folder and opens the Live Male Fly CNS page in the browser.
rem Keep the server window open while you use the page; close it to stop.
start "Live Male Fly CNS server - keep this window open" python -m http.server 8765 --bind 127.0.0.1 --directory "%~dp0."
timeout /t 2 /nobreak >nul
start "" "http://localhost:8765/malecns/live/index.html"

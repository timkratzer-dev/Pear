#!/bin/bash
cd "$(dirname "$0")"
echo "Starting PEAR CalTrack..."
pip install -r requirements.txt -q
python backend/app.py &
sleep 1
# macOS: open http://localhost:5000
# Linux:
xdg-open http://localhost:5000 2>/dev/null || true
echo "CalTrack running at http://localhost:5000"
echo "Press Ctrl+C to stop"
wait

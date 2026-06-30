#!/bin/bash
set -e

cd "$(dirname "$0")"

# ── Redis ────────────────────────────────────────────────────────────────────
if redis-cli ping &>/dev/null; then
  echo "[redis]   already running"
else
  echo "[redis]   starting..."
  redis-server --daemonize yes --logfile /tmp/jobtracker-redis.log
  sleep 1
  if ! redis-cli ping &>/dev/null; then
    echo "[redis]   ERROR: could not start. Install with: brew install redis"
    exit 1
  fi
  echo "[redis]   started"
fi

# ── Python venv ───────────────────────────────────────────────────────────────
if [ ! -d "venv" ]; then
  echo "[venv]    ERROR: venv not found. Run: uv venv && uv pip install -r requirements.txt"
  exit 1
fi
source venv/bin/activate

# ── Celery worker ──────────────────────────────────────────────────────────────
echo "[celery]  starting worker in background..."
celery -A workers.celery worker --loglevel=warning --logfile=/tmp/jobtracker-celery.log &
CELERY_PID=$!
sleep 1
if ! kill -0 "$CELERY_PID" 2>/dev/null; then
  echo "[celery]  ERROR: worker failed to start. Check /tmp/jobtracker-celery.log"
  exit 1
fi
echo "[celery]  worker started (pid $CELERY_PID)"

# ── Celery beat (periodic tasks) ───────────────────────────────────────────────
echo "[beat]    starting beat scheduler in background..."
celery -A workers.celery beat --loglevel=warning --logfile=/tmp/jobtracker-beat.log &
BEAT_PID=$!
sleep 1
if ! kill -0 "$BEAT_PID" 2>/dev/null; then
  echo "[beat]    ERROR: beat failed to start. Check /tmp/jobtracker-beat.log"
  exit 1
fi
echo "[beat]    scheduler started (pid $BEAT_PID)"

trap 'echo ""; echo "Stopping Celery (pid $CELERY_PID) and Beat (pid $BEAT_PID)..."; kill "$CELERY_PID" "$BEAT_PID" 2>/dev/null; exit' INT TERM EXIT

# ── Flask ─────────────────────────────────────────────────────────────────────
echo "[flask]   starting on http://localhost:8000"
echo "──────────────────────────────────────────"
python app.py

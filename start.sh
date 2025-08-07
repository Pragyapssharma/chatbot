#!/bin/bash
set -e

ROLE=$1  # Expected values: rasa, actions, flask

if [ -z "$ROLE" ]; then
  echo "❌ ERROR: No role specified. Use: rasa | actions | flask"
  exit 1
fi

case "$ROLE" in
  rasa)
    echo "📦 Checking for trained Rasa model..."
    if [ ! -d "models" ] || [ -z "$(ls -A models)" ]; then
      echo "📊 No model found. Training..."
      rasa train
    else
      echo "✅ Model exists. Skipping training."
    fi

    echo "🧠 Starting Rasa server..."
    rasa run --enable-api --cors "*" --debug --port 5005 > rasa.log 2>&1 &

    echo "⏳ Waiting for Rasa health endpoint..."
    until curl -s -f http://localhost:5005/status > /dev/null 2>&1; do
      sleep 2
      echo "Still waiting for Rasa..."
    done
    echo "✅ Rasa is healthy and ready."
    wait
    ;;

  actions)
    echo "🔧 Starting Rasa Actions server..."
    rasa run actions --debug > actions.log 2>&1
    ;;

  flask)
    echo "🌐 Starting Flask frontend..."
    python app.py --host 0.0.0.0 --port 3000 > flask.log 2>&1
    ;;

  *)
    echo "❌ Unknown role: $ROLE. Use: rasa | actions | flask"
    exit 1
    ;;
esac


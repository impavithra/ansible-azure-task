#!/bin/bash
set -e

WEB_IP="$1"
MAX_RETRIES=5
DELAY=2

for attempt in $(seq 1 "$MAX_RETRIES"); do
  STATUS=$(curl --max-time 5 -s -o /tmp/response.txt -w "%{http_code}" "http://$WEB_IP/")

  if [ "$STATUS" = "200" ] && grep -q "assessment-app" /tmp/response.txt; then
    echo "Smoke test passed"
    exit 0
  fi

  echo "Attempt $attempt failed. Retrying..."
  sleep "$DELAY"
  DELAY=$((DELAY * 2))
done

echo "Smoke test failed after 5 attempts"
exit 1

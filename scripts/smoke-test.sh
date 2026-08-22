#!/bin/bash
set -e

WEB_IP="$1"

STATUS=$(curl -s -o /tmp/response.txt -w "%{http_code}" "http://$WEB_IP/")

if [ "$STATUS" != "200" ]; then
  echo "Smoke test failed: HTTP $STATUS"
  exit 1
fi

if ! grep -q "assessment-app" /tmp/response.txt; then
  echo "Smoke test failed: expected response not found"
  exit 1
fi

echo "Smoke test passed"

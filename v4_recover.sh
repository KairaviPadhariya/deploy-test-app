#!/usr/bin/env bash
# V4: undo the bad release. Expect: healthy deploy goes live again.
set -e
sed -i.bak 's/ENV SIMULATE_ANOMALY=true/ENV SIMULATE_ANOMALY=false/' Dockerfile && rm -f Dockerfile.bak
git add -A && git commit -m "fix: revert bad release" && git push

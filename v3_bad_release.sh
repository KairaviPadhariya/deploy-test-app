#!/usr/bin/env bash
# V3: small diff, but the app misbehaves at runtime (50% 500s, slow).
# Expect: low risk -> deployed -> anomaly detector rolls back to V1.
# The ML model cannot see runtime bugs, so this is the rollback test.
set -e
sed -i.bak 's/ENV SIMULATE_ANOMALY=false/ENV SIMULATE_ANOMALY=true/' Dockerfile && rm -f Dockerfile.bak
git add -A && git commit -m "feat: new release" && git push
echo "Now generate traffic (repeat ~10 times, wait ~1 min between rounds):"
echo "  for i in \$(seq 1 10); do curl -s <APP_URL>/generate-traffic; done"

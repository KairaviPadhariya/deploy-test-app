#!/usr/bin/env bash
# V2: large risky commit (builds + tests pass, so the ML gate is what decides).
# Expect: higher risk_score; if >= threshold -> deployment status 'blocked'.
set -e
python make_risky_change.py
git add -A && git commit -m "wip" && git push

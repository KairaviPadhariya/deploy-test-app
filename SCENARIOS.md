# Test order (one commit + push each, or use the dashboard "Deploy latest commit")

| # | Script | What it proves | Expected |
|---|--------|----------------|----------|
| V1 | scenarios/v1_healthy.sh | normal pipeline, ML score, metrics | low risk, `live`, metrics rows appear |
| V2 | scenarios/v2_risky.sh | ML risk gate | higher score; `blocked` if score >= threshold (NO rollback row: nothing was deployed) |
| V3 | scenarios/v3_bad_release.sh | anomaly detection + auto-rollback | deployed, then `rolled_back`, `rollback_events.trigger_type='anomaly_detected'` |
| V4 | scenarios/v4_recover.sh | recovery | healthy deployment `live` again |

Notes
- V3 needs V1 live first (rollback goes back to the previous live version).
- The model predicts CI failure from diff statistics (files/lines changed,
  Dockerfile/dependency/config touched, message length, history). It cannot
  see that code has a runtime bug, so a buggy-but-small commit is expected to
  pass the gate and be caught by the anomaly detector instead.
- If the ML service is down the pipeline run FAILS (no fallback score) and
  nothing is deployed.

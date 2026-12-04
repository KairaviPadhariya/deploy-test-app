"""Print what the platform recorded and a PASS/FAIL checklist.

    python scripts/verify_flow.py <repo-name>        # DB_PATH env or db/platform.db
"""
import os
import sqlite3
import sys

DB = os.getenv("DB_PATH", "db/platform.db")
name = sys.argv[1] if len(sys.argv) > 1 else "deploy-test-app"
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row


def rows(sql, *a):
    return [dict(r) for r in c.execute(sql, a)]


repo = rows("SELECT id, name, k8s_namespace FROM repositories WHERE name LIKE ?", f"%{name}%")
if not repo:
    sys.exit(f"No repository like '{name}' in {DB}")
rid = repo[0]["id"]
print("repo:", repo[0])

runs = rows("""SELECT p.id run, substr(p.commit_sha,1,8) sha, p.commit_message msg, p.build_status build,
               p.test_result tests, round(p.risk_score,3) risk, d.id dep, d.status dep_status
               FROM pipeline_runs p LEFT JOIN deployments d ON d.pipeline_run_id = p.id
               WHERE p.repository_id=? ORDER BY p.id DESC LIMIT 10""", rid)
print("\nRECENT RUNS (newest first)")
for r in runs:
    print(" ", r)

mets = rows("""SELECT m.deployment_id dep, count(*) n, round(max(m.error_rate),3) max_err,
               round(max(m.latency_ms),1) max_lat_ms, max(m.recorded_at) last_seen
               FROM metrics m JOIN deployments d ON d.id=m.deployment_id
               JOIN pipeline_runs p ON p.id=d.pipeline_run_id
               WHERE p.repository_id=? GROUP BY m.deployment_id ORDER BY m.deployment_id DESC LIMIT 5""", rid)
print("\nMETRICS PER DEPLOYMENT")
for m in mets:
    print(" ", m)
if not mets:
    print("  (none)")

rb = rows("""SELECT r.id, r.deployment_id dep, r.trigger_type, r.triggered_by, r.duration_sec,
             substr(r.reason,1,90) reason, r.rolled_back_at
             FROM rollback_events r JOIN deployments d ON d.id=r.deployment_id
             JOIN pipeline_runs p ON p.id=d.pipeline_run_id
             WHERE p.repository_id=? ORDER BY r.id DESC""", rid)
print("\nROLLBACK EVENTS")
for r in rb:
    print(" ", r)
if not rb:
    print("  (none)")

ever_live = any(r["dep_status"] in ("live", "rolled_back") for r in runs)
scored = [r for r in runs if r["risk"] is not None]
checks = [
    ("a run has an ML risk score", bool(scored)),
    ("a deployment reached live (or was later rolled back)", ever_live),
    ("a risky push was blocked by the ML gate", any(r["dep_status"] == "blocked" for r in runs)),
    ("metrics rows exist for a deployment", bool(mets)),
    ("an anomaly rollback was recorded", any(r["trigger_type"] == "anomaly_detected" for r in rb)),
    ("a deployment is currently live", any(r["dep_status"] == "live" for r in runs)),
]
print("\nCHECKLIST")
for label, ok in checks:
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}")

"""Ask the running ML service what it thinks of a healthy vs a risky commit,
BEFORE you push anything, and suggest a FAILURE_CLASSIFICATION_THRESHOLD.

    python scripts/probe_risk.py                 # ML at http://localhost:8002
    python scripts/probe_risk.py http://host:port
"""
import json
import sys
import urllib.request

ML = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8002").rstrip("/")

BASE = dict(event="push", files_changed=1, insertions=2, deletions=0, total_lines_changed=2,
            is_merge_commit=0, parent_count=1, dockerfile_changed=0, dependency_changed=0,
            source_changed=0, test_changed=0, config_changed=0, ci_cd_changed=0,
            documentation_changed=1, commit_message_length=32,
            commits_last_7_days=4, commits_last_30_days=15,
            previous_workflow_failure_count=0, previous_workflow_success_count=5)

PROFILES = {
    # matches scenarios/v1_healthy.sh (README only)
    "healthy (README line)": {},
    # matches scenarios/v2_risky.sh via make_risky_change.py (~26 files, ~1900 lines)
    "risky (big multi-area, msg 'wip')": dict(
        files_changed=28, insertions=1900, deletions=0, total_lines_changed=1900,
        dockerfile_changed=1, dependency_changed=1, source_changed=1, config_changed=1,
        documentation_changed=0, commit_message_length=3),
    # same, but repo already has failing history
    "risky + recent failures": dict(
        files_changed=28, insertions=1900, deletions=0, total_lines_changed=1900,
        dockerfile_changed=1, dependency_changed=1, source_changed=1, config_changed=1,
        documentation_changed=0, commit_message_length=3,
        previous_workflow_failure_count=4, previous_workflow_success_count=1),
}


def predict(features):
    req = urllib.request.Request(ML + "/predict-risk", data=json.dumps({"features": features}).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)


def main():
    try:
        health = json.load(urllib.request.urlopen(ML + "/health", timeout=5))
    except Exception as exc:
        sys.exit(f"ML service not reachable at {ML}: {exc}")
    print("ML health:", health)
    scores = {}
    for name, delta in PROFILES.items():
        res = predict({**BASE, **delta})
        scores[name] = res["predicted_failure_probability"]
        print(f"{name:38s} p={scores[name]:.3f}  level={res['risk_level']:6s}  "
              f"threshold={res['classification_threshold']}  -> "
              f"{'BLOCK' if res['predicted_failure'] else 'allow'}")
    names = list(PROFILES)
    healthy, risky = scores[names[0]], max(scores[n] for n in names[1:])
    thr = res["classification_threshold"]
    print()
    if risky <= healthy:
        print("The model does NOT score the risky commit above the healthy one. "
              "Use the runtime-bug scenario (V3) to demonstrate rollback; "
              "explain that the model learned from CI outcomes, not diffs alone.")
    elif healthy < thr <= risky:
        print("Current threshold already separates the two. Nothing to change.")
    else:
        mid = round((healthy + risky) / 2, 3)
        print(f"Suggested: set FAILURE_CLASSIFICATION_THRESHOLD={mid} on the ML service "
              f"and restart it (healthy {healthy:.3f} < {mid} <= risky {risky:.3f}).")


if __name__ == "__main__":
    main()

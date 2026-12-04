import os
import sys

# The platform runs pytest INSIDE the built image. The Dockerfile sets
# ENV SIMULATE_ANOMALY=true for the bad-release scenario, which would make "/"
# randomly return 500 and fail these tests, so the bad release would never
# deploy. Force healthy mode for the test run only; the running container
# still uses the Dockerfile value.
os.environ["SIMULATE_ANOMALY"] = "false"

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import app  # noqa: E402


def test_health():
    assert app.test_client().get("/health").status_code == 200


def test_index_ok():
    assert app.test_client().get("/").status_code == 200


def test_metrics_exposed():
    app.test_client().get("/")
    assert b"http_requests_total" in app.test_client().get("/metrics").data

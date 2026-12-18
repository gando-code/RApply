"""Optional local-only, synthetic demonstration API; no real submission endpoint."""

from fastapi import FastAPI

from rapply.core import match
from rapply.experiments import CANDIDATE, JOB, NOW, TRUST, evaluate_scenarios

app = FastAPI(title="RApply synthetic research API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "synthetic_only", "authorization": "not_granted"}


@app.get("/.well-known/nexusapply")
def manifest() -> dict[str, object]:
    return {
        "protocol": "NexusApply/RApply",
        "version": "0.1.0",
        "capabilities": ["synthetic_demo", "fixture_match"],
        "submission": False,
        "agent_delegation_external": False,
        "data": "synthetic_only",
    }


@app.get("/v5/matches/demo")
def demo() -> dict[str, object]:
    return match(CANDIDATE, JOB, NOW, TRUST)


@app.get("/v5/diagnostics/demo")
def diagnostics() -> dict[str, bool]:
    return evaluate_scenarios()

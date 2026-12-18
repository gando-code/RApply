"""Create dated synthetic report only if verification report is complete."""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

r = json.loads(Path(sys.argv[1]).read_text())
if r["status"] != "synthetic_only" or r["passed_scenarios"] != r["distinct_mechanism_scenarios"]:
    raise SystemExit("verification gate failed")
if r["capability_count"] != 69 or not all(x["passed_proxy"] for x in r["capabilities"]):
    raise SystemExit("capability proxy gate failed")
root = Path("evidence/daily")
root.mkdir(parents=True, exist_ok=True)
date = datetime.now(UTC).date().isoformat()
r["run_date_utc"] = date
(root / f"{date}.json").write_text(json.dumps(r, indent=2) + "\n")

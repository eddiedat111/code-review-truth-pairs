#!/usr/bin/env python3
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from evaluator import score, evaluate_batch
from mcp_client import MCPClient

BATCH = pathlib.Path(__file__).parent.parent / "evalpool" / "code-review-general.jsonl"
rows = [json.loads(l) for l in BATCH.read_text().splitlines()]
assert len(rows) == 60, len(rows)
assert len({r["prompt"] for r in rows}) == 60
for r in rows:
    assert 16 <= len(r["prompt"]) <= 16000
    assert len(r["truth"]) >= 8 and r["chosen"] != r["rejected"] and r["truth"] != r["rejected"]
    assert r["label_kind"] == "preference_pair" and r["intent_id"] == "CODE_REVIEW_GENERAL"
res = evaluate_batch(BATCH)
assert res["pair_accuracy"] == 1.0, res
assert score("division by zero panic", "looks fine, no bugs") < score("division by zero panic", "division by zero panic when b=0")
c = MCPClient([sys.executable, str(pathlib.Path(__file__).parent / "mock_mcp.py")])
out = c.ask("Review div")
assert out["result"]["mock"] is True
c.close()
print("ALL PASS", json.dumps(res))

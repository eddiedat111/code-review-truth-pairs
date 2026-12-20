# Code Review Truth Pairs

Sixty evaluation preference pairs for Telegraph's `CODE_REVIEW_GENERAL` intent, built for Telegraph Hackathon Season II Part 2, Mission 10 (Model Economy).

Each JSONL row contains a short code-review prompt, a reference `truth`, a better `chosen` answer, and a worse `rejected` answer that waves the code through. Cases span Go, Python, JavaScript, Java, C, C++, Rust, and SQL, covering division by zero, SQL injection, XSS, race conditions, unsafe deserialization, weak password hashing, shallow-copy mutation, lexicographic sorting, and similar defects.

Provenance is declared honestly as `synthetic` in every row. The reference answers are deterministic: each bug either triggers or it does not, and the fix is standard practice.

## Verify offline

```bash
python3 app/test_all.py
python3 app/evaluator.py evalpool/code-review-general.jsonl
```

Expected: 60 rows, pair accuracy `1.0`, length-only baseline about `0.7167`.

The included evaluator is a small deterministic offline checker. It scores concept coverage against `truth` and penalizes "looks fine" replies. It is review evidence, not the live Telegraph scoring module.

## Telegraph MCP evidence

One real code-review request was made through `@telegraphprotocol/telegraph-protocol-mcp@2.4.3` with client `telegraph-eval 0.1.0` on Ethereum Sepolia through Anjoman escrow. It cost $0.00 and returned receipt/signal `0x917f1f05f77c84656899ffde191c3b7e8fa7e41df426be4e57ba6447fc1cf0bc`. A redacted record is in `evidence/mcp-evidence.json`; no API key or wallet key is included.

## Upload preparation

`scripts/prepare_upload.py` prints the exact unsigned eval-pool signing message and submission payload template. It never reads a private key and never sends anything. Signing and submission remain manual wallet steps.

## AI disclosure

An AI assistant helped draft the cases and code. The batch was checked with the local tests in this repository.

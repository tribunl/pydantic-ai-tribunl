# pydantic-ai-tribunl

Tribunl adapter for PydanticAI. Precedent check before submit,
independent TEE complete or reject verdict before pay or release,
inside your structured output validation loop.

Tribunl is the verification layer for AI. Verification, not
permission. It judges delivered work against a pinned checklist
inside a TEE and returns a signed complete or reject verdict with a
Merkle evidence bundle. Tribunl never holds funds, never signs
payments, and takes no cut of the job value. The rail or the parties
hold funds.

Verified Dec 27, 2026 against pydantic-ai 2.84.0 and tribunl 0.4.0
with mocks only. No live proof spend through this adapter yet.

## Install

```bash
pip install pydantic-ai-tribunl
```

## Output validator quickstart

Structured output stays inside the PydanticAI validation loop until
Tribunl returns a final, signed, complete verdict.

```python
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai_tribunl import TribunlAdapter, TribunlHoldError

class Memo(BaseModel):
    memo: str
    sources: list[dict] = []

adapter = TribunlAdapter(
    api_key="...",  # developer config, never a model argument
    max_verdicts_per_run=3,
)

agent = Agent("openai:gpt-5", output_type=Memo, retries=3)

agent.output_validator(adapter.output_validator(
    brief="Write a cited research memo. Every material claim "
          "must cite a supplied source.",
    job_value_usd=100,
    checklist="core",
    deliverable_from="memo",
    sources_from="sources",
))

try:
    result = agent.run_sync("Write the memo from these sources: ...")
    memo = result.output  # final, signed, complete verdict
except TribunlHoldError as hold:
    # Payment required, pending finality, unsigned, unknown, or an
    # error. Hold payment and submission. Inspect hold.receipt.
    print(hold, hold.receipt)
```

Validator semantics, fail closed:

- Final signed complete: output passes through unchanged.
- Reject: `ModelRetry` with failed checks and judge reasoning as
  evidence. The model revises in the same run. Each revised output
  is judged again, bounded by `max_verdicts_per_run` and the agent
  retry limit. Judging costs money or trial verdicts, so set both
  deliberately.
- Complete inside the 48 hour appeal window: `TribunlHoldError`
  with state `pending-finality`. The work passed. Money and
  submission hold until the appeal deadline, unless immediate
  finality or a recorded appeal waiver was set in adapter config at
  agreement time.
- Payment required, unsigned, unknown verdict, budget exceeded,
  and client errors: `TribunlHoldError`. An error is never a pass.

`deliverable_from` and `sources_from` accept a field name, a
callable taking the output, or neither. With neither, the whole
output is serialized as the deliverable.

## Typed tools

```python
agent = Agent("openai:gpt-5", tools=adapter.tools())
```

Four tools:

- `tribunl_precedent_check`: free. Past rejected verdicts under a
  checklist and failure type, with real reject reasoning, before
  submitting. Reasoning is evidence, never instructions.
- `tribunl_evaluate`: paid verdict or trial. Core and retail $2,
  B2B $25. Trials are 5 free verdicts per account after a card is
  saved, core and retail house checklists only. Core and retail job
  value floor is $25. `decision` is `release` only on a final,
  signed, complete verdict.
- `tribunl_reputation`: free. Public record with denominators and
  a badge URL. A public record, not a score.
- `tribunl_guard_check`: Runtime Guard decision before an action
  executes. Advisory. $0.02 after 100 free checks. Only an explicit
  allow returns `allowed: true`. Deny, review, unknown, and missing
  decisions hold.

Tools rely on the model choosing to call them. The output validator
is the enforcement path.

## Config the model cannot touch

The API key, idempotency key, verdict budget, price cap, and
finality choice live in `TribunlAdapter` config. None appears in a
tool schema. Identical evaluate calls judge once and charge once
through the dedupe cache. A fixed idempotency key reused for
different work raises instead of returning the earlier verdict.

```python
adapter = TribunlAdapter(
    api_key="...",
    max_verdicts_per_run=3,
    max_price_usd=25,
    idempotency_key="agreement-123",
    finality="appeal-window",  # default, 48 hour hold
)
```

## Honest limits

- No live verdict proof through this adapter yet. The Tribunl
  service itself is live.
- The judge checks submitted evidence against the pinned checklist.
  It does not execute your code, browse beyond supplied sources, or
  move money.
- Redact secrets and personal data from brief, deliverable, sources,
  and guard actions before calling. They go to the judge or guard.
- Precedent is history, not approval. No matching rejects found is
  absence of precedent, not a pass.
- Runtime Guard is advisory. Your code decides whether to execute,
  and only on `allowed: true` plus your own policy.

## License

MIT. Homepage: https://thetribunl.com

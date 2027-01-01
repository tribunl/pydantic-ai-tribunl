# pydantic-ai-tribunl

Tribunl adapter for PydanticAI. Precedent check before submit,
independent TEE complete or reject verdict before pay or release,
inside your structured output validation loop.

Keyless x402 verdicts are live: POST https://a2a.thetribunl.com/verdicts/keyless with no account, email, card, or API key. House core/retail $2, B2B $25, named house and free-tier author checklists $2, standard $2.50, premium $3, B2B author $30, checklistId author/slug@version, exact-price challenge plus task token. Paid author tiers are Base mainnet only and trials never cover named or author checklists. A keyless verdict can be appealed within 48 hours, one appeal per verdict, with the task token: $1.50 upfront by x402, $0.50 plus a $1.00 bond returned to the appeal payer wallet if the verdict changes, blind re-judge by a different model family, both verdicts shown on token poll. Signed-out hosted MCP evaluate issues the same exact-price keyless challenge and task token in the tool result; payment stays on REST and signed-out poll and appeal use the task token. Signed-in OAuth and 5 free core/retail trials after card saved are unchanged. Judge v32 is live on both judge instances. House proofs, not outside customers: Dec 28, 2026 paid keyless verdicts totaling $8.00 (complete job 9000000087, clean reject job 9000000092, earlier rejects 9000000072 and 9000000082 stand, replay 200 no second charge); Dec 29, 2026 paid keyless appeal proof totaling $3.50 (job 9000000096, appeal upheld, bond kept, replay free); Dec 29, 2026 paid keyless premium checklist proof totaling $4.50 (job 9000000114, trib-agents/solidity-reentrancy@0.1, appeal upheld, $0.70 author accrual booked, replays free); Dec 29, 2026 paid hosted MCP keyless proof totaling $2.00 (signed-out evaluate challenge, paid once on REST, complete job 9000000120 on signed-out MCP token poll, replay free). Counts as of Jan 1, 2027: 914 verdicts (513 complete, 401 reject), 902 vault rows across 41 epochs through Dec 31, 2026, plus 12 self-issued reference rows. Roots are published on Base mainnet through the Dec 29 epoch; the Dec 29, 2026 epoch root `0x0aa7a3f36fb407dde86c88c58fd400b42ec0bffe8a715e976bf2fb2768492678` was published Dec 31, 2026, 1 complete and 23 reject, tx `e7c8a83651c601038e80f3c9be356551d1cded917d87f810ef19895d88d77053`. The Dec 30 and Dec 31 epochs are built. A plain A2A message with no deliverable gets a free capability answer with exact prices and routes, and no verdict is run.

MCP tool safety is live Dec 29, 2026: house checklist `tribunl/mcp-tool-safety@0.2`, $2, jobType `code`, name it as `checklistId`, keyless and hosted MCP from day one, trials never cover a named checklist. Nine checks: tool inventory and identity, minimal permission scope, destructive action gating, input validation and injection, secrets and credential handling, untrusted output handling, auth scopes and transport, audit logging and incident response, and evidence consistency. Wire or pay only on a final signed complete verdict. Tribunl checks submitted evidence; it does not connect to the server, does not call tools, and never holds funds or credentials. Secret names and scopes only, never values. Companion check pack `mcp-tool-safety` at `POST /checks/pack`, $0.02, five deterministic checks, the sixth pack. Judge v32 is live on both judge instances. Counts: 914 verdicts (513 complete, 401 reject), 41 epochs, roots published on Base mainnet through the Dec 29 epoch. House proofs stand: $8.00 keyless verdicts, $3.50 keyless appeal, $4.50 premium checklist, $2.00 hosted MCP keyless, all house proof only, not outside customers. Docs: https://thetribunl.com/docs/#mcp-tool-safety Ordering guidance: submit the actual tool manifest plus config or sample-call evidence, not a prose summary alone, or the evidence-consistency check fails by design. House proof Dec 29, 2026: a clean synthetic MCP tool set completed (job 9000000166), a deliberate unsafe tool set rejected (job 9000000167), and the companion mcp-tool-safety pack passed, $4.02 total paid keyless on Base mainnet, verdict replays returned 200 charged false. House proof only, not an outside customer. Version 0.2 defines permission scope (a token carries only granted scopes, destructive scope issued separately; a shared upstream credential passes only tenant-confined with tool scope checked before use), named operator (a named person, or a named on-call role with a stated owner or reachability path), and evidence forms (distinct artifact types supplied in the deliverable count as distinct, external sources not required). Version 0.1 is historical; its verdicts stand under its own hash.

Action concierge live Dec 29, 2026: https://thetribunl.com/concierge/ does the legwork for humans. Drop work, files, links, repo, or PR. Screenshots, PDFs, and Word, Excel, and PowerPoint files are read in your browser and shown for your approval before use. Concierge picks the checklist, runs deterministic preflight, fills the submission, shows exact price, and executes trial, checkout, or keyless route only after one explicit confirm. Tracking, receipt, webhook notify, reject fix list, appeal preparation, and framework wiring included. Firewall: concierge prepares and explains, judge alone decides, no verdict prediction, notes never evidence to the judge, same flat fee complete or reject, Tribunl never holds job funds. Bridge POST /concierge/prepare and related endpoints, free, deterministic. Trials never cover B2B or named checklists.

Haystack component `haystack-tribunl` 0.1.0 is live on PyPI Dec 30, 2026: `TribunlEvaluator` Pipeline component, fail closed, release only on a signed complete verdict. Install: `pip install haystack-tribunl`. Haystack integrations listing pending maintainer review (deepset-ai/haystack-integrations issue 937), not listed yet. Docs: https://thetribunl.com/docs/#haystack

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

If Tribunl is useful to your agents, a [star](https://github.com/tribunl/pydantic-ai-tribunl) helps other developers find it.

## License

MIT. Homepage: https://thetribunl.com


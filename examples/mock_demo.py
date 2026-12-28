"""Mock demo. No network, no spend, no keys."""

import asyncio
from types import SimpleNamespace

from pydantic_ai_tribunl import TribunlAdapter


class FakeClient:
    def precedent(self, **kwargs):
        return {"denominator": {"searched": 10, "matched": 1},
                "results": []}

    def evaluate(self, brief, deliverable, **kwargs):
        return SimpleNamespace(
            verdict="complete", summary="Verdict: complete.",
            data={"verdict": "complete", "leaf": "0x" + "ab" * 32,
                  "tvfSigner": "0xsigner",
                  "appealDeadline": "2026-01-01T00:00:00Z"},
            leaf="0x" + "ab" * 32, job_id=1, task_id="task-1",
            rubric_version="0.2", receipt_url=None,
            evidence_bundle={"jobId": 1, "checks": [],
                             "judgedAt": "2025-12-30T00:00:00Z"})

    def reputation(self, agent_id, history=None):
        return {"agent": agent_id}

    def guard_check(self, body, payment_header=None):
        return {"decision": "allow", "reason": "within policy"}


async def main() -> None:
    adapter = TribunlAdapter(client=FakeClient())
    print([tool.name for tool in adapter.tools()])
    print(adapter.precedent_check(checklist="core")["what_to_avoid"])
    print(adapter.evaluate("brief", "deliverable", 100)["decision"])
    print(adapter.guard_check({"action": "send_email"})["allowed"])


if __name__ == "__main__":
    asyncio.run(main())

"""Fake Tribunl client. No network, no judge spend."""

from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

NOW = 1_800_000_000.0  # fixed clock, 2027-01-15T08:00:00Z


def iso(epoch):
    return datetime.fromtimestamp(
        epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_verdict(verdict="complete", judged_at="default",
                 signer="0xsigner", leaf="0x" + "ab" * 32,
                 appeal_deadline="derive"):
    if judged_at == "default":
        judged_at = NOW - 49 * 3600  # final by default
    data = {"verdict": verdict, "leaf": leaf,
            "receiptUrl": "https://thetribunl.com/feed",
            "rubricVersion": "0.2", "priceChargedUsd": 2.0}
    if signer:
        data["tvfSigner"] = signer
    if appeal_deadline == "derive":
        if judged_at is not None:
            data["appealDeadline"] = iso(judged_at + 48 * 3600)
    elif appeal_deadline is not None:
        data["appealDeadline"] = appeal_deadline
    bundle = {"jobId": 7, "checks": [
        {"id": "claims-cited",
         "result": "pass" if verdict == "complete" else "fail"}]}
    if judged_at is not None:
        bundle["judgedAt"] = iso(judged_at)
    return SimpleNamespace(
        verdict=verdict, summary=f"Verdict: {verdict}.", data=data,
        leaf=leaf, job_id=7, task_id="task-1", rubric_version="0.2",
        receipt_url="https://thetribunl.com/feed",
        evidence_bundle=bundle)


class PaymentRequired:
    """Name matches tribunl.PaymentRequired for duck-typing."""

    def __init__(self):
        self.checkout_url = "https://checkout.example/pay"
        self.task_id = "task-9"
        self.price = "$2.00"


class FakeClient:
    def __init__(self, verdict_obj=None, verdict_queue=None,
                 error=None, payment_required=False,
                 guard_result=None):
        self.verdict_obj = verdict_obj or make_verdict()
        self.verdict_queue = list(verdict_queue or [])
        self.error = error
        self.payment_required = payment_required
        self.guard_result = guard_result
        self.evaluate_calls = []
        self.precedent_calls = []
        self.reputation_calls = []
        self.guard_calls = []

    def precedent(self, **kwargs):
        self.precedent_calls.append(kwargs)
        return {
            "denominator": {"searched": 584, "matched": 98,
                            "complete": 0, "reject": 98},
            "results": [{
                "outcome": "reject", "rubric": "core",
                "checks": [{"id": "claims-cited", "result": "fail"}],
                "reason_excerpt": "Header claim had no citation.",
                "epoch": "2026-12-16",
                "citation": {"leaf": "0x" + "cd" * 32},
            }],
        }

    def evaluate(self, brief, deliverable, **kwargs):
        self.evaluate_calls.append((brief, deliverable, kwargs))
        if self.error is not None:
            raise self.error
        if self.payment_required:
            return PaymentRequired()
        if self.verdict_queue:
            return self.verdict_queue.pop(0)
        return self.verdict_obj

    def reputation(self, agent_id, history=None):
        self.reputation_calls.append(agent_id)
        return {"agent": agent_id, "verdicts": 12, "complete": 10,
                "reject": 2}

    def guard_check(self, body, payment_header=None):
        self.guard_calls.append(body)
        if self.error is not None:
            raise self.error
        return self.guard_result or {
            "decision": "allow", "reason": "within policy",
            "checks": [], "receipt_hash": "0x" + "ef" * 32,
            "checked_at": iso(NOW)}

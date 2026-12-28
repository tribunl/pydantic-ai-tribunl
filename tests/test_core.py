import pytest

from pydantic_ai_tribunl import (BudgetExceededError,
                                 IdempotencyConflictError,
                                 TribunlAdapter)
from tests.fakes import NOW, FakeClient, make_verdict


def adapter(client=None, **kw):
    kw.setdefault("now", lambda: NOW)
    return TribunlAdapter(client=client or FakeClient(), **kw)


def test_final_complete_releases():
    a = adapter()
    r = a.evaluate("brief", "deliverable", 100)
    assert r["decision"] == "release"
    assert r["state"] == "final"
    assert r["signed"] is True


def test_pending_finality_holds():
    client = FakeClient(make_verdict(judged_at=NOW - 3600))
    r = adapter(client).evaluate("brief", "deliverable", 100)
    assert r["decision"] == "hold"
    assert r["state"] == "pending-finality"


def test_immediate_finality_releases():
    client = FakeClient(make_verdict(judged_at=NOW - 3600))
    r = adapter(client, finality="immediate").evaluate(
        "brief", "deliverable", 100)
    assert r["decision"] == "release"


def test_reject_holds_with_failed_checks():
    client = FakeClient(make_verdict("reject"))
    r = adapter(client).evaluate("brief", "deliverable", 100)
    assert r["decision"] == "hold"
    assert r["failed_checks"] == ["claims-cited"]


def test_unsigned_complete_holds():
    client = FakeClient(make_verdict(signer=None))
    r = adapter(client).evaluate("brief", "deliverable", 100)
    assert r["decision"] == "hold"
    assert r["reason"] == "unsigned-verdict"


def test_unknown_finality_holds():
    client = FakeClient(make_verdict(
        judged_at=None, appeal_deadline=None))
    r = adapter(client).evaluate("brief", "deliverable", 100)
    assert r["decision"] == "hold"
    assert r["reason"] == "unknown-finality"


def test_payment_required_holds():
    client = FakeClient(payment_required=True)
    r = adapter(client).evaluate("brief", "deliverable", 100)
    assert r["decision"] == "hold"
    assert r["status"] == "payment_required"


def test_budget_blocks_before_call():
    client = FakeClient()
    a = adapter(client, max_verdicts_per_run=1)
    a.evaluate("brief", "one", 100)
    with pytest.raises(BudgetExceededError):
        a.evaluate("brief", "two", 100)
    assert len(client.evaluate_calls) == 1


def test_price_cap_blocks_b2b():
    client = FakeClient()
    a = adapter(client, max_price_usd=10)
    with pytest.raises(BudgetExceededError):
        a.evaluate("brief", "deliverable", 1000, job_type="b2b")
    assert client.evaluate_calls == []


def test_cache_hit_no_second_charge():
    client = FakeClient()
    a = adapter(client)
    first = a.evaluate("brief", "deliverable", 100)
    second = a.evaluate("brief", "deliverable", 100)
    assert len(client.evaluate_calls) == 1
    assert first["cached"] is False
    assert second["cached"] is True
    assert second["idempotency_key"].startswith("pai-")


def test_idempotency_conflict():
    a = adapter(idempotency_key="agreement-1")
    a.evaluate("brief", "one", 100)
    with pytest.raises(IdempotencyConflictError):
        a.evaluate("brief", "two", 100)


def test_job_value_floor():
    with pytest.raises(ValueError):
        adapter().evaluate("brief", "deliverable", 10)


def test_precedent_normalized():
    r = adapter().precedent_check(checklist="core")
    assert r["results"][0]["failed_checks"] == ["claims-cited"]
    assert "absence" not in r["what_to_avoid"]


def test_reputation_badge():
    r = adapter().reputation("agent-1")
    assert r["badge_url"].endswith("/agent-1.svg")
    assert "not a score" in r["note"]


def test_guard_allow():
    r = adapter().guard_check({"action": "send_email"})
    assert r["allowed"] is True
    assert r["decision"] == "allow"


@pytest.mark.parametrize("raw", [
    {"decision": "deny"}, {"decision": "review"}, {},
    {"decision": "maybe"}, "allow", None,
])
def test_guard_fail_closed(raw):
    client = FakeClient(guard_result=raw)
    # FakeClient returns default on falsy; force exact raw.
    client.guard_check = lambda body, payment_header=None: raw
    r = adapter(client).guard_check({"action": "send_email"})
    assert r["allowed"] is False


def test_guard_empty_action_rejected():
    with pytest.raises(ValueError):
        adapter().guard_check({})

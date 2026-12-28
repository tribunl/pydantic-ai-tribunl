import asyncio
import inspect

import pytest
from pydantic import BaseModel
from pydantic_ai import Agent, ModelRetry
from pydantic_ai.models.function import AgentInfo, FunctionModel
from pydantic_ai.models.test import TestModel
from pydantic_ai.messages import ModelResponse, ToolCallPart

from pydantic_ai_tribunl import TribunlAdapter, TribunlHoldError
from tests.fakes import NOW, FakeClient, make_verdict


class Memo(BaseModel):
    memo: str
    sources: list[dict] = []


def adapter(client=None, **kw):
    kw.setdefault("now", lambda: NOW)
    return TribunlAdapter(client=client or FakeClient(), **kw)


def validator(a, **kw):
    kw.setdefault("brief", "Write a cited memo.")
    kw.setdefault("job_value_usd", 100)
    kw.setdefault("checklist", "core")
    kw.setdefault("deliverable_from", "memo")
    kw.setdefault("sources_from", "sources")
    return a.output_validator(**kw)


def test_validator_passes_final_complete():
    out = Memo(memo="Cited claim [source-1].",
               sources=[{"id": "source-1", "text": "Evidence."}])
    result = asyncio.run(validator(adapter())(None, out))
    assert result is out


def test_validator_reject_raises_model_retry():
    client = FakeClient(make_verdict("reject"))
    with pytest.raises(ModelRetry) as exc:
        asyncio.run(validator(adapter(client))(None, Memo(memo="Bad.")))
    assert "claims-cited" in str(exc.value)


def test_validator_pending_finality_holds_not_retry():
    client = FakeClient(make_verdict(judged_at=NOW - 3600))
    with pytest.raises(TribunlHoldError) as exc:
        asyncio.run(validator(adapter(client))(None, Memo(memo="Good.")))
    assert exc.value.receipt["state"] == "pending-finality"


def test_validator_payment_required_holds():
    client = FakeClient(payment_required=True)
    with pytest.raises(TribunlHoldError):
        asyncio.run(validator(adapter(client))(None, Memo(memo="Good.")))


def test_validator_client_error_holds():
    client = FakeClient(error=RuntimeError("bridge down"))
    with pytest.raises(TribunlHoldError):
        asyncio.run(validator(adapter(client))(None, Memo(memo="Good.")))


def test_validator_missing_field_holds_without_judging():
    client = FakeClient()
    v = validator(adapter(client), deliverable_from="missing")
    with pytest.raises(TribunlHoldError):
        asyncio.run(v(None, Memo(memo="Good.")))
    assert client.evaluate_calls == []


def test_validator_string_output_and_callable():
    a = adapter()
    v = a.output_validator(
        brief="Brief.", job_value_usd=100,
        deliverable_from=lambda out: out["text"])
    assert asyncio.run(v(None, {"text": "Deliverable."})) == {
        "text": "Deliverable."}


def test_tools_are_real_pydantic_ai_tools():
    tools = adapter().tools()
    assert [t.name for t in tools] == [
        "tribunl_precedent_check", "tribunl_evaluate",
        "tribunl_reputation", "tribunl_guard_check"]
    for tool in tools:
        schema = tool.function_schema.json_schema
        props = schema.get("properties", {})
        assert "api_key" not in props
        assert "idempotency_key" not in props
        assert "max_verdicts_per_run" not in props
        assert "finality" not in props


def test_tool_signatures_have_no_config_fields():
    a = adapter()
    for fn in (a._tools.tribunl_precedent_check,
               a._tools.tribunl_evaluate,
               a._tools.tribunl_reputation,
               a._tools.tribunl_guard_check):
        params = inspect.signature(fn).parameters
        assert "api_key" not in params
        assert "finality" not in params


def test_agent_with_tools_runs_on_test_model():
    agent = Agent(
        TestModel(call_tools=["tribunl_precedent_check"]),
        tools=adapter().tools())
    result = agent.run_sync("Check precedent.")
    assert result.output


def test_agent_output_validator_reject_then_complete():
    # First judged output rejects, model retries, second completes.
    client = FakeClient(verdict_queue=[
        make_verdict("reject"), make_verdict("complete")])
    a = adapter(client, max_verdicts_per_run=3)
    outputs = iter([
        {"memo": "Uncited claim.", "sources": []},
        {"memo": "Cited claim [source-1].",
         "sources": [{"id": "source-1", "text": "Evidence."}]},
    ])

    def model_fn(messages, info: AgentInfo) -> ModelResponse:
        return ModelResponse(parts=[ToolCallPart(
            tool_name=info.output_tools[0].name,
            args=next(outputs))])

    agent = Agent(FunctionModel(model_fn), output_type=Memo,
                  retries=3)
    agent.output_validator(validator(a))
    result = agent.run_sync("Write the memo.")
    assert result.output.memo.startswith("Cited claim")
    assert len(client.evaluate_calls) == 2
    assert a.verdicts_used == 2


def test_agent_output_validator_pending_holds_run():
    client = FakeClient(make_verdict(judged_at=NOW - 3600))
    a = adapter(client)
    agent = Agent(
        TestModel(custom_output_args={"memo": "Good.", "sources": []}),
        output_type=Memo, retries=1)
    agent.output_validator(validator(a))
    with pytest.raises(TribunlHoldError):
        agent.run_sync("Write the memo.")

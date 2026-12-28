"""Output validator example.

Set TRIBUNL_API_KEY and a model provider key before running against
live services. This example spends a verdict or trial on each judged
output, bounded by max_verdicts_per_run.
"""

import os

from pydantic import BaseModel
from pydantic_ai import Agent

from pydantic_ai_tribunl import TribunlAdapter, TribunlHoldError


class Memo(BaseModel):
    memo: str
    sources: list[dict] = []


def main() -> None:
    adapter = TribunlAdapter(
        api_key=os.environ["TRIBUNL_API_KEY"],
        max_verdicts_per_run=3,
    )
    agent = Agent("openai:gpt-5", output_type=Memo, retries=3)
    agent.output_validator(adapter.output_validator(
        brief="Write a cited memo. Every material claim must cite "
              "a supplied source.",
        job_value_usd=100,
        checklist="core",
        deliverable_from="memo",
        sources_from="sources",
    ))
    try:
        result = agent.run_sync(
            "Write a one paragraph memo using source-1: "
            "the Eiffel Tower was completed in 1889.")
        print(result.output.memo)
        print("receipt:", adapter.last_receipt)
    except TribunlHoldError as hold:
        print("held:", hold)
        print("receipt:", hold.receipt)


if __name__ == "__main__":
    main()

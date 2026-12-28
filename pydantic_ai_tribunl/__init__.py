"""Tribunl adapter for PydanticAI.

Precedent check before submit, verdict before pay, and a typed
output validator that keeps structured output inside the PydanticAI
validation loop until Tribunl returns a final, signed, complete
verdict. Implements the Tribunl framework adapter shared spec v0.1
and the Pay on Complete v0.1 finality rule: release only on a final,
signed, complete verdict, with a signed complete inside the 48 hour
appeal window held as pending-finality.

Verified against pydantic-ai 2.84.0 with mocks only.
No live proof spend through this adapter yet. See README.md.
"""

from __future__ import annotations

from typing import Any, Optional

from ._core import (APPEAL_WINDOW_SECONDS, SPEC_VERSION,
                    BudgetExceededError, IdempotencyConflictError,
                    TribunlConfig, TribunlCore)
from .models import (GuardResult, PrecedentResult, ReputationResult,
                     Source, VerdictReceipt)
from .tools import TribunlTools, make_tools
from .validator import TribunlHoldError, make_output_validator

__version__ = "0.1.0"


class TribunlAdapter:
    """One adapter instance per run or agreement.

    Holds the config, budget, dedupe cache, and last receipt, and
    builds tools and the output validator that all share them, so an
    evaluate tool call and a later validator check on the same work
    judge once and charge once.

    Args:
        config: TribunlConfig, or pass its fields as keywords:
            api_key, base_url, client, max_verdicts_per_run,
            max_price_usd, idempotency_key, idempotency_prefix,
            finality, appeal_waived, now. None of these is ever a
            model argument.
    """

    def __init__(self, config: Optional[TribunlConfig] = None,
                 **config_kwargs: Any) -> None:
        self.core = TribunlCore(config, **config_kwargs)
        self._tools = TribunlTools(core=self.core)

    @property
    def config(self) -> TribunlConfig:
        return self.core.config

    @property
    def last_receipt(self) -> Optional[dict]:
        return self.core.last_receipt

    @property
    def verdicts_used(self) -> int:
        return self.core.verdicts_used

    def tools(self) -> list:
        """The four typed tools for Agent(tools=...)."""
        return make_tools(core=self.core)

    def precedent_check(self, **kwargs: Any) -> dict:
        return self.core.precedent_check(**kwargs)

    def evaluate(self, brief: str, deliverable: str,
                 job_value_usd: float, **kwargs: Any) -> dict:
        return self.core.evaluate(brief, deliverable, job_value_usd,
                                  **kwargs)

    def reputation(self, agent_id: str) -> dict:
        return self.core.reputation(agent_id)

    def guard_check(self, action: dict) -> dict:
        return self.core.guard_check(action)

    def output_validator(self, **kwargs: Any):
        """Async validator for agent.output_validator(...).

        Required keywords: brief, job_value_usd. Optional:
        checklist, job_type, deliverable_from, sources_from.
        """
        return make_output_validator(core=self.core, **kwargs)


__all__ = [
    "TribunlAdapter", "TribunlConfig", "TribunlCore", "TribunlTools",
    "make_tools", "make_output_validator", "TribunlHoldError",
    "BudgetExceededError", "IdempotencyConflictError",
    "PrecedentResult", "VerdictReceipt", "ReputationResult",
    "GuardResult", "Source",
    "SPEC_VERSION", "APPEAL_WINDOW_SECONDS", "__version__",
]

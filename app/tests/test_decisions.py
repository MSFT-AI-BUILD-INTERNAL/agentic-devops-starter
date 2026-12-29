"""Tests for Microsoft Decision model integration."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from copilot import (
    DecisionAnswer,
    DecisionAnswerKind,
    DecisionContextKind,
    DecisionsAskResult,
)

from src.api.models import DecisionQuestionRequest, DecisionRequest
from src.runtime.decisions import MICROSOFT_DECISION_MODEL, ask_microsoft_decision
from src.runtime.state import set_client


@pytest.mark.asyncio
async def test_ask_microsoft_decision_uses_fixed_model_and_user_token() -> None:
    """Decision requests must never expose model selection and must use the caller token."""
    result = DecisionsAskResult(
        answers=[
            DecisionAnswer(
                kind=DecisionAnswerKind.BOOLEAN,
                name="approve",
                probability=0.82,
            )
        ],
        latency_ms=12,
        model=MICROSOFT_DECISION_MODEL,
    )
    client = MagicMock()
    client.decisions.ask = AsyncMock(return_value=result)
    set_client(client)

    response = await ask_microsoft_decision(
        "Deploy the service today.",
        [
            DecisionQuestionRequest(
                name="approve",
                instructions="Should this change proceed?",
            )
        ],
        "user-token",
    )

    request = client.decisions.ask.await_args.args[0]
    assert request.model == MICROSOFT_DECISION_MODEL
    assert request.git_hub_token == "user-token"
    assert request.context.kind == DecisionContextKind.TEXT
    assert request.context.text == "Deploy the service today."
    assert response["answers"][0]["probability"] == 0.82


def test_decision_request_validates_choice_options() -> None:
    """Choice questions need candidate options before reaching the SDK."""
    with pytest.raises(ValueError, match="at least two options"):
        DecisionRequest.model_validate(
            {
                "prompt": "Classify this issue.",
                "questions": [
                    {
                        "name": "area",
                        "kind": "choice",
                        "instructions": "Which area is affected?",
                        "options": ["backend"],
                    }
                ],
            }
        )

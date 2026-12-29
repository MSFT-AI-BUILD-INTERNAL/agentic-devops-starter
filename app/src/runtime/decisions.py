"""GitHub Copilot decision model integration."""

from copilot import (
    DecisionContext,
    DecisionContextKind,
    DecisionLevel,
    DecisionOption,
    DecisionQuestion,
    DecisionQuestionKind,
    DecisionsAskRequest,
)

from src.api.models import DecisionQuestionRequest
from src.runtime.state import get_client

MICROSOFT_DECISION_MODEL = "microsoft-decision-1-1"


async def ask_microsoft_decision(
    prompt: str,
    questions: list[DecisionQuestionRequest],
    github_token: str,
) -> dict:
    """Return Microsoft Decision answers for a prompt and structured questions."""
    sdk_questions = [
        DecisionQuestion(
            kind=DecisionQuestionKind(question.kind),
            name=question.name,
            instructions=question.instructions,
            options=(
                [DecisionOption(value=value) for value in question.options]
                if question.options is not None
                else None
            ),
            levels=(
                [DecisionLevel(label=label) for label in question.levels]
                if question.levels is not None
                else None
            ),
        )
        for question in questions
    ]
    result = await get_client().decisions.ask(
        DecisionsAskRequest(
            model=MICROSOFT_DECISION_MODEL,
            context=DecisionContext(kind=DecisionContextKind.TEXT, text=prompt),
            questions=sdk_questions,
            git_hub_token=github_token,
            purpose="agentic-devops-starter.decision",
        )
    )
    return result.to_dict()

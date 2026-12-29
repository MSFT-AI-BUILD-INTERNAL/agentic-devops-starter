# Feature Specification: Microsoft Decision Model

## Goal

Add a sessionless decision-model workflow that accepts prompt context and structured
questions, calls the GitHub Copilot SDK, and returns normalized answers in the
application UI.

## Requirements

- Use `microsoft-decision-1-1` as the fixed decision model.
- Use the authenticated user's GitHub token.
- Support boolean, choice, and score questions through the backend API.
- Expose prompt and yes/no question input in the browser UI.
- Display the resulting probability without generated prose.
- Preserve existing conversation and BYOK behavior.

## Acceptance Criteria

- `POST /v1/decisions` delegates to `CopilotClient.decisions.ask()`.
- Callers cannot select another model.
- The response includes normalized SDK answers, model, latency, and optional usage.
- The frontend can submit a prompt and display the decision result.
- Existing SDK session paths continue to pass their required options.

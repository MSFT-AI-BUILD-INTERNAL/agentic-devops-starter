# Implementation Plan: Microsoft Decision Model

## Summary

Upgrade to the SDK package that provides experimental decision-model APIs, migrate
existing session options to its grouped API, add a fixed-model backend endpoint, and
add a Decision Model mode to the frontend.

## Implementation

1. Replace `github-copilot-sdk` with stable `microsoft-copilot-sdk` 2.0.16 and adapt
   existing session and telemetry options.
2. Add Pydantic request validation and a runtime adapter that always uses
   `microsoft-decision-1-1`.
3. Add `POST /v1/decisions` with authenticated-account forwarding and safe error
   statuses.
4. Add a frontend sidebar mode, prompt form, normalized output display, and focused
   client tests.
5. Validate targeted backend tests plus frontend lint, type-check, and tests.

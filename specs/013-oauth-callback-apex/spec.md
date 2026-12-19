# OAuth Callback Apex Domain

## Problem

The production OAuth callback uses `www.agenticdev.cloud`, which has no DNS record
and is not bound to Azure App Service. GitHub therefore redirects completed sign-in
flows to an unreachable host.

## Requirements

- Production OAuth configuration MUST use `https://agenticdev.cloud/auth/callback`.
- GitHub Actions deployment and the manual infrastructure deployment script MUST
  use the same callback URL.
- Tests and user-facing configuration documentation MUST reflect the apex domain.
- GitHub OAuth authorization and token exchange MUST continue to use the same
  configured callback URL.

## Acceptance Criteria

- No production configuration references `https://www.agenticdev.cloud`.
- OAuth-focused tests pass with the apex callback URL.
- The apex domain remains bound to Azure App Service and responds successfully.

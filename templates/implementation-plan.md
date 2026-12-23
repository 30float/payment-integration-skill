# Implementation Plan Template

## 1. Scope summary
- App shape:
- Billing subject:
- Stripe flow:
- Scope classification:

## 2. Data model changes
- Entities affected:
- New fields / records needed:
- Billing ownership mapping:

## 3. App integration points
- Upgrade CTA location:
- Billing/settings location:
- Checkout session creation endpoint/action:
- Customer Portal session endpoint/action:
- Auth and role checks for those endpoints:
- Server-side plan key to price ID mapping:
- Trusted success / cancel / portal return URLs:
- Webhook endpoint:
- Raw-body signature verification approach:
- Idempotent event handling approach:

## 4. Configuration
- Required env vars:
- Confirmation that secret keys are server-only:
- Centralized plan/price config:
- Test vs production considerations:

## 5. Entitlements
- How premium access is computed:
- User vs workspace implications:
- Downgrade / cancellation behavior:

## 6. Verification plan
- Checkout launch:
- Successful test payment:
- Webhook delivery + signature verification:
- Local billing state sync:
- Portal access:
- Entitlement unlock / downgrade checks:

## 7. Manual Stripe dashboard steps
- Products / prices:
- Webhook endpoint:
- Signing secret:
- Callback URLs:

## 8. Risks / assumptions
- 
- 
- 

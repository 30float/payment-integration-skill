# Verification Checklist

## Checkout
- Unauthenticated requests cannot create a Checkout session
- Upgrade action opens a Stripe Checkout session
- User can reach hosted Checkout successfully
- Success and cancel URLs are wired correctly
- Server ignores client-supplied price, amount, or currency values
- Visiting the success URL without a completed payment does not unlock paid access

## Webhooks
- Webhook endpoint receives Stripe events
- Signature verification is working against the raw request body
- An invalid signature is rejected and does not change billing state
- Duplicate event delivery is safe and does not double-apply access changes
- Relevant customer/subscription state is synced locally

## Billing state
- The app reflects the correct plan / status after a successful test purchase
- Billing ownership is attached to the right entity (user or workspace)
- Downgrade / inactive states are handled as planned

## Customer Portal
- Unauthenticated requests cannot create a Customer Portal session
- Workspace billing management is limited to the allowed roles
- Billing settings can launch a Stripe Customer Portal session
- Plan management / cancellation path is reachable

## Entitlements
- Premium access unlocks after billing sync
- Premium access is removed or downgraded according to the chosen lifecycle rules
- Client UI and server-side checks align on access state

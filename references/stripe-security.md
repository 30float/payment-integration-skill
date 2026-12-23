# Stripe Security Rules

These rules are mandatory for any implementation this skill recommends. They exist because AI-generated billing code commonly skips them.

## Secrets

- Load Stripe secret keys and webhook signing secrets from server environment variables.
- Never hardcode `sk_`, `rk_`, or webhook signing secrets in source, docs, client bundles, logs, or screenshots.
- Never expose secret keys through `NEXT_PUBLIC_*` or any other client-visible config.
- Publishable keys (`pk_`) may be used in the browser. Secret keys (`sk_`) and restricted keys (`rk_`) must stay on the server.
- Prefer restricted keys with the minimum permissions the integration needs.
- Keep test-mode and live-mode keys, webhook secrets, products, and prices separate.
- Webhook signing secrets are not API keys. Each endpoint has its own secret, and test/live secrets differ.

## Checkout and portal sessions

- Create Checkout Sessions and Customer Portal sessions on the server only.
- Require an authenticated user before creating either session.
- For workspace billing, allow billing management only for the roles the product defines (usually owner/admin).
- Resolve the Stripe price ID on the server from centralized plan config. The client may send a plan key such as `pro_monthly`; it must not supply the charge amount, currency, or an untrusted price ID.
- Reject unknown plan keys. Do not fall back to a client-provided price.
- Build `success_url`, `cancel_url`, and portal `return_url` on the server from a trusted application origin. Do not accept arbitrary redirect URLs from the client.
- Attach the billing subject (user or workspace) in server-controlled metadata or a stored mapping so webhooks can be reconciled later.

## Redirects are not payment proof

A browser landing on `success_url` only means the user returned from Stripe. It does not prove payment, subscription activation, or entitlement. Grant or revoke access from verified webhook-synced local billing state.

## Webhooks

- Verify every webhook with the official Stripe library, using the **raw request body**, the `Stripe-Signature` header, and the endpoint signing secret.
- Do not parse JSON and re-serialize the body before verification. In Next.js, read `await request.text()` (or the equivalent raw body) first.
- Reject invalid payloads or signatures with HTTP 400 and make no billing-state changes.
- Keep the library timestamp tolerance enabled. Do not set the tolerance to `0`; that disables the recency check.
- Process events idempotently. Stripe retries deliveries, so persist processed event IDs and skip duplicates.
- Make fulfillment safe to run more than once for the same Checkout Session or subscription.
- Subscribe only to the events the app actually handles, and ignore unknown event types without failing the endpoint.
- After `checkout.session.completed`, confirm the session belongs to the expected customer/billing subject and that payment/subscription state is actually complete before unlocking access.

## Entitlements

- Enforce paid access on the server from local billing state.
- Do not trust client UI state, query params, or unsigned cookies as proof of subscription.
- Define downgrade behavior explicitly: immediate, period end, or grace period.

## Logging and output

- Log event IDs, customer IDs, and subscription IDs when needed for support.
- Do not log secret keys, webhook secrets, full card data, or raw authorization headers.

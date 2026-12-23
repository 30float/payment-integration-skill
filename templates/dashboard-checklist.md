# Stripe Dashboard Checklist

## Account and keys
- Confirm Stripe account exists
- Confirm test mode secret key is available
- Confirm publishable key is available if needed by the app
- Keep secret keys and restricted keys on the server only
- Prefer a restricted key with the minimum permissions the integration needs
- Keep test-mode and live-mode keys separate
- Never put secret keys in client-visible config such as `NEXT_PUBLIC_*`

## Products and prices
- Create product(s)
- Create monthly and/or yearly recurring price(s)
- Record the resulting Stripe price IDs in server-side plan config
- Do not let the client choose an arbitrary price ID or amount

## Checkout / Portal
- Confirm success URL is built from the trusted application origin
- Confirm cancel URL is built from the trusted application origin
- Confirm Customer Portal return URL is built from the trusted application origin
- Enable or configure Customer Portal settings as needed

## Webhooks
- Create webhook endpoint in Stripe
- Add required events
- Store the webhook signing secret in app env vars
- Use a different signing secret for test and live endpoints
- Verify endpoint path matches the implementation plan
- Confirm the handler verifies signatures against the raw request body

## Final verification
- Run a test checkout
- Confirm webhook delivery
- Confirm local billing sync
- Confirm billing portal access

# Example: Next.js + Prisma + Stripe Subscriptions

## Scenario

A Next.js app uses Prisma with Postgres. It has user accounts and a settings area. The founder wants a single paid plan and wants a plan-first recommendation before any coding starts.

## What the agent should detect

- Next.js app
- Prisma schema and migration flow
- likely user-centric billing model
- no or minimal existing payment traces

## Recommended direction

- classify as **in-scope**
- recommend **user-based billing** unless the product model reveals shared workspace access
- create a centralized plan/price config
- add authenticated server-side checkout session creation
- resolve the Stripe price ID on the server from centralized plan config
- add authenticated server-side billing portal session creation
- build success, cancel, and portal return URLs from a trusted application origin
- verify webhooks against the raw request body and sync customer/subscription state idempotently

## Planning emphasis

The agent should produce a concrete implementation plan before making schema or route changes.

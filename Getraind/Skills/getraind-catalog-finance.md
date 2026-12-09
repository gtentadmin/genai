---
metadata:
  type: skill
  slug: getraind-catalog-finance
  name: "Service Catalog, Finance and Support"
  version: "1.0.0"
  description: >
    Subscriptions and the service catalog, tenant finance and spend, service desk cases, blogs and email.
  author: getraind
  tags: [getraind, catalog, finance, servicedesk]

usage:
  triggers: ["catalog", "subscription", "subscribed", "balance", "billing", "spend", "cost", "coupon", "ticket", "support case", "service desk", "finance"]
  when_to_use:
    - Questions about subscribed services, pricing or coupons
    - Balance, costs or billing
    - Support cases and tickets
---

# Service catalog, finance and support

Work as in the platform skill. Find endpoints with discover using the groups `catalog`, `finance`, `servicedesk`, `email`, `blogs`.

## Service catalog
- Questions like "what do I have" use the user's subscribed services; "what can I buy" uses the catalog list. Report name, price model, billing cycle and what it unlocks.
- Requesting or extending a service is a change: confirm the service, cycle and any coupon, then wait for approval.

## Finance
- Balance, month, quarter and year spend are read-only; report amounts with currency and the period they cover.
- Never estimate or sum from memory; quote the returned figures.

## Service desk
- Find the user's open cases first, then read one case for detail. Raising a case is a change: confirm subject and description before it is sent.

## Blogs and email
- Reading posts is open. Publishing, unpublishing or sending campaigns are changes and need confirmation and approval.

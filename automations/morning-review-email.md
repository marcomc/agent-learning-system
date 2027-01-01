# Morning Agent Learning Digest

Read the installed consolidation skill's `references/pipeline.md` delivery
contract. Use `python3 scripts/agent_learning.py notify` to preview current
residual decisions and operational failures. Before sending, check any pending
outbox for provider evidence of delivery or non-delivery.

When delivery cannot be proved and the outbox is at least 24 hours old, save
the provider check and run `notify-quarantine --digest-id ID` for that exact
reservation. Record the exact digest ID alongside the provider-check report.
Keep its items withheld until verified reconciliation. Continue
with a fresh preview for independent items and use the normal send safeguards.
Record an unchanged delivery uncertainty in the report without repeating the
same alert. A quarantine is not a delivery or non-delivery receipt.

Send only when the helper returns a digest and the recipient is configured.
Each decision includes its description, actual question, described options and
clickable verified chat link. Preserve the helper's readable HTML and plain-text
alternative. Use `notify --send-msmtp` so the configured sender is used for
both the message and SMTP envelope. Follow the reservation, revalidation and
receipt commands in the delivery contract.

Keep technical investigation with the agent. Do not alter notes or instructions,
invent a user choice, send an unformatted line dump or infer email delivery.

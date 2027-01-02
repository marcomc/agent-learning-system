# Noon Agent Learning Consolidation

Read `automations/consolidation.md` and the installed consolidation skill's
`references/pipeline.md` before changing state. Verify the configured store identity and both queue
directories before `pipeline-begin` or any command that can create them.
Leave missing queues unresolved. Follow that complete workflow
in the configured repository and shared project chat. Start new scheduled runs
with `pipeline-begin --run-id ID --runner noon --goal-mode scheduled`; save the
required `pipeline-goal-attempt` marker before creating a new native Goal.

After starting the run, use the bounded discovery and checkpoint procedure in
`automations/consolidation.md`, including when the inbox is empty. Capture any
required `prepare-run` analysis in a private file and inspect only bounded
relevant groups. Check every note for actionable
evidence, explicit user decisions and related notes. Retain a separate outcome
for each note. Recover unreadable sources where possible and continue with the
readable notes.

Keep the configured grouped-review threshold. It lets related observations
accumulate for comparison. When grouped review is due, compare notes that
share a mechanism, instruction owner or evidence that can clarify the lesson
across notes. Keep unrelated notes independent. Below the threshold, act on
lessons that already have enough evidence. Let context-dependent notes wait
for corroboration. Record what observation or evidence is missing, and revisit
the note when related evidence arrives or grouped review is due.
If a single unchecked note has sufficient evidence but cannot meet the
autonomous finalization requirements, record that specific blocker. Use any
applicable supported path for an explicit user decision. Do not add an
unrelated note to manufacture a review cohort.

- Extract the reusable lesson about agent behavior. Integrate missing guidance
  into the owning `AGENTS.md` or skill, verify the instruction and its
  distribution, and finalize the note with current integration evidence.
- If current instructions already cover the behavior, verify that coverage and
  archive the note through the normal finalization path.
- For each remaining note, record the specific blocker, the evidence and the
  next action in the issue ledger and report. Distinguish investigations from
  decisions that require the user. An open product defect does not block
  integration of a supported behavioral lesson. Keep product code out of this
  review.

Before finishing, reconcile every initial Needs Review note against its
verified finalization or recorded blocker. Recheck current Needs Review and
pass a current residual review receipt to the report and scheduled Goal seal
when pending notes remain. This records the specific blocker even when a note
is waiting for more context. If an unreadable or changed source cannot be
reassessed, report it explicitly and keep the run partial. Apply the shared
workflow's integration checks and Goal completion rules.

# Agent Learning System Instructions

Follow `$HOME/AGENTS.md` for the canonical user-wide policy.

Additional repository rules:

- Before finishing a consolidation run, compare every residual decision with
  its persisted source-linked issue and current source and target hashes. Resolve
  missing or stale issue evidence before closing the run; retain the existing
  Goal seal as the independent final check.
- Before instruction promotion, apply the consolidation skill's
  `references/coherence.md`: review the whole affected contract with proportionate
  independent coverage and retain current semantic and distribution proof.

- When changing note finalization or movement, reject sources outside the
  configured learning store and cover the negative path with a test.
- Keep shared examples and prompt files publication-safe: use placeholders for
  local repo paths, user emails, home directories, and private vault locations.
- Run installer validation before writing user config or replacing installed
  skill paths, so failed checks do not leave a partial local install.

## Release Backlog and Worktrees

Automation and personalized instruction updates accumulate in the main checkout
between releases. Treat existing staged, unstaged and untracked project work as
release candidates; classify by provenance, dependencies and authorization, not
by age or whether it originated in the current chat.

- Inventory and snapshot file contents, hashes, branches, worktree owners and
  active consumers before editing. Compare concurrent branches from their merge
  base; an older baseline does not imply intentional deletions.
- Reconcile the complete authorized backlog into one sibling release worktree.
  Record every item's destination or exclusion reason; preserve untracked files,
  unique commits and required evidence. Verify editor discovery before handoff.
- Before source cleanup, recheck hashes and activity, prove reviewed coverage,
  and verify that installed tools and automations no longer require the old
  checkout contents. Preserve open-PR or active worktrees; retire only verified
  redundant copies through Git after retaining required recovery evidence.
- Prepare release metadata after reconciliation and validation. Present the
  candidate for review; commits and remote publication require user authorization.

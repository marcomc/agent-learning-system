# Historical integration targets across worktrees

An archived note keeps its original concrete routing target. To review an
unchanged target that moved between worktrees of the same Git repository, add an
explicit entry to the integration manifest's `relocations` array. This is a
coverage proof, not a change to the note or a publication claim.

Each entry contains `note_id`, absolute `source` and `target`, absolute
`source_root`, `target_root` and `common_dir`, exact `source_head` and
`target_head`, and `note`, `snapshot` and `prior_receipt` objects containing
absolute `path` and SHA-256 `sha256` fields. The note and prior receipt must be
the ones recorded in the learning store. The snapshot must independently match
the old target's hash in that receipt and the candidate's current bytes.

Both paths must have the same repository-relative name, be tracked in registered
worktrees with the same Git common directory, and remain within their worktrees.
The candidate must be an explicit reviewed coherence target. The verifier rejects
missing or changed evidence, circular snapshots, untracked or escaped paths,
changed Git identities, and ambiguous mappings. It rechecks these conditions
while recording and during subsequent integration audits. If historical proof is
missing, retain the issue for separate review.

When the successor differs, an explicit version 2 mapping may instead describe
the reviewed change. Add `schema_version: 2`, `relation: semantic-successor`,
the current `target_sha256`, and `note_impacts` covering every note in the
historical receipt. Each impact identifies the archived note and its hash,
recorded prevention and detection targets, a `preserved` or `updated`
disposition, and a rationale. Include all those note IDs in the new manifest.
Use a separate proposal for each historical receipt and its complete note group.
The coherence review must use council review, with the target marked `refine`
and `before` referencing the exact historical snapshot. Every mapping for the
same receipt must agree on impacts. Changes to any note or its routing invalidate
the group receipt until reviewed again. Add a mapping for each note that routes
to the shared historical target. Retain unresolved impacts for review.

Use `coherence-proposal`, obtain the required independent review for the exact
proposal, then run `integration-check`, `integration-record`, and a scoped
`integration-audit --require-verified`. Retain the old receipt as provenance.

When a previously recorded relocation later needs a semantic successor, retain
the original source, snapshot, prior receipt, note and worktree identities in
the successor mapping. The current receipt must contain exactly one matching
earlier mapping, a coherent reviewed proposal, current independent review
reports and the corresponding verified target hash. Shared review reports are
checked once per receipt and re-read after the group. A changed or ambiguous
lineage is rejected; review and record the
new successor normally, including all notes in the original receipt group.

## Retired worktrees with a Git preimage

When the historical worktree no longer exists, a version 3 mapping can prove a
reviewed semantic successor without recreating that worktree. Use
`relation: retired-git-semantic-successor` and replace `source_head` with
`source_commit`, the full commit ID containing the historical file in the
target repository. `source_root` is the canonical former worktree root and must
remain absent and unregistered. The source and target must have the same
repository-relative path. The current target remains a registered worktree with
the specified common directory and exact `target_head`.

Retain an independent snapshot of the historical bytes. A snapshot recovered
from the pinned Git object is acceptable when its SHA-256 also matches the
original receipt's file entry for the historical absolute path. This proves
content and receipt attribution without asserting the former worktree's HEAD.
The snapshot must match the regular Git blob at `source_commit`. The normal
version 2 council review, complete note impacts, routing bindings and current
target hash checks still apply. Missing Git objects, changed snapshots, a
reappearing source root or incomplete review evidence leave the issue open.

If the historical note group has since split across verified receipts, include
`receipt` in every version 3 `note_impacts` entry. Each value is the exact
`path` and `sha256` of that note's currently recorded receipt. The receipts
must be in the learning store, cover only notes from the original group, and
retain valid proposal and review evidence. The new council proposal still
accounts for the entire original group. Recording binds all notes to one new
receipt under the state lock. Changed state or evidence requires a fresh review.

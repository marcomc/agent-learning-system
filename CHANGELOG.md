# Changelog

All notable changes to this project are documented in this file.

The project follows semantic versioning.

## Unreleased

## [2.3.1] - 2027-01-02

### Fixed

- Align the noon prompt and consolidation skill references with bounded discovery
  and private preparation output, preventing full inventory emission.

## [2.3.0] - 2027-01-02

### Added

- Add bounded inventory pages with fingerprint validation for checkpointed consolidation.

### Changed

- Distinguish the saved pipeline cycle from the native Goal and document recovery
  when the inventory changes between pages.

## [2.2.5] - 2027-01-02

### Fixed

- Preserve exact historical run attribution when a later run processes a source
  explicitly left unassessed by an earlier partial run.

## [2.2.4] - 2027-01-02

### Fixed

- Support reviewed, archive-bound resolution of historical skill names while
  retaining original routing and verifying the owning skill and its copies.

## [2.2.3] - 2027-01-02

### Fixed

- Correlate native automation-run events with the exact successful start
  command when the desktop shell does not export a tool-call ID.

## [2.2.2] - 2027-01-02

### Fixed

- Normalize explicitly reviewed project-relative routing targets against the
  recorded project directory, retaining the original values and rejecting
  paths that escape the project.

## [2.2.1] - 2027-01-02

### Fixed

- Reconcile retired-target note groups split across verified historical receipts,
  binding each note's current receipt and its review evidence before recording
  a single new group receipt.

## [2.2.0] - 2027-01-01

### Added

- Verify reviewed semantic successors for retired worktrees using a pinned Git
  preimage and the original receipt, while retaining complete note-group and
  council-review requirements.

## [2.1.0] - 2027-01-01

### Added

- Support reviewed replacement of unresolved historical routing targets while
  retaining their original values in the archive and index.
- Quarantine unconfirmed notification reservations after 24 hours, retaining
  their evidence while allowing independent notes to be reported. Preserve
  notification coverage when aggregate items change or receipts arrive out of order.

### Fixed

- Stop installation if configuration value quoting fails.
- Accept a sentence period after a native Goal fingerprint without accepting
  identifier suffixes, and report blocked Goals with their recovery action.
- Resolve relative routing targets against the configured base.
- Clarify pending review and residual handling alongside inbox processing,
  including preservation of verified integration evidence when shared
  instruction targets change.

## [2.0.3] - 2026-11-26

### Fixed

- Preserve audit history when a previously audited duplicate instruction is retired. (audit-cohort-retirement)
- Keep installer rollback copies outside skill discovery and reject state paths that redirect them into the active skill directories. (rollback-discovery)
- Accept note-linked source references in ordinary scoped release assessments while preserving issue identity and protection checks. (scoped-note-identity)

## [2.0.2] - 2026-11-26

### Fixed

- Isolate validation from exported runtime settings so installer tests use fixtures even when the shell is configured for a live learning store. (validation-isolation)

## [2.0.1] - 2026-11-17

### Changed

- Mark both distributed learning skills with the Agent Learning System release
  version they come from.

### Fixed

- Group reassessment alerts into one digest section, show the first ten issues
  with their context and category counts, and retain one link per distinct chat.

## [2.0.0] - 2026-11-16

### Breaking

- Require `--goal-mode scheduled` or `--goal-mode manual` when starting a new
  pipeline run. Existing callers must choose the appropriate mode explicitly.

### Added

- Verify eligible historical note integrations against the release candidate
  before merge while retaining the original integration history.
- Assess independently reviewed unrelated audit, operational and review issues
  separately from candidate readiness, without reading their external files.
- Support evidence-bound candidate assessments for explicitly authorized audit
  and review deferrals, retaining open findings and strict default release checks.
- Preserve the recorded receipt chain when a relocated historical target later
  gains an independently reviewed semantic successor.
- Record and revalidate recovery evidence for interrupted runs without changing
  their historical outcomes or treating unknown runner attribution as known.
- Correlate bounded Codex heartbeat captures with the exact run-start command;
  retain `unknown` when correlation is unavailable, without blocking notes.
- Save Goal-attempt ownership before native creation so interrupted attempts
  are reconciled before another scheduled run; historical runs without a mode
  retain unknown provenance.
- Reconcile historical integration targets across worktrees with explicit,
  evidence-bound mappings and revalidation on later audits, including reviewed
  semantic successors for complete historical note groups. See
  [historical target relocation](docs/integration-target-relocation.md).
- Coordinate each scheduled consolidation with a native Goal bound to its
  initial inbox snapshot, including continuation, sealing and reconciliation of
  changed evidence before starting a new cycle.
- Audit integration receipts for an individual run or explicitly selected
  historical scope, retaining exact note attribution and incomplete outcomes.

### Changed

- Keep English notification alerts in fixed English and link to the original
  decision details, while detecting changed issues and runs for reminders.
- Assess receipt and release dependencies before changing shared instruction
  context, while keeping unrelated historical debt out of the inbox path.
- Group repeated audit findings across the same two files for shared assessment,
  preserving each finding and requiring revalidation when its context changes.
- Limit consolidation completion checks to issues related to the current run;
  retain unrelated findings as separate release-readiness work.
- Bound state, source and receipt reads so unavailable evidence remains
  retryable instead of indefinitely holding a consolidation lock.
- Keep explicitly authorized post-publication checks open while binding release
  readiness to their candidate version, checkout and current evidence.

### Fixed

- Require each pending joint-review decision to have a source-linked issue
  before sealing a Goal, and detect changes to those issues before completion.
- Allow audit-origin instruction changes to use coherence review without
  fabricating a source note, while preserving current issue, preimage, cohort
  and independent-review checks.
- Scan each instruction file once when audit roots include symbolic-link
  aliases, avoiding duplicate findings and unusable audit baselines.
- Compare complete wrapped dash-list rules and skip fenced examples, with a
  versioned reparse and explicit reconciliation of affected prior findings.
- Preserve structured evidence and legacy escape sequences when reading and
  rewriting learning-note metadata.
- Preserve native Goal completion results for cycle advancement when a later
  Goal lookup returns no active Goal.
- Preserve initial inbox identity, reconciliation issues and current receipt
  checks across retries and interrupted Goal transitions.
- Open automation chats through a browser-compatible link while preserving
  existing notification deduplication and a local application fallback.

## [1.3.1] - 2026-11-09

### Fixed

- Make the two-repository automation runbook independent of local checkout and
  project-scan directory layouts.
- Exclude local editor workspace files from version control.

## [1.3.0] - 2026-11-09

### Added

- Verified learning integration with owning-source coverage, complete installed
  skill parity and refreshed template consumers. Proposal-bound coherence review
  covers policy, retained behavior, routing and reading cost with proportionate
  independent review; current receipts gate consolidation completion.
- Inbox cohorts and bounded source discovery with explicit unavailable-source
  reporting. Completion requires recorded outcomes for every initial inbox note.
- Digest alerts for aged or undated inbox notes, an optional verified email sender,
  and a terminal fallback for opening Codex chat links.

### Changed

- Compact the consolidation entrypoint around shared review, routing and
  integration contracts while preserving source identities and operational gates.
- Require review and consumer verification for pending template handoffs,
  including already-applied outcomes and obsolete routing targets.
- Treat accumulated automation edits as release candidates; reconcile their
  provenance, concurrent worktrees and active consumers before source cleanup.
- Use the configured local mail sender for the morning review digest.

### Fixed

- Serialize learning-state updates with process-owned locks and fail completion
  when initial inbox discovery or integration evidence is incomplete.
- Reject inventory symlinks outside the configured learning store before reading
  content; keep unavailable sources explicit and notification fail-closed.
- Keep sample learning-store paths portable.

## [1.2.0] - 2026-10-27

### Added

- Coordinated consolidation cycles with integrated weekly discovery, persistent
  audit findings, scoped post-verification and recoverable run outcomes.
- Readable HTML/plain-text decision digests with described options, verified
  local chat links, seven-day reminder suppression and delivery receipts.
- File-backed Codex automation prompts and setup guidance for shared task chats,
  including a post-audit release workflow requiring user approval and merge.
- Idempotent terminal capture by project, source run and lesson family, retaining
  separate recurrence evidence across runs, rejecting conflicting retries and
  recovering interrupted note/index commits without duplicate captures.
- Proposed/applied learning state with target and verification-artifact hashes;
  consolidation verifies already-applied coverage instead of repeating it.
- Audit snapshots and changed-target comparisons with size deltas, explicitly
  separate from semantic approval and check-effectiveness assessment.
- Shared validation entrypoint used by installer and versioned GitHub Actions,
  with concurrency, negative-path, archival and audit regressions.
- Optional independent Retro/Auto Learn comparison and bounded weekly process
  maintenance without adding an automatic review gate or retrospective loop.

### Fixed

- Revalidate every finalization source while locked, preventing concurrent
  callers from recreating a note already moved by another finalizer.
- Reject queue/archive directories resolving outside the configured store,
  including directory-symlink source and destination escapes.
- Atomically replace finalization content and journal note/state commits for
  recovery after process interruption. Surface unfinished commits in preparation
  output and reject completion reports until they are reconciled.

## [1.1.0] - 2026-10-26

### Added

- Joint review discovery at eight pending notes by default, with configurable
  trigger, cohort fingerprints, context hints and explicit human precedence.
- Opt-in instruction-only autonomous resolution with source/target hash
  receipts, technical/covered classifications and auditable archive metadata.
- Regressions for threshold boundaries, stale or foreign evidence, unresolved
  choices, protected human decisions and installer preflight failures.
- Document the four-project agent ecosystem, source-ownership contract,
  installation boundaries, architecture weak points, and phased improvements.

### Fixed

- Require per-note residual evidence before reporting a due autonomous Joint
  Review complete; reject missing coverage, unfinalized technical decisions and
  stale target snapshots. Reassess dirty/untracked instruction overlap within
  the same run instead of carrying blanket deferrals forward.
- Recognize project `docs/agent-procedures.md` as an instruction target only
  when the project's root `AGENTS.md` explicitly loads that path.
- Correct the automation validation example to use plain `prepare-run`, which
  already emits JSON.

## [1.0.0] - 2026-06-06

### Added in 1.0.0

- Composable learning architecture documentation for routing lessons into
  global, atom, project-local, skill-prevention, and detection targets.
- Routing metadata for captured and finalized learning notes, including lesson
  family, scope, prevention targets, detection targets, template upstream
  status, recurrence classification, and routing rationale.
- `--enforce-routing` validation for promoted lessons, including detection-only
  routes that require a detection target.
- `summarize-runs` reporting for recurrence, missing routing, queue counts, and
  duplicate-after-prevention metrics.
- `create-template-draft` for clean, draft-first handoffs into the agent
  template repository.
- AI-agent runbook and prompt source for installing the full two-repository
  auto-learning automation pipeline.
- Tests for routing enforcement, recurrence metrics, concurrent state updates,
  transactional finalization, and template draft privacy handling.

### Changed in 1.0.0

- Consolidation skills and automations now require routing-aware finalization
  and distinguish prevention targets from detection targets.
- State persistence now uses locked atomic updates and validates state before
  moving notes out of the queue.

### Fixed in 1.0.0

- Prevented notes from being archived when state update or state loading fails.
- Rejected blank routing rationales when routing enforcement is enabled.
- Rejected blocked or unsanitized template draft creation.
- Restricted `summarize-runs --since` to `YYYY-MM-DD` date filtering.

## [0.1.0] - 2026-05-19

### Added

- Initial local Agent Learning System.
- `record-agent-learning` skill for writing reusable session learnings into the
  Obsidian inbox.
- `consolidate-agent-learnings` skill for processing inbox and reviewed notes,
  promoting reusable lessons, archiving processed notes, and writing reports.
- `scripts/agent_learning.py` helper for store initialization, note capture,
  consolidation preparation, note finalization, report writing, notification,
  and privacy scanning.
- Explicit `record-agent-learning` hook mode for detecting local review skills
  and adding an idempotent learning-capture hook only when requested.
- Repository source synchronization for hook mode when installed skills are
  copied locally instead of symlinked from their source repository.
- Filesystem-backed learning store configuration where `AGENT_LEARNING_DIR`
  names the base directory and `AGENT_LEARNING_STORE_NAME` names the generated
  `AI Agent Learnings` folder.
- Installer for config generation, learning store initialization, copy-based
  skill installation, Codex skill mirrors, automation records, and local
  validation.
- Codex automation prompt files for midnight consolidation, noon
  consolidation, and morning review email.
- Unit tests covering note capture, review decisions, finalization, and
  outside-store rejection.
- README documentation with Mermaid diagrams for install, note lifecycle, and
  hooked review-skill, and scheduled automation flows.
- Repository-local agent guidance in `AGENTS.md`.

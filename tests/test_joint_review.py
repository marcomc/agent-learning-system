from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts/agent_learning.py"
spec = importlib.util.spec_from_file_location("joint_review_test", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class JointReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.base = self.directory / "learnings"
        self.base.mkdir()
        self.config = self.directory / "config.env"
        self.set_policy()
        self.root = Path(self.run_helper("init-store").stdout.strip())
        self.target = self.directory / "project" / "AGENTS.md"
        self.target.parent.mkdir()
        self.target.write_text("# Project\n\n- Validate the bounded failure path.\n")

    def set_policy(self, enabled: str = "1", threshold: str = "8") -> None:
        self.config.write_text(
            f'AGENT_LEARNING_DIR="{self.base}"\n'
            f'AGENT_LEARNING_AUTONOMOUS_REVIEW="{enabled}"\n'
            f'AGENT_LEARNING_REVIEW_GROUP_THRESHOLD="{threshold}"\n'
        )

    def run_helper(self, *args: str, check: bool = True):
        env = {k: v for k, v in os.environ.items() if not k.startswith("AGENT_LEARNING_")}
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--config", str(self.config), *args],
            capture_output=True, text=True, check=check, env=env,
        )

    def note(self, name: str, checked: str = "") -> Path:
        path = self.root / "needs-review" / f"{name}.md"
        body = f"# {name}\n\nObserved bounded failure and corroborated fix.\n\n{module.REVIEW_BLOCK}"
        if checked:
            for label in checked.split(","):
                body = body.replace(f"- [ ] {label}:", f"- [x] {label}:")
        module.write_note(path, {
            "id": name, "status": "needs-review", "project_path": str(self.target.parent),
            "lesson_family": "bounded-failure-path",
        }, body)
        return path

    def receipt(self, notes: list[Path]) -> tuple[Path, dict]:
        snapshots = [{"id": p.stem, "path": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in notes]
        data = {
            "version": 1, "scope": "instructions-only", "sources": snapshots,
            "decisions": [{
                "note_id": p.stem, "classification": "technical", "rationale": "Corroborated bounded fix; instruction validated.",
                "evidence_refs": [n.stem for n in notes], "open_choices": [],
                "targets": [{"path": str(self.target), "sha256": hashlib.sha256(self.target.read_bytes()).hexdigest()}],
            } for p in notes],
        }
        path = self.root / "reports" / "joint.json"
        path.write_text(json.dumps(data))
        return path, data

    def finalize(
        self,
        note: Path,
        receipt: Path,
        check: bool = True,
        routing_target: str | None = None,
        include_routing_target: bool = True,
    ):
        args = [
            "finalize-note", "--file", str(note), "--status", "processed",
            "--rationale", "Corroborated and covered by current instruction.",
            "--review-evidence", str(receipt), "--scope", "project-local",
            "--lesson-family", "bounded-failure-path",
            "--routing-rationale", "Owning project loads verified rule.", "--enforce-routing",
        ]
        if include_routing_target:
            args.extend(["--prevention-target", routing_target or str(self.target)])
        return self.run_helper(
            *args,
            check=check,
        )

    def assert_refused(
        self,
        note: Path,
        receipt: Path,
        message: str = "",
        routing_target: str | None = None,
        include_routing_target: bool = True,
    ) -> None:
        before = note.read_bytes()
        result = self.finalize(
            note, receipt, check=False, routing_target=routing_target,
            include_routing_target=include_routing_target,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        if message:
            self.assertIn(message, result.stderr)
        self.assertEqual(note.read_bytes(), before)
        self.assertNotIn(note.stem, module.load_state(self.root)["processed"])

    def test_prepare_batch_rejects_missing_queue(self) -> None:
        (self.root / "inbox").rmdir()
        self.assertEqual(self.run_helper("prepare-batch", check=False).returncode, 2)

    def test_prepare_batch_is_bounded_stable_and_rejects_changed_inventory(self) -> None:
        for number in range(6):
            self.note(f"batch-{number}")
        first = json.loads(self.run_helper("prepare-batch", "--limit", "2").stdout)
        again = json.loads(self.run_helper("prepare-batch", "--limit", "2").stdout)
        self.assertEqual(first, again)
        self.assertEqual(len(first["notes"]), 2)
        self.assertEqual(first["native_goal_status"], "unknown")
        second = json.loads(self.run_helper("prepare-batch", "--limit", "2", "--offset", "2",
                                            "--snapshot", first["snapshot"]).stdout)
        self.assertNotEqual(first["notes"], second["notes"])
        self.note("new-arrival")
        self.assertEqual(self.run_helper("prepare-batch", "--offset", "2", "--snapshot",
                                         first["snapshot"], check=False).returncode, 2)
        self.assertEqual(self.run_helper("prepare-batch", "--limit", "9", check=False).returncode, 2)

    def test_threshold_boundary_and_human_precedence(self) -> None:
        self.config.write_text(f'AGENT_LEARNING_DIR="{self.base}"\nAGENT_LEARNING_AUTONOMOUS_REVIEW="1"\n')
        for number in range(7):
            self.note(f"note-{number}")
        self.note("approved", "Approve")
        first = json.loads(self.run_helper("prepare-run").stdout)["review_analysis"]
        self.assertFalse(first["group_review_due"])
        self.assertEqual(first["pending_count"], 7)
        self.note("ambiguous", "Approve,Reject")
        second = json.loads(self.run_helper("prepare-run").stdout)["review_analysis"]
        self.assertTrue(second["group_review_due"])
        self.assertEqual(second["group_threshold"], 8)
        self.assertEqual(len(second["autonomous_candidates"]), 7)
        self.assertEqual(set(second["human_precedence"]), {"approved", "ambiguous"})
        self.assertNotEqual(first["fingerprint"], second["fingerprint"])
        self.assertEqual(len(second["candidate_contexts"]), 1)
        repeated = json.loads(self.run_helper("prepare-run").stdout)["review_analysis"]
        self.assertEqual(second["fingerprint"], repeated["fingerprint"])

    def test_existing_project_aliases_share_one_context(self) -> None:
        first, second = self.note("a"), self.note("b")
        alias = self.directory / "old-project-name"
        alias.symlink_to(self.target.parent, target_is_directory=True)
        text = second.read_text().replace(str(self.target.parent), str(alias))
        second.write_text(text)
        analysis = json.loads(self.run_helper("prepare-run").stdout)["review_analysis"]
        self.assertEqual(len(analysis["candidate_contexts"]), 1)
        self.assertEqual(set(analysis["candidate_contexts"][0]["note_ids"]), {first.stem, second.stem})

    def test_existing_implementation_target_needs_current_receipt_evidence(self) -> None:
        first, second = self.note("a"), self.note("b")
        implementation = self.target.parent / "helper.py"
        implementation.write_text("# existing prevention implementation\n")
        fm, body = module.read_note(first)
        fm["prevention_targets"] = json.dumps([str(implementation)])
        module.write_note(first, fm, body)
        receipt, data = self.receipt([first, second])
        self.assert_refused(first, receipt, "Concrete routing targets")
        data["decisions"][0]["implementation_evidence"] = [{
            "path": str(implementation), "sha256": hashlib.sha256(implementation.read_bytes()).hexdigest()
        }]
        receipt.write_text(json.dumps(data))
        implementation.write_text("# changed after assessment\n")
        self.assert_refused(first, receipt, "implementation evidence")
        implementation.write_text("# existing prevention implementation\n")
        self.finalize(first, receipt)
        self.assertEqual(module.load_state(self.root)["processed"]["a"]["status"], "processed")

    def test_implementation_evidence_cannot_authorize_new_or_outside_targets(self) -> None:
        first, second = self.note("a"), self.note("b")
        outside = self.directory / "outside.py"
        outside.write_text("# unrelated\n")
        receipt, data = self.receipt([first, second])
        data["decisions"][0]["implementation_evidence"] = [{
            "path": str(outside), "sha256": hashlib.sha256(outside.read_bytes()).hexdigest()
        }]
        receipt.write_text(json.dumps(data))
        self.assert_refused(first, receipt, "implementation evidence")
        result = self.run_helper(
            "finalize-note", "--file", str(outside), "--status", "processed",
            "--rationale", "must reject external source", check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(outside.read_text(), "# unrelated\n")

    def test_due_queue_cannot_be_reported_complete_without_review(self) -> None:
        self.set_policy(threshold="2")
        self.note("a")
        self.note("b")
        result = self.run_helper("write-report", "--run-id", "unchecked", "--summary", "Completed.", check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("--review-evidence", result.stderr)
        self.assertFalse((self.root / "reports" / "unchecked.md").exists())

    def test_pending_review_report_requires_complete_scoped_residuals(self) -> None:
        self.set_policy(threshold="2")
        notes = [self.note("a"), self.note("b")]
        receipt, original = self.receipt(notes)
        for data in (original, {**original, "decisions": original["decisions"][:1]}):
            receipt.write_text(json.dumps(data))
            result = self.run_helper("write-report", "--summary", "Deferred.", "--review-evidence", str(receipt), check=False)
            self.assertEqual(result.returncode, 2, result.stderr)
        data = copy.deepcopy(original)
        for decision in data["decisions"]:
            decision.update(classification="investigate", rationale="Project is dirty.")
        receipt.write_text(json.dumps(data))
        result = self.run_helper("write-report", "--summary", "Deferred.", "--review-evidence", str(receipt), check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        for decision in data["decisions"]:
            decision["blocker"] = {"overlap": "Existing retry rule conflicts with the proposed source boundary.",
                                   "next_action": "Reconcile the two exact instruction clauses."}
        receipt.write_text(json.dumps(data))
        report = Path(self.run_helper("write-report", "--summary", "Scoped residuals.", "--review-evidence", str(receipt)).stdout.strip())
        self.assertIn("investigate: 2", report.read_text())
        self.target.write_text(self.target.read_text() + "\nNew target evidence.\n")
        result = self.run_helper("write-report", "--summary", "Reuse.", "--review-evidence", str(receipt), check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Stale", result.stderr)

    def test_pending_review_report_preserves_human_choices_and_snapshot_identity(self) -> None:
        self.set_policy(threshold="2")
        notes = [self.note("a"), self.note("b", "Approve,Reject")]
        receipt, data = self.receipt(notes)
        for decision in data["decisions"]:
            decision.update(classification="needs-user", open_choices=["Choose the operational boundary."], targets=[])
        receipt.write_text(json.dumps(data))
        report = Path(self.run_helper("write-report", "--summary", "Human decisions remain.", "--review-evidence", str(receipt)).stdout.strip())
        self.assertIn("needs-user: 2", report.read_text())
        self.assertTrue(all(n.exists() for n in notes))
        notes[0].write_text(notes[0].read_text() + "\nNew evidence.\n")
        result = self.run_helper("write-report", "--summary", "Stale.", "--review-evidence", str(receipt), check=False)
        self.assertEqual(result.returncode, 2, result.stderr)

    def test_pending_review_report_rejects_foreign_evidence(self) -> None:
        self.set_policy(threshold="2")
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        foreign = self.directory / "foreign.json"
        foreign.write_bytes(receipt.read_bytes())
        result = self.run_helper("write-report", "--summary", "Foreign.", "--review-evidence", str(foreign), check=False)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("configured reports", result.stderr)

    def test_threshold_override_and_invalid_configuration(self) -> None:
        self.set_policy(threshold="2")
        self.note("a")
        self.note("b")
        self.assertTrue(json.loads(self.run_helper("prepare-run").stdout)["review_analysis"]["group_review_due"])
        for enabled, threshold in (("yes", "8"), ("1", "0"), ("1", "-1"), ("1", "many")):
            with self.subTest(enabled=enabled, threshold=threshold):
                self.set_policy(enabled, threshold)
                self.assertEqual(self.run_helper("prepare-run", check=False).returncode, 2)

    def test_cohort_can_resolve_before_threshold_without_fabricating_human_approval(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        data["decisions"][1]["classification"] = "already-covered"
        receipt.write_text(json.dumps(data))
        first = Path(self.finalize(notes[0], receipt).stdout.strip())
        second = Path(self.finalize(notes[1], receipt).stdout.strip())
        for path in (first, second):
            fm, body = module.read_note(path)
            self.assertEqual(fm["review_authority"], "autonomous-instructions")
            self.assertEqual(module.checkbox_decision(body)[0], "pending")
            self.assertTrue(path.is_relative_to(self.root / "processed"))
            self.assertEqual(fm["status"], "processed")
        self.assertEqual(module.load_state(self.root)["processed"]["b"]["review_classification"], "already-covered")

    def test_default_manual_mode_refuses_receipt(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, _ = self.receipt(notes)
        self.config.write_text(f'AGENT_LEARNING_DIR="{self.base}"\n')
        self.assert_refused(notes[0], receipt, "explicit")

    def test_human_decisions_cannot_be_overridden(self) -> None:
        for selected in ("Approve", "Retry", "Reject", "Approve,Reject"):
            with self.subTest(selected=selected):
                notes = [self.note("a", selected), self.note("b")]
                receipt, _ = self.receipt(notes)
                self.assert_refused(notes[0], receipt, "precedence")

    def test_unresolved_or_non_technical_decisions_are_not_archived(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, original = self.receipt(notes)
        for classification, choices in (("needs-user", []), ("investigate", []), ("technical", ["Choose policy"]), ("technical", None)):
            with self.subTest(classification=classification, choices=choices):
                data = copy.deepcopy(original)
                data["decisions"][0].update(classification=classification, open_choices=choices)
                receipt.write_text(json.dumps(data))
                self.assert_refused(notes[0], receipt)

    def test_stale_source_and_target_are_rejected(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, _ = self.receipt(notes)
        notes[1].write_text(notes[1].read_text() + "\nNew contradictory evidence.\n")
        self.assert_refused(notes[0], receipt, "Stale")
        receipt, _ = self.receipt(notes)
        self.target.write_text(self.target.read_text() + "\nChanged target.\n")
        self.assert_refused(notes[0], receipt, "Stale instruction")

    def test_foreign_source_snapshots_and_current_source_are_rejected(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        foreign = self.directory / "foreign.md"
        foreign.write_bytes(notes[1].read_bytes())
        data["sources"][1].update(path=str(foreign), sha256=hashlib.sha256(foreign.read_bytes()).hexdigest())
        receipt.write_text(json.dumps(data))
        self.assert_refused(notes[0], receipt, "outside")
        self.assert_refused(foreign, receipt, "outside learning store")

    def test_non_instruction_target_and_foreign_receipt_are_rejected(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        code = self.directory / "app.py"
        code.write_text("print('not an instruction')\n")
        data["decisions"][0]["targets"] = [{"path": str(code), "sha256": hashlib.sha256(code.read_bytes()).hexdigest()}]
        receipt.write_text(json.dumps(data))
        self.assert_refused(notes[0], receipt, "instruction Markdown")
        outside = self.directory / "outside.json"
        outside.write_bytes(receipt.read_bytes())
        self.assert_refused(notes[0], outside, "inside configured reports")

    def test_concrete_routing_target_must_match_receipt(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        other = self.directory / "other" / "AGENTS.md"
        other.parent.mkdir()
        other.write_text("# Other instruction\n")
        data["decisions"][0]["targets"] = [{"path": str(other), "sha256": hashlib.sha256(other.read_bytes()).hexdigest()}]
        receipt.write_text(json.dumps(data))
        relative_target = os.path.relpath(self.target, Path.cwd())
        for target in (
            str(self.target),
            relative_target,
            f"project-local:{relative_target}",
            "project-local:AGENTS.md",
        ):
            with self.subTest(target=target):
                self.assert_refused(notes[0], receipt, "Concrete routing targets", target)

    def test_relative_concrete_routing_target_matches_receipt(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, _ = self.receipt(notes)
        relative_target = os.path.relpath(self.target, Path.cwd())

        result = self.finalize(notes[0], receipt, routing_target=relative_target)

        archived = Path(result.stdout.strip())
        frontmatter, _body = module.read_note(archived)
        self.assertEqual(module.parse_json_list(frontmatter["prevention_targets"]), [relative_target])

    def test_reviewed_project_relative_target_is_bound_to_project_and_preserved(self) -> None:
        note, sibling = self.note("relative"), self.note("sibling")
        front, body = module.read_note(note)
        front["prevention_targets"] = json.dumps(["AGENTS.md", "project-local:bounded-rule"])
        module.write_note(note, front, body)
        receipt, _ = self.receipt([note, sibling])
        args = ("finalize-note", "--file", str(note), "--status", "processed", "--rationale", "Reviewed.",
                "--review-evidence", str(receipt), "--enforce-routing", "--scope", "project-local",
                "--routing-rationale", "Verified project owner.", "--normalize-project-relative-target", "AGENTS.md")
        result = self.run_helper(*args, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        archived, _ = module.read_note(Path(result.stdout.strip()))
        self.assertEqual(json.loads(archived["prevention_targets"]), [str(self.target.resolve()), "project-local:bounded-rule"])
        changes = {"prevention_targets": [{"original": "AGENTS.md", "canonical": str(self.target.resolve())}]}
        self.assertEqual(json.loads(archived["project_relative_normalization"]), changes)
        self.assertEqual(module.load_state(self.root)["processed"]["relative"]["project_relative_normalization"], changes)

    def test_project_relative_normalization_rejects_escape_and_unreviewed_sources(self) -> None:
        note, sibling = self.note("unsafe"), self.note("sibling")
        outside = self.directory / "outside.md"
        outside.write_text("# Outside\n")
        (self.target.parent / "link.md").symlink_to(outside)
        front, body = module.read_note(note)
        front["prevention_targets"] = json.dumps(["link.md", "../outside.md"])
        module.write_note(note, front, body)
        receipt, _ = self.receipt([note, sibling])
        foreign = self.directory / "foreign.md"
        foreign.write_bytes(note.read_bytes())
        for source, value, reviewed in ((note, "link.md", True), (note, "../outside.md", True),
                                         (note, "link.md", False), (foreign, "link.md", True)):
            args = ["finalize-note", "--file", str(source), "--status", "processed", "--rationale", "Reviewed.",
                    "--enforce-routing", "--scope", "project-local", "--routing-rationale", "Verify.",
                    "--normalize-project-relative-target", value]
            if reviewed:
                args.extend(("--review-evidence", str(receipt)))
            before = source.read_bytes()
            result = self.run_helper(*args, check=False)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(source.read_bytes(), before)

    def test_project_relative_implementation_evidence_uses_recorded_project(self) -> None:
        note, sibling = self.note("implementation"), self.note("sibling")
        script = self.target.parent / "scripts" / "check.py"
        script.parent.mkdir()
        script.write_text("assert True\n")
        front, body = module.read_note(note)
        front["detection_targets"] = json.dumps(["scripts/check.py"])
        module.write_note(note, front, body)
        receipt, data = self.receipt([note, sibling])
        data["decisions"][0]["implementation_evidence"] = [
            {"path": str(script.resolve()), "sha256": hashlib.sha256(script.read_bytes()).hexdigest()}]
        receipt.write_text(json.dumps(data))
        result = self.run_helper("finalize-note", "--file", str(note), "--status", "processed",
            "--rationale", "Reviewed implementation.", "--review-evidence", str(receipt), "--enforce-routing",
            "--scope", "skill-detection", "--routing-rationale", "Verified project check.",
            "--prevention-target", str(self.target), "--normalize-project-relative-target", "scripts/check.py")
        archived, _ = module.read_note(Path(result.stdout.strip()))
        self.assertEqual(json.loads(archived["detection_targets"]), [str(script.resolve())])

    def test_legacy_routing_migration_keeps_original_values_in_the_archive(self) -> None:
        note, sibling = self.note("a"), self.note("b")
        frontmatter, body = module.read_note(note)
        legacy = "missing.py with historical rationale"
        frontmatter["prevention_targets"] = json.dumps([legacy, "project-local:learning-system"])
        frontmatter["detection_targets"] = json.dumps(["legacy-skill"])
        module.write_note(note, frontmatter, body)
        receipt, _ = self.receipt([note, sibling])

        args = (
            "finalize-note", "--file", str(note), "--status", "processed",
            "--rationale", "Replace invalid historical targets with reviewed guidance.",
            "--review-evidence", str(receipt), "--enforce-routing",
            "--scope", "skill-prevention", "--routing-rationale", "Verified instruction owner.",
            "--prevention-target", str(self.target), "--detection-target", str(self.target),
            "--drop-legacy-prevention-target", legacy, "--drop-legacy-detection-target", "legacy-skill",
        )
        result = self.run_helper(*args)
        archived, _ = module.read_note(Path(result.stdout.strip()))
        self.assertEqual(json.loads(archived["prevention_targets"]), [
            "project-local:learning-system", str(self.target),
        ])
        self.assertEqual(json.loads(archived["detection_targets"]), [str(self.target)])
        removed = {"prevention_targets": [legacy], "detection_targets": ["legacy-skill"]}
        self.assertEqual(json.loads(archived["legacy_routing_removed"]), removed)
        self.assertEqual(module.load_state(self.root)["processed"]["a"]["legacy_routing_removed"], removed)

    def test_legacy_routing_migration_rejects_unsafe_replacements_and_sources(self) -> None:
        note, sibling = self.note("a"), self.note("b")
        frontmatter, body = module.read_note(note)
        missing = "old-skill"
        frontmatter["prevention_targets"] = json.dumps([missing, str(self.target), "AGENTS.md"])
        module.write_note(note, frontmatter, body)
        receipt, _ = self.receipt([note, sibling])
        foreign = self.directory / "foreign.md"
        foreign.write_bytes(note.read_bytes())
        unreviewed = self.target.parent / "CLAUDE.md"
        unreviewed.write_text("# Unreviewed instruction\n")
        arguments = (
            "finalize-note", "--status", "processed", "--rationale", "Legacy target correction.",
            "--enforce-routing", "--scope", "skill-prevention", "--routing-rationale", "Verify owner.",
        )
        for source, legacy, replacement, with_receipt, expected in (
            (note, missing, self.target, False, "reviewed finalization"),
            (note, str(self.target), self.target, True, "recorded unresolved"),
            (note, "AGENTS.md", self.target, True, "recorded unresolved"),
            (note, "unknown", self.target, True, "recorded unresolved"),
            (note, missing, None, True, "explicit replacement"),
            (note, missing, unreviewed, True, "Concrete routing targets"),
            (foreign, missing, self.target, True, "outside learning store"),
        ):
            with self.subTest(expected=expected):
                before = source.read_bytes()
                options = ["--file", str(source), "--drop-legacy-prevention-target", legacy]
                if replacement:
                    options.extend(("--prevention-target", str(replacement)))
                if with_receipt:
                    options.extend(("--review-evidence", str(receipt)))
                result = self.run_helper(*arguments, *options, check=False)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(expected, result.stderr)
                self.assertEqual(source.read_bytes(), before)

    def test_extensionless_logical_target_scheme_remains_supported(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, _ = self.receipt(notes)

        result = self.finalize(notes[0], receipt, routing_target="project-local:learning-system")

        archived = Path(result.stdout.strip())
        frontmatter, _body = module.read_note(archived)
        self.assertEqual(
            module.parse_json_list(frontmatter["prevention_targets"]),
            ["project-local:learning-system"],
        )

    def test_concrete_frontmatter_target_must_match_receipt(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, data = self.receipt(notes)
        other = self.directory / "other" / "AGENTS.md"
        other.parent.mkdir()
        other.write_text("# Other instruction\n")
        frontmatter, body = module.read_note(notes[0])
        frontmatter["prevention_targets"] = json.dumps([str(other)])
        module.write_note(notes[0], frontmatter, body)
        data["sources"][0]["sha256"] = hashlib.sha256(notes[0].read_bytes()).hexdigest()
        receipt.write_text(json.dumps(data))

        self.assert_refused(
            notes[0], receipt, "Concrete routing targets", include_routing_target=False
        )

    def test_project_agent_procedures_require_a_loaded_root_pointer(self) -> None:
        root_instruction = self.target
        procedure = self.target.parent / "docs" / "agent-procedures.md"
        procedure.parent.mkdir()
        procedure.write_text("# Agent procedures\n\n- Preserve approved scope during technical recovery.\n")
        self.target = procedure
        notes = [self.note("a"), self.note("b")]
        receipt, _ = self.receipt(notes)
        self.assert_refused(notes[0], receipt, "instruction Markdown")
        root_instruction.write_text("# Project\n\nRead `docs/agent-procedures.md` before dispatch or recovery.\n")
        self.finalize(notes[0], receipt)
        self.finalize(notes[1], receipt)

    def test_missing_archived_evidence_and_malformed_receipts_fail_closed(self) -> None:
        notes = [self.note("a"), self.note("b")]
        receipt, original = self.receipt(notes)
        notes[1].unlink()
        self.assert_refused(notes[0], receipt, "missing")
        notes[1] = self.note("b")
        mutations = [
            {"scope": "application-code"}, {"sources": original["sources"][:1]},
            {"sources": [original["sources"][0], original["sources"][0]]},
            {"decisions": []},
        ]
        for change in mutations:
            with self.subTest(change=change):
                data = copy.deepcopy(original)
                data.update(change)
                receipt.write_text(json.dumps(data))
                self.assert_refused(notes[0], receipt)

    def test_installer_failure_preserves_existing_config_and_skills(self) -> None:
        config_dir = self.directory / "xdg" / "agent-learning-system"
        config_dir.mkdir(parents=True)
        sentinel = config_dir / "config.env"
        sentinel.write_text("existing-config\n")
        bins = self.directory / "bin"
        bins.mkdir()
        validator = bins / "markdownlint"
        validator.write_text("#!/bin/sh\nexit 42\n")
        validator.chmod(0o755)
        env = dict(os.environ, XDG_CONFIG_HOME=str(config_dir.parent), PATH=str(bins) + os.pathsep + os.environ["PATH"])
        for args, expected in ((["--review-group-threshold", "0"], 2), (["--autonomous-review"], 42)):
            result = subprocess.run(["bash", str(REPO / "install.sh"), "--dir", str(self.base), "--skip-automations", *args], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertEqual(sentinel.read_text(), "existing-config\n")

    def test_installer_validation_does_not_inherit_live_learning_configuration(self) -> None:
        bins = self.directory / "validation-bin"
        bins.mkdir()
        for tool in ("markdownlint", "shellcheck"):
            stub = bins / tool
            stub.write_text("#!/bin/sh\nexit 0\n")
            stub.chmod(0o755)
        fixture = self.directory / "validation-repo"
        (fixture / "scripts").mkdir(parents=True)
        (fixture / "tests").mkdir()
        for script in ("install.sh", "scripts/check.sh"):
            (fixture / script).write_bytes((REPO / script).read_bytes())
        (fixture / "tests/test_environment.py").write_text(
            "import os, unittest\n"
            "class ValidationEnvironmentTests(unittest.TestCase):\n"
            "    def test_isolation(self):\n"
            "        self.assertFalse(any(key.startswith(('AGENT_LEARNING_', 'CODEX_')) "
            "for key in os.environ))\n"
            "        self.assertEqual(os.environ['VALIDATION_CANARY'], 'present')\n"
        )
        env = {
            **os.environ,
            "PATH": str(bins) + os.pathsep + os.environ["PATH"],
            "AGENT_LEARNING_DIR": str(self.base),
            "AGENT_LEARNING_EMAIL": "live@example.invalid",
            "AGENT_LEARNING_EMAIL_PROVIDER": "msmtp",
            "CODEX_THREAD_ID": "live-thread",
            "VALIDATION_CANARY": "present",
        }
        result = subprocess.run(
            ["bash", str(fixture / "install.sh"), "--validate-only"],
            env=env, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ran 1 test", result.stderr)

    def test_installer_keeps_rollback_copies_outside_skill_discovery(self) -> None:
        fixture = self.directory / "install-repo"
        scripts = fixture / "scripts"
        scripts.mkdir(parents=True)
        (fixture / "install.sh").write_bytes((REPO / "install.sh").read_bytes())
        (scripts / "check.sh").write_text("exit 0\n")
        (scripts / "agent_learning.py").write_text("raise SystemExit(0)\n")

        operator_home = self.directory / "installer-home"
        agent_skills = operator_home / ".agents" / "skills"
        codex_skills = operator_home / ".codex" / "skills"
        names = ("record-agent-learning", "consolidate-agent-learnings")
        original = {}
        for name in names:
            shipped = fixture / "skills" / name
            shipped.mkdir(parents=True)
            (shipped / "SKILL.md").write_text("released content")
            for root, content in ((agent_skills, "previous agent"), (codex_skills, "previous Codex")):
                dest = root / name
                dest.mkdir(parents=True)
                (dest / "SKILL.md").write_text(content)
                original[str(dest)] = content

        env = {key: value for key, value in os.environ.items() if not key.startswith("AGENT_LEARNING_")}
        env.update(HOME=str(operator_home), XDG_CONFIG_HOME=str(operator_home / ".config"))
        command = [
            "bash", str(fixture / "install.sh"), "--dir", str(self.base), "--skip-automations",
        ]
        backup_root = operator_home / ".local/state/agent-learning-system/skill-backups"
        backup_root.parent.mkdir(parents=True)
        for discovery in (agent_skills, codex_skills / "nested"):
            backup_root.symlink_to(discovery)
            result = subprocess.run(command, env=env, text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside active skill discovery", result.stderr)
            self.assertFalse((operator_home / ".config/agent-learning-system/config.env").exists())
            for destination, content in original.items():
                self.assertEqual((Path(destination) / "SKILL.md").read_text(), content)
            backup_root.unlink()
        for _ in range(2):
            result = subprocess.run(command, env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for root in (agent_skills, codex_skills):
                self.assertEqual({path.name for path in root.iterdir()}, set(names))
            for name in names:
                self.assertEqual((agent_skills / name / "SKILL.md").read_text(), "released content")
                self.assertEqual((codex_skills / name).resolve(), (agent_skills / name).resolve())

        backup_contents = [entry.read_text() for entry in backup_root.rglob("SKILL.md")]
        self.assertCountEqual(backup_contents, [*original.values(), "released content", "released content"])


if __name__ == "__main__":
    unittest.main()

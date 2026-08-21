from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skill" / "agent-memory" / "scripts" / "agent_memory.py"
SPEC = importlib.util.spec_from_file_location("agent_memory_integration", SCRIPT)
assert SPEC and SPEC.loader
agent_memory = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = agent_memory
SPEC.loader.exec_module(agent_memory)


@unittest.skipUnless(os.environ.get("AGENT_MEMORY_INTEGRATION") == "1", "set AGENT_MEMORY_INTEGRATION=1")
class ObsidianIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = agent_memory.load_config()
        self.client = agent_memory.ObsidianClient(self.config)
        stem = f"integration-{os.getpid()}-{int(time.time())}"
        self.relative = f"inbox/{stem}.md"
        self.path = agent_memory.memory_relative_note(self.config, self.relative)
        self.base_path = agent_memory.join_vault_path(self.config.memory_folder, "inbox", f"{stem}.base")
        self.repo = SCRIPT.parents[3]
        self.info = agent_memory.project_info(self.repo, self.config)
        self.closeout_relative = f"integration/{stem}.md"
        self.closeout_path = agent_memory.join_vault_path(self.info.project_folder, self.closeout_relative)
        self.migration_project = tempfile.TemporaryDirectory(prefix="agent-memory-migration-")
        migration_root = Path(self.migration_project.name)
        subprocess.run(["git", "init", "-q", str(migration_root)], check=True)
        subprocess.run(
            [
                "git",
                "-C",
                str(migration_root),
                "remote",
                "add",
                "origin",
                f"git@github.com:example/{stem}.git",
            ],
            check=True,
        )
        self.migration_info = agent_memory.project_info(migration_root, self.config)
        self.migration_path = agent_memory.join_vault_path(
            self.migration_info.project_folder, "legacy/schema-zero.md"
        )

    def tearDown(self) -> None:
        paths = json.dumps(
            [self.path, self.base_path, self.closeout_path, self.migration_path], ensure_ascii=False
        )
        code = f"""(async()=>{{for(const p of {paths}){{const f=app.vault.getAbstractFileByPath(p);if(f)await app.vault.delete(f,true)}}return JSON.stringify({{ok:true}})}})()"""
        try:
            self.client.eval_json(code)
        except agent_memory.AgentMemoryError:
            pass
        self.migration_project.cleanup()

    def payload(self, content: str) -> Path:
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False)
        with handle:
            handle.write(content)
        return Path(handle.name)

    def test_doctor_reports_healthy_real_cli_connection(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "doctor",
                "--cwd",
                str(self.repo),
                "--json",
            ],
            text=True,
            capture_output=True,
            timeout=120,
            check=False,
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""), result.stdout)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["code"], "DOCTOR_OK")
        self.assertTrue(envelope["ok"])
        self.assertNotIn("diagnosis", envelope["data"])

    def test_native_create_atomic_update_and_stale_rejection(self) -> None:
        self.assertEqual(self.client.path_kind(self.config.memory_folder), "folder")

        first = "---\ntype: fact\nstate: active\ntrust: runtime-verified\n---\n\nIntegration v1.\n"
        first_path = self.payload(first)
        try:
            created = self.client.apply_write(self.path, first_path, None)
        finally:
            first_path.unlink(missing_ok=True)
        self.assertTrue(created.get("ok"), created)
        self.assertTrue(created.get("created"))
        snapshot = self.client.get_note(self.path)
        self.assertEqual(snapshot.content, first)
        self.assertEqual(snapshot.properties.get("type"), "fact")
        folder = str(Path(self.path).parent).replace("\\", "/")
        matches: list[str] = []
        for _ in range(20):
            matches = self.client.search_paths("Integration v1", folder, 10)
            if self.path in matches:
                break
            time.sleep(0.05)
        self.assertIn(self.path, matches)

        base_content = f'''filters:\n  and:\n    - 'file.ext == "md"'\n    - 'file.inFolder("{folder}")'\nviews:\n  - type: table\n    name: Active\n    order:\n      - file.path\n      - type\n'''
        base_path_json = json.dumps(self.base_path, ensure_ascii=False)
        base_content_json = json.dumps(base_content, ensure_ascii=False)
        create_base = f"""(async()=>{{await app.vault.create({base_path_json},{base_content_json});return JSON.stringify({{ok:true}})}})()"""
        self.assertTrue(self.client.eval_json(create_base).get("ok"))
        rows: list[dict[str, object]] = []
        for _ in range(20):
            result = self.client.run("base:query", f"path={self.base_path}", "view=Active", "format=json")
            rows = agent_memory.parse_json_list(result.stdout, "integration Base")
            if any(row.get("path") == self.path for row in rows if isinstance(row, dict)):
                break
            time.sleep(0.05)
        self.assertTrue(any(row.get("path") == self.path for row in rows if isinstance(row, dict)))

        second = first.replace("v1", "v2")
        second_path = self.payload(second)
        try:
            updated = self.client.apply_write(self.path, second_path, snapshot.file_hash)
            stale = self.client.apply_write(self.path, second_path, snapshot.file_hash)
        finally:
            second_path.unlink(missing_ok=True)
        self.assertTrue(updated.get("ok"), updated)
        self.assertEqual(stale.get("code"), "STALE_WRITE")
        self.assertEqual(self.client.get_note(self.path).content, second)

    def test_automatic_closeout_note_has_native_properties_and_fresh_evidence(self) -> None:
        change = {
            "target": "project",
            "path": self.closeout_relative,
            "title": "Synthetic closeout integration",
            "type": "fact",
            "authority": "descriptive",
            "trust": "repo-derived",
            "source": "code",
            "autoload": True,
            "evidence_paths": ["README.md"],
            "verified_by": [],
            "body": "The integration fixture is backed by the repository README.",
        }

        def run_closeout() -> subprocess.CompletedProcess[str]:
            handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False)
            with handle:
                json.dump({"schema_version": 1, "changes": [change]}, handle)
            try:
                return subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPT),
                        "closeout",
                        "--cwd",
                        str(self.repo),
                        "--manifest",
                        handle.name,
                        "--apply",
                    ],
                    cwd=self.repo,
                    text=True,
                    capture_output=True,
                    timeout=120,
                    check=False,
                )
            finally:
                Path(handle.name).unlink(missing_ok=True)

        created = run_closeout()
        self.assertEqual((created.returncode, created.stderr), (0, ""), created.stdout)
        self.assertIn("created: 1", created.stdout)
        snapshot = self.client.get_note(self.closeout_path)
        self.assertEqual(snapshot.properties.get("schema_version"), 1)
        self.assertEqual(snapshot.properties.get("managed_by"), "agent-memory")
        self.assertEqual(snapshot.properties.get("authority"), "descriptive")
        self.assertEqual(snapshot.properties.get("evidence_paths"), ["README.md"])
        self.assertEqual(agent_memory.note_freshness(snapshot, self.info).status, "fresh")

        change["body"] = "The updated integration fixture remains backed by the repository README."
        updated = run_closeout()
        self.assertEqual((updated.returncode, updated.stderr), (0, ""), updated.stdout)
        self.assertIn("updated: 1", updated.stdout)
        verified = self.client.get_note(self.closeout_path)
        self.assertIn("updated integration fixture", verified.content)
        self.assertEqual(agent_memory.note_freshness(verified, self.info).status, "fresh")

    def test_public_migrate_preserves_legacy_body_and_sets_native_schema_property(self) -> None:
        legacy = (
            "---\nmanaged_by: agent-memory\nauthority: descriptive\ntrust: repo-derived\n---\n\n"
            "Legacy integration body must remain exact.\n"
        )
        payload = self.payload(legacy)
        try:
            created = self.client.apply_write(self.migration_path, payload, None)
        finally:
            payload.unlink(missing_ok=True)
        self.assertTrue(created.get("ok"), created)
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "migrate",
                "--scope",
                "project",
                "--cwd",
                self.migration_project.name,
                "--apply",
                "--json",
            ],
            text=True,
            capture_output=True,
            timeout=120,
            check=False,
        )
        self.assertEqual((result.returncode, result.stderr), (0, ""), result.stdout)
        envelope = json.loads(result.stdout)
        self.assertEqual(envelope["code"], "MIGRATION_COMPLETE")
        self.assertEqual(envelope["data"]["migrated"], 1)
        migrated = self.client.get_note(self.migration_path)
        self.assertEqual(migrated.properties.get("schema_version"), 1)
        self.assertTrue(migrated.content.endswith("\nLegacy integration body must remain exact.\n"))

        repeat = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "migrate",
                "--scope",
                "project",
                "--cwd",
                self.migration_project.name,
                "--apply",
                "--json",
            ],
            text=True,
            capture_output=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(repeat.returncode, 0, repeat.stderr)
        self.assertEqual(json.loads(repeat.stdout)["data"]["skipped"], 1)


if __name__ == "__main__":
    unittest.main()

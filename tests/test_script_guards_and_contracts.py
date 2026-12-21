# ---
# title: tests/test_script_guards_and_contracts.py
# description: scripts/*.sh 6종의 사전검증·.DS_Store·TMPDIR·@argfile·SQL·grep rc2·snippets 옵션 행동 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 순환형 private 프로브가 실제 행동 테스트 스위트의 12개 변이 생존 공백(`M_R_PREVAL_SRC`,
#   `M_R_DS_STORE`, `M_R_TMPDIR`, `M_U_ATFILE`, `M_U_TMPDIR`, `M_T_SQL_QUOTE`, `M_T_SQL_ALLKW`,
#   `M_T_SQL_PERM`, `M_L_GREP_RC2`, `M_S_GREP_RC2`, `M_S_EXPLICIT_PATH`, `M_S_MISSING_VAL`)을
#   가리고 있었다. 각 보안·정확성·자원 경계 불변식을 실제 `unittest.TestCase` 행동 테스트로 승격해
#   회귀 및 실제 테스트 기반 변이 사살을 영구 보증한다.
#   출처: Papadakis et al. 2019 (DOI:10.1016/bs.adcom.2018.03.015),
#   OpenJDK JEP 330 (https://openjdk.org/jeps/330), ISO/IEC/IEEE 29119-4,
#   ISTQB CTFL v4.0.1 §4.3, 『유닛 테스팅 단위 테스트』 Ch.4,
#   『리팩터링 2판』 Ch.6(모듈 추출), 『클린 소프트웨어』(SRP),
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·8·11, PEP 257,
#   MITRE CWE-22/CWE-59/CWE-367, POSIX.1-2024 Ch.12.2, Google Shell Style Guide.
# [동작] 준비: 격리 임시 작업공간·TMPDIR·스텁 런타임 구성 → 실행: 6종 셸 스크립트의 사전검증·
#   경로 정규화·권한 오류·SQL 상태기계·grep 오류 전파·snippets 옵션/경로 우선순위 시나리오 실행 →
#   단언: 종료 코드·stderr 진단·파일 무변경·임시 파일 누수 0건 검증
# [확인] `python3 -B -m unittest tests/test_script_guards_and_contracts.py`, `pytest -p no:cacheprovider`,
#   `arch-fitness.py --strict tests`, `ruff check --no-cache tests`, `source-header lint --strict scripts tests` 통과.
# [한계] 권한 거부(`chmod 000` / `chmod 0555`) 검사는 비루트(`os.geteuid() != 0`) POSIX 환경에서 실측하며,
#   Java 실행 검증은 JEP 330 `@argfile` 감시 스텁 바이너리를 통해 결정론적으로 수행한다.
"""Real behavioral contract tests closing all 12 shell mutation survivor gaps."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

from tests.script_test_harness import (
    RunOptions,
    create_stub_command,
    execute_script,
)

EXIT_USAGE_ERROR = 2
EXIT_GREP_ERROR = 2
MODE_UNREADABLE = 0o000
MODE_READONLY_DIR = 0o555
MODE_REGULAR_FILE = 0o644
MODE_NORMAL_DIR = 0o755

ISOLATED_SQL_KEYWORD_SAMPLES: tuple[tuple[str, str], ...] = (
    ("SELECT", "SELECT 1;\n"),
    ("WITH", "WITH cte AS (1);\n"),
    ("CREATE", "CREATE TABLE items (id INT);\n"),
    ("INSERT", "INSERT INTO items (id) DEFAULT;\n"),
    ("UPDATE", "UPDATE items SET id = 2;\n"),
    ("DELETE", "DELETE FROM items;\n"),
    ("ALTER", "ALTER TABLE items RENAME TO items_v2;\n"),
    ("DROP", "DROP TABLE items;\n"),
    ("EXPLAIN", "EXPLAIN QUERY PLAN;\n"),
    ("PRAGMA", "PRAGMA journal_mode = WAL;\n"),
    ("VALUES", "VALUES (1, 2);\n"),
)


class TestResetGuardContracts(unittest.TestCase):
    """Verify reset.sh prevalidation atomicity, .DS_Store skipping, TMPDIR, and zsh ZERR cleanup."""

    def _seed_two_file_kata(self, workspace_dir: Path, kata_name: str) -> Path:
        kata_dir = workspace_dir / "practice" / kata_name
        skeleton_dir = kata_dir / ".skeleton"
        skeleton_dir.mkdir(parents=True)
        (skeleton_dir / "01_first.py").write_text("RESTORED = 1\n", encoding="utf-8")
        (kata_dir / "01_first.py").write_text("KEEP_USER_CODE\n", encoding="utf-8")
        return kata_dir

    def _assert_prevalidation_aborted_atomically(
        self,
        kata_dir: Path,
        workspace_dir: Path,
        temp_probe_dir: Path,
        expected_error_token: str,
    ) -> None:
        outcome = execute_script("reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir)
        self.assertEqual(outcome.returncode, 1, outcome.stderr)
        self.assertIn(expected_error_token, outcome.stderr)
        self.assertEqual(
            (kata_dir / "01_first.py").read_text(encoding="utf-8"),
            "KEEP_USER_CODE\n",
        )
        self.assertEqual(list(kata_dir.glob(".reset.*")), [])
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def test_reset_prevalidation_atomic_on_unreadable_symlink_and_dir_collision(
        self,
    ) -> None:
        """Verify reset.sh aborts before modifying earlier files on any prevalidation fault."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            if os.geteuid() != 0:
                unreadable_kata = self._seed_two_file_kata(workspace_dir, "preval_perm")
                locked_source = unreadable_kata / ".skeleton" / "02_second.py"
                locked_source.write_text("LOCKED = 2\n", encoding="utf-8")
                locked_source.chmod(MODE_UNREADABLE)
                try:
                    self._assert_prevalidation_aborted_atomically(
                        unreadable_kata, workspace_dir, temp_probe_dir, "권한 오류"
                    )
                finally:
                    locked_source.chmod(MODE_REGULAR_FILE)

            symlink_kata = self._seed_two_file_kata(workspace_dir, "preval_link")
            outside_secret = workspace_dir / "secret.txt"
            outside_secret.write_text("SECRET\n", encoding="utf-8")
            os.symlink(str(outside_secret), symlink_kata / ".skeleton" / "02_second.py")
            self._assert_prevalidation_aborted_atomically(
                symlink_kata, workspace_dir, temp_probe_dir, "보안 오류"
            )

            collision_kata = self._seed_two_file_kata(workspace_dir, "preval_dir")
            (collision_kata / ".skeleton" / "02_second.py").write_text(
                "COLLIDE = 3\n", encoding="utf-8"
            )
            (collision_kata / "02_second.py").mkdir()
            self._assert_prevalidation_aborted_atomically(
                collision_kata, workspace_dir, temp_probe_dir, "복원 오류"
            )

    def test_reset_skips_ds_store_in_prevalidation_and_restore(self) -> None:
        """Verify reset.sh ignores .DS_Store files during both prevalidation and restoration."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            clean_kata = workspace_dir / "practice" / "ds_clean"
            (clean_kata / ".skeleton").mkdir(parents=True)
            (clean_kata / ".skeleton" / "main.py").write_text("print('ok')\n", encoding="utf-8")
            (clean_kata / ".skeleton" / ".DS_Store").write_bytes(b"\x00\x00\x00\x01Bud1")
            clean_outcome = execute_script(
                "reset.sh", [str(clean_kata)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(clean_outcome.returncode, 0, clean_outcome.stderr)
            self.assertEqual(
                (clean_kata / "main.py").read_text(encoding="utf-8"), "print('ok')\n"
            )
            self.assertFalse((clean_kata / ".DS_Store").exists())

            blocked_ds_kata = workspace_dir / "practice" / "ds_preval"
            (blocked_ds_kata / ".skeleton").mkdir(parents=True)
            (blocked_ds_kata / ".skeleton" / "main.py").write_text(
                "print('preval_ok')\n", encoding="utf-8"
            )
            (blocked_ds_kata / ".DS_Store").mkdir()
            unreadable_ds = blocked_ds_kata / ".skeleton" / ".DS_Store"
            unreadable_ds.write_bytes(b"mac-finder-meta")
            if os.geteuid() != 0:
                unreadable_ds.chmod(MODE_UNREADABLE)
            try:
                preval_outcome = execute_script(
                    "reset.sh", [str(blocked_ds_kata)], workspace_dir, temp_probe_dir
                )
            finally:
                unreadable_ds.chmod(MODE_REGULAR_FILE)
            self.assertEqual(preval_outcome.returncode, 0, preval_outcome.stderr)
            self.assertTrue((blocked_ds_kata / ".DS_Store").is_dir())
            self.assertEqual(
                (blocked_ds_kata / "main.py").read_text(encoding="utf-8"),
                "print('preval_ok')\n",
            )
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_reset_valid_tmpdir_variants(
        self, workspace_dir: Path, kata_dir: Path
    ) -> None:
        relative_dir = workspace_dir / "rel_reset_tmp"
        dash_dir = workspace_dir / "-dash_reset_tmp"
        slash_dir = workspace_dir / "slash_reset_tmp"
        for temp_dir in (relative_dir, dash_dir, slash_dir):
            temp_dir.mkdir()

        variants = (
            ("rel_reset_tmp", relative_dir),
            ("-dash_reset_tmp", dash_dir),
            (f"{slash_dir}///", slash_dir),
        )
        for tmpdir_value, probe_dir in variants:
            (kata_dir / "main.py").write_text("DIRTY\n", encoding="utf-8")
            outcome = execute_script(
                "reset.sh",
                [str(kata_dir)],
                workspace_dir,
                probe_dir,
                RunOptions(tmpdir_override=tmpdir_value),
            )
            self.assertEqual(outcome.returncode, 0, f"{tmpdir_value}: {outcome.stderr}")
            self.assertEqual(
                (kata_dir / "main.py").read_text(encoding="utf-8"), "CLEAN\n"
            )
            self.assertEqual(os.listdir(probe_dir), [], f"temp leak for {tmpdir_value}")

    def test_reset_tmpdir_validation_and_normalization(self) -> None:
        """Verify reset.sh rejects missing or read-only TMPDIR and normalizes valid forms."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            kata_dir = workspace_dir / "practice" / "tmpdir_kata"
            (kata_dir / ".skeleton").mkdir(parents=True)
            (kata_dir / ".skeleton" / "main.py").write_text("CLEAN\n", encoding="utf-8")
            (kata_dir / "main.py").write_text("ORIGINAL\n", encoding="utf-8")

            missing_tmpdir = str(workspace_dir / "does_not_exist_tmpdir")
            missing_outcome = execute_script(
                "reset.sh",
                [str(kata_dir)],
                workspace_dir,
                workspace_dir,
                RunOptions(tmpdir_override=missing_tmpdir),
            )
            self.assertEqual(missing_outcome.returncode, 1)
            self.assertIn("임시 디렉터리 오류", missing_outcome.stderr)
            self.assertEqual(
                (kata_dir / "main.py").read_text(encoding="utf-8"), "ORIGINAL\n"
            )

            if os.geteuid() != 0:
                readonly_tmpdir = workspace_dir / "readonly_reset_tmp"
                readonly_tmpdir.mkdir()
                readonly_tmpdir.chmod(MODE_READONLY_DIR)
                try:
                    readonly_outcome = execute_script(
                        "reset.sh",
                        [str(kata_dir)],
                        workspace_dir,
                        readonly_tmpdir,
                        RunOptions(tmpdir_override=str(readonly_tmpdir)),
                    )
                finally:
                    readonly_tmpdir.chmod(MODE_NORMAL_DIR)
                self.assertNotEqual(readonly_outcome.returncode, 0)
                self.assertEqual(
                    (kata_dir / "main.py").read_text(encoding="utf-8"), "ORIGINAL\n"
                )

            self._assert_reset_valid_tmpdir_variants(workspace_dir, kata_dir)

    def test_reset_zsh_zerr_cleans_recursive_temp_files(self) -> None:
        """Verify reset.sh cleans recursive temp lists under /bin/zsh on set -e ZERR exit."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            stub_bin_dir = workspace_dir / "failing_sort_bin"
            create_stub_command(stub_bin_dir, "sort", "#!/usr/bin/env bash\nexit 1\n")
            kata_dir = workspace_dir / "practice" / "zsh_zerr_kata"
            (kata_dir / ".skeleton").mkdir(parents=True)
            (kata_dir / ".skeleton" / "main.py").write_text("x = 1\n", encoding="utf-8")
            shell_binary = "/bin/zsh" if os.access("/bin/zsh", os.X_OK) else "/bin/bash"
            outcome = execute_script(
                "reset.sh",
                ["practice"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(shell_binary=shell_binary, extra_bin=stub_bin_dir),
            )
            self.assertEqual(outcome.returncode, 1)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_confinement_vector_blocked(
        self,
        target_arg: str,
        victim_file: Path,
        workspace_dir: Path,
        temp_probe_dir: Path,
    ) -> None:
        outcome = execute_script("reset.sh", [target_arg], workspace_dir, temp_probe_dir)
        self.assertEqual(outcome.returncode, 1, f"{target_arg}: {outcome.stderr}")
        self.assertEqual(victim_file.read_text(encoding="utf-8"), "SAFE_DATA\n")
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def test_reset_symlink_and_workspace_confinement_guards(self) -> None:
        """Verify reset.sh blocks internal symlinks, sibling prefixes, and unreadable find errors."""
        with tempfile.TemporaryDirectory() as temp_root:
            base_dir = Path(temp_root)
            workspace_dir = base_dir / "workspace"
            temp_probe_dir = base_dir / "temp_probe"
            (workspace_dir / "practice").mkdir(parents=True)
            temp_probe_dir.mkdir()

            internal_templates = workspace_dir / "internal_templates"
            internal_templates.mkdir()
            (internal_templates / "leak.py").write_text("LEAK\n", encoding="utf-8")
            skel_link_kata = workspace_dir / "practice" / "internal_skel_link"
            skel_link_kata.mkdir()
            os.symlink(str(internal_templates), skel_link_kata / ".skeleton")
            skel_outcome = execute_script(
                "reset.sh", [str(skel_link_kata)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(skel_outcome.returncode, 1)
            self.assertFalse((skel_link_kata / "leak.py").exists())

            internal_parent = workspace_dir / "real_parent"
            (internal_parent / "sub_kata" / ".skeleton").mkdir(parents=True)
            (internal_parent / "sub_kata" / ".skeleton" / "main.py").write_text(
                "OVERWRITE\n", encoding="utf-8"
            )
            parent_victim = internal_parent / "sub_kata" / "main.py"
            parent_victim.write_text("SAFE_DATA\n", encoding="utf-8")
            os.symlink(str(internal_parent), workspace_dir / "practice" / "linked_parent")
            self._assert_confinement_vector_blocked(
                "practice/linked_parent", parent_victim, workspace_dir, temp_probe_dir
            )

            for external_name in ("outside_root", f"{workspace_dir.name}_evil"):
                ext_kata = base_dir / external_name / "kata"
                (ext_kata / ".skeleton").mkdir(parents=True)
                (ext_kata / ".skeleton" / "victim.txt").write_text("PWN\n", encoding="utf-8")
                ext_victim = ext_kata / "victim.txt"
                ext_victim.write_text("SAFE_DATA\n", encoding="utf-8")
                for attack_path in (str(ext_kata), f"../{external_name}/kata"):
                    self._assert_confinement_vector_blocked(
                        attack_path, ext_victim, workspace_dir, temp_probe_dir
                    )

            if os.geteuid() != 0:
                clean_root = workspace_dir / "clean_practice"
                locked_branch = clean_root / "locked_branch"
                locked_branch.mkdir(parents=True)
                locked_branch.chmod(MODE_UNREADABLE)
                try:
                    find_outcome = execute_script(
                        "reset.sh", ["clean_practice"], workspace_dir, temp_probe_dir
                    )
                finally:
                    locked_branch.chmod(MODE_NORMAL_DIR)
                self.assertEqual(find_outcome.returncode, 1)
                self.assertIn("탐색 오류", find_outcome.stderr)
                self.assertEqual(os.listdir(temp_probe_dir), [])


class TestRunAndTestGuardContracts(unittest.TestCase):
    """Verify run.sh/test.sh JEP 330 @argfile guards, TMPDIR validation, and SQL verifier edges."""

    def test_run_sh_java_atfile_and_leading_dash_protection(self) -> None:
        """Verify run.sh prefixes @-leading Java targets with ./ to block JEP 330 expansion."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            stub_bin_dir = workspace_dir / "java_guard_bin"
            create_stub_command(
                stub_bin_dir,
                "java",
                "#!/usr/bin/env bash\n"
                'case "$1" in @*|-*) exit 99 ;; esac\n'
                "printf 'JAVA_SAFE:%s|%s\\n' \"$1\" \"${2:-}\"\n",
            )
            (workspace_dir / "@demo.java").write_text("class Demo {}\n", encoding="utf-8")
            at_dir = workspace_dir / "@at_kata_dir"
            at_dir.mkdir()
            (at_dir / "main.java").write_text("class Main {}\n", encoding="utf-8")

            cases = (
                (["@demo.java", "arg1"], "JAVA_SAFE:./@demo.java|arg1\n"),
                (["./@demo.java", "arg2"], "JAVA_SAFE:./@demo.java|arg2\n"),
                (["@at_kata_dir", "arg3"], "JAVA_SAFE:./@at_kata_dir/main.java|arg3\n"),
            )
            for cli_args, expected_stdout in cases:
                outcome = execute_script(
                    "run.sh",
                    cli_args,
                    workspace_dir,
                    temp_probe_dir,
                    RunOptions(extra_bin=stub_bin_dir),
                )
                self.assertEqual(outcome.returncode, 0, f"{cli_args}: {outcome.stderr}")
                self.assertEqual(outcome.stdout, expected_stdout)

    def _create_native_tmpdir_clang_stub(self, stub_bin_dir: Path) -> None:
        create_stub_command(
            stub_bin_dir,
            "clang",
            "#!/usr/bin/env bash\n"
            'out_path=""\n'
            'while [ "$#" -gt 0 ]; do\n'
            '  if [ "$1" = "-o" ]; then out_path="$2"; shift 2; else shift; fi\n'
            "done\n"
            'printf \'#!/usr/bin/env bash\\nprintf "OUT:%%s\\\\n" "%s"\\n\' "$out_path" > "$out_path"\n'
            'chmod +x "$out_path"\n',
        )

    def _assert_native_tmpdir_rejected(
        self,
        script_name: str,
        kata_dir: Path,
        workspace_dir: Path,
        stub_bin_dir: Path,
    ) -> None:
        missing_tmpdir = str(workspace_dir / "nonexistent_native_tmp")
        missing_outcome = execute_script(
            script_name,
            [str(kata_dir)],
            workspace_dir,
            workspace_dir,
            RunOptions(extra_bin=stub_bin_dir, tmpdir_override=missing_tmpdir),
        )
        self.assertEqual(missing_outcome.returncode, 1, script_name)
        self.assertIn("임시 디렉터리 오류", missing_outcome.stderr)

        if os.geteuid() != 0:
            readonly_tmpdir = workspace_dir / f"readonly_{script_name}_tmp"
            readonly_tmpdir.mkdir()
            readonly_tmpdir.chmod(MODE_READONLY_DIR)
            try:
                readonly_outcome = execute_script(
                    script_name,
                    [str(kata_dir)],
                    workspace_dir,
                    readonly_tmpdir,
                    RunOptions(
                        extra_bin=stub_bin_dir,
                        tmpdir_override=str(readonly_tmpdir),
                    ),
                )
            finally:
                readonly_tmpdir.chmod(MODE_NORMAL_DIR)
            self.assertNotEqual(readonly_outcome.returncode, 0, script_name)

    def _assert_native_tmpdir_normalized(
        self,
        script_name: str,
        kata_dir: Path,
        workspace_dir: Path,
        stub_bin_dir: Path,
        expected_prefix: str,
    ) -> None:
        relative_dir = workspace_dir / f"rel_{script_name}_tmp"
        dash_dir = workspace_dir / f"-dash_{script_name}_tmp"
        slash_dir = workspace_dir / f"slash_{script_name}_tmp"
        for temp_dir in (relative_dir, dash_dir, slash_dir):
            temp_dir.mkdir()

        variants = (
            (relative_dir.name, relative_dir),
            (f"./{dash_dir.name}", dash_dir),
            (f"{slash_dir}///", slash_dir),
        )
        for tmpdir_value, probe_dir in variants:
            outcome = execute_script(
                script_name,
                [str(kata_dir)],
                workspace_dir,
                probe_dir,
                RunOptions(extra_bin=stub_bin_dir, tmpdir_override=tmpdir_value),
            )
            self.assertEqual(
                outcome.returncode, 0, f"{script_name} {tmpdir_value}: {outcome.stderr}"
            )
            output_path = outcome.stdout.strip()
            self.assertTrue(output_path.startswith("OUT:"), output_path)
            binary_path = output_path[4:]
            self.assertNotIn("//", binary_path)
            self.assertEqual(Path(binary_path).parent.parent.resolve(), probe_dir.resolve())
            self.assertTrue(
                Path(binary_path).parent.name.startswith(expected_prefix),
                f"expected prefix {expected_prefix!r} in {binary_path!r}",
            )
            self.assertEqual(os.listdir(probe_dir), [])

    def test_run_and_test_sh_tmpdir_validation_and_normalization(self) -> None:
        """Verify run.sh and test.sh enforce valid TMPDIR paths and normalize edge forms."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            stub_bin_dir = workspace_dir / "clang_stub_bin"
            self._create_native_tmpdir_clang_stub(stub_bin_dir)
            kata_dir = workspace_dir / "practice" / "native_tmpdir"
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.c").write_text("int main(void){return 0;}\n", encoding="utf-8")
            (kata_dir / "test.c").write_text("int main(void){return 0;}\n", encoding="utf-8")
            for script_name, expected_prefix in (
                ("run.sh", "kata-run."),
                ("test.sh", "kata-test."),
            ):
                self._assert_native_tmpdir_rejected(
                    script_name, kata_dir, workspace_dir, stub_bin_dir
                )
                self._assert_native_tmpdir_normalized(
                    script_name, kata_dir, workspace_dir, stub_bin_dir, expected_prefix
                )

    def test_test_sh_sql_single_quote_literal_preservation(self) -> None:
        """Verify test.sh preserves single-quoted SQL literals while stripping real comments."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "sql_quotes"
            kata_dir.mkdir(parents=True)

            valid_sql_samples = (
                "'--' SELECT 1;\n",
                "'/*' SELECT 1;\n",
                "'it''s /* -- literal' SELECT 1;\n",
                "foo/*comment*/SELECT 1;\n",
            )
            for sql_payload in valid_sql_samples:
                (kata_dir / "test.sql").write_text(sql_payload, encoding="utf-8")
                outcome = execute_script(
                    "test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                )
                self.assertEqual(outcome.returncode, 0, f"rejected valid SQL: {sql_payload!r}")

            invalid_sql_samples = (
                "'closed' -- SELECT 1;\n",
                "'closed' /* SELECT 1; */\n",
                "'it''s' /* SELECT 1; */\n",
            )
            for sql_payload in invalid_sql_samples:
                (kata_dir / "test.sql").write_text(sql_payload, encoding="utf-8")
                outcome = execute_script(
                    "test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                )
                self.assertEqual(
                    outcome.returncode, 1, f"accepted commented SQL: {sql_payload!r}"
                )

    def test_test_sh_sql_all_eleven_keywords_isolated_and_case_insensitive(self) -> None:
        """Verify test.sh accepts each of the 11 SQL keywords in isolation regardless of case."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "sql_keywords"
            kata_dir.mkdir(parents=True)

            for keyword_name, sql_statement in ISOLATED_SQL_KEYWORD_SAMPLES:
                for variant_sql in (sql_statement, sql_statement.lower()):
                    (kata_dir / "test.sql").write_text(variant_sql, encoding="utf-8")
                    outcome = execute_script(
                        "test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                    )
                    self.assertEqual(
                        outcome.returncode,
                        0,
                        f"SQL keyword {keyword_name} failed for {variant_sql!r}: {outcome.stderr}",
                    )

    def test_test_sh_sql_unreadable_file_reports_permission_error(self) -> None:
        """Verify test.sh emits an explicit permission diagnostic for unreadable test.sql."""
        if os.geteuid() == 0:
            self.skipTest("permission denial test requires non-root user")
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "sql_perm"
            kata_dir.mkdir(parents=True)
            sql_file = kata_dir / "test.sql"
            sql_file.write_text("SELECT 1;\n", encoding="utf-8")
            sql_file.chmod(MODE_UNREADABLE)
            try:
                outcome = execute_script(
                    "test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                )
            finally:
                sql_file.chmod(MODE_REGULAR_FILE)
            self.assertEqual(outcome.returncode, 1)
            self.assertIn("권한 오류", outcome.stderr)
            self.assertNotIn("SQL test failed", outcome.stderr)


class TestLocateAndSnippetsGuardContracts(unittest.TestCase):
    """Verify locate.sh/snippets.sh grep rc>=2 propagation, explicit --path, and missing values."""

    def test_locate_sh_grep_rc2_propagation_and_newline_rejection(self) -> None:
        """Verify locate.sh exits 0 on no-match, propagates grep rc>=2, and rejects newlines."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            practice_dir = workspace_dir / "practice"
            practice_dir.mkdir()
            (practice_dir / "ok.txt").write_text("FOUND_TOKEN\n", encoding="utf-8")

            nomatch_outcome = execute_script(
                "locate.sh", ["NO_SUCH_TOKEN_XYZ"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(nomatch_outcome.returncode, 0)
            self.assertEqual(nomatch_outcome.stdout, "")

            newline_outcome = execute_script(
                "locate.sh", ["line1\nline2"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(newline_outcome.returncode, EXIT_USAGE_ERROR)
            self.assertNotEqual(newline_outcome.stderr.strip(), "")

            if os.geteuid() != 0:
                locked_file = practice_dir / "locked.txt"
                locked_file.write_text("FOUND_TOKEN\n", encoding="utf-8")
                locked_file.chmod(MODE_UNREADABLE)
                try:
                    rc2_outcome = execute_script(
                        "locate.sh", ["FOUND_TOKEN"], workspace_dir, temp_probe_dir
                    )
                finally:
                    locked_file.chmod(MODE_REGULAR_FILE)
                self.assertEqual(rc2_outcome.returncode, EXIT_GREP_ERROR)

    def test_snippets_sh_grep_rc2_propagation_and_binary_skip(self) -> None:
        """Verify snippets.sh exits 0 on no-match, skips binary files, and propagates grep rc>=2."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            tips_dir = workspace_dir / "tips"
            tips_dir.mkdir()
            (tips_dir / "img.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00@snippet\x00")

            binary_outcome = execute_script(
                "snippets.sh", ["@snippet"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(binary_outcome.returncode, 0)
            self.assertEqual(binary_outcome.stdout, "")
            self.assertNotIn("Binary file", binary_outcome.stdout)

            if os.geteuid() != 0:
                locked_tip = tips_dir / "locked.md"
                locked_tip.write_text("@snippet hidden\n", encoding="utf-8")
                locked_tip.chmod(MODE_UNREADABLE)
                try:
                    rc2_outcome = execute_script(
                        "snippets.sh", ["@snippet"], workspace_dir, temp_probe_dir
                    )
                finally:
                    locked_tip.chmod(MODE_REGULAR_FILE)
                self.assertEqual(rc2_outcome.returncode, EXIT_GREP_ERROR)

    def test_snippets_sh_explicit_path_precedence_over_track_root(self) -> None:
        """Verify snippets.sh honors explicit --path over FREERIDE_TRACK_ROOT without false positives."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            stub_bin_dir = workspace_dir / "stub_bin"
            create_stub_command(
                stub_bin_dir,
                "doctree",
                "#!/usr/bin/env bash\nprintf '%s\\n' \"$@\"\n",
            )
            env_track_root = str(workspace_dir / "env_track_root")
            delegation_cases = (
                (
                    ["--status"],
                    ["snippet", f"--path={env_track_root}", "--status"],
                ),
                (
                    ["--path", "/cli/override", "--status"],
                    ["snippet", "--path", "/cli/override", "--status"],
                ),
                (
                    ["--path=/cli/override", "--status"],
                    ["snippet", "--path=/cli/override", "--status"],
                ),
                (
                    ["--verify", "--path"],
                    ["snippet", f"--path={env_track_root}", "--verify", "--path"],
                ),
                (
                    ["--", "--path"],
                    ["snippet", f"--path={env_track_root}", "--", "--path"],
                ),
            )
            for cli_args, expected_lines in delegation_cases:
                outcome = execute_script(
                    "snippets.sh",
                    cli_args,
                    workspace_dir,
                    temp_probe_dir,
                    RunOptions(
                        extra_bin=stub_bin_dir,
                        extra_env={"FREERIDE_TRACK_ROOT": env_track_root},
                    ),
                )
                self.assertEqual(outcome.returncode, 0, f"{cli_args}: {outcome.stderr}")
                self.assertEqual(outcome.stdout.splitlines(), expected_lines, f"{cli_args}")

    def test_snippets_sh_missing_option_value_rejected_with_exit_2(self) -> None:
        """Verify snippets.sh rejects missing values for all 5 value-taking options with exit 2."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            stub_bin_dir = workspace_dir / "stub_bin"
            create_stub_command(
                stub_bin_dir,
                "doctree",
                "#!/usr/bin/env bash\nprintf '%s\\n' \"$@\"\n",
            )
            missing_value_cases = (
                ["--verify"],
                ["--reviewer"],
                ["--path"],
                ["--export", "--export-path"],
                ["--export-blog", "--export-blog-dir"],
            )
            for extra_bin in (None, stub_bin_dir):
                for cli_args in missing_value_cases:
                    outcome = execute_script(
                        "snippets.sh",
                        cli_args,
                        workspace_dir,
                        temp_probe_dir,
                        RunOptions(extra_bin=extra_bin),
                    )
                    self.assertEqual(
                        outcome.returncode,
                        EXIT_USAGE_ERROR,
                        f"expected exit 2 for {cli_args} (extra_bin={extra_bin})",
                    )
                    self.assertIn("값이 필요", outcome.stderr)

            trailing_unknown = execute_script(
                "snippets.sh",
                ["--verify", "demo_sym", "--unknown-flag"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(extra_bin=stub_bin_dir),
            )
            self.assertEqual(trailing_unknown.returncode, EXIT_USAGE_ERROR)

            dash_value_delegated = execute_script(
                "snippets.sh",
                ["--verify", "-dash_sym"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(extra_bin=stub_bin_dir),
            )
            self.assertEqual(dash_value_delegated.returncode, 0, dash_value_delegated.stderr)
            self.assertEqual(
                dash_value_delegated.stdout.splitlines(),
                ["snippet", "--verify", "-dash_sym"],
            )


if __name__ == "__main__":
    sys.exit(unittest.main())

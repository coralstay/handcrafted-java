# ---
# title: tests/test_stateful_and_pairwise.py
# description: scripts/*.sh 6종의 상태 기반 모델(Stateful) 및 NIST SP 800-142 2-way Pairwise 조합 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 2,509줄 God 테스트 모듈에서 상태 전이 모델 검증(Hypothesis RuleBasedStateMachine + stdlib 폴백)과
#   2-way Pairwise 직교 조합 검증을 단일 책임 모듈로 분리해 결합도(FF-06)와 가독성을 개선하고,
#   Pairwise run/test 행렬에 stdout·임시파일 무누수 오라클을 추가하며,
#   Python 3.9+ 호환 엄격 길이 검증 페어링(B905/PEP 618 대응)과 PEP 257 독스트링·비축약 명명을 적용한다.
#   출처: NIST SP 800-142(Practical Combinatorial Testing), ISTQB CTFL v4.0.1 §4.3,
#   『리팩터링 2판』 Ch.6(모듈 추출), 『클린 소프트웨어』(SRP), 『유닛 테스팅 단위 테스트』 Ch.4,
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·8·11, PEP 257, PEP 618, POSIX.1-2024,
#   ISO/IEC 25010:2023 Maintainability, Google Shell Style Guide.
# [동작] 입력: 상태 전이 명령 시퀀스 및 2-way 직교표 요인 목록 → 처리: 임시 작업공간에서 생성·오염·노트·초기화·실행
#   전이와 run/test·locate/snippets·reset 조합 행렬을 실행 →
#   출력: 모델 불변식, stdout 오라클 및 100% 2-way 커버리지 단언
# [확인] `python3 -B -m unittest tests/test_stateful_and_pairwise.py`, `pytest -p no:cacheprovider`,
#   `arch-fitness.py --strict tests`, `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] Java 실행은 격리 스텁 바이너리로 위임 검증하며 Pairwise 행렬은 2-way(t=2) 상호작용 결함을 목표로 한다.
"""Stateful workspace model tests and NIST SP 800-142 2-way pairwise matrix tests."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import itertools
import os
import random
import stat
import sys
import tempfile
import unittest
from collections.abc import Sequence
from pathlib import Path

from tests.script_test_harness import (
    RunOptions,
    ScriptOutcome,
    create_stub_command,
    execute_script,
)

MODE_SENTINEL_READWRITE = 0o600

try:
    from hypothesis import settings as hypothesis_settings
    from hypothesis import strategies as hypothesis_strategies
    from hypothesis.stateful import (
        RuleBasedStateMachine,
        invariant,
        rule,
        run_state_machine_as_test,
    )

    HAS_HYPOTHESIS = True
except ImportError:
    HAS_HYPOTHESIS = False


def _build_uncovered_pairs(
    level_lists: Sequence[Sequence[str]],
) -> set[tuple[int, str, int, str]]:
    uncovered: set[tuple[int, str, int, str]] = set()
    for left_index, right_index in itertools.combinations(range(len(level_lists)), 2):
        for left_value, right_value in itertools.product(
            level_lists[left_index], level_lists[right_index]
        ):
            uncovered.add((left_index, left_value, right_index, right_value))
    return uncovered


def _count_new_pairs(
    combination: tuple[str, ...], uncovered_pairs: set[tuple[int, str, int, str]]
) -> int:
    hits = 0
    for left_index in range(len(combination)):
        for right_index in range(left_index + 1, len(combination)):
            if (
                left_index,
                combination[left_index],
                right_index,
                combination[right_index],
            ) in uncovered_pairs:
                hits += 1
    return hits


def _discard_covered_pairs(
    combination: tuple[str, ...], uncovered_pairs: set[tuple[int, str, int, str]]
) -> None:
    for left_index in range(len(combination)):
        for right_index in range(left_index + 1, len(combination)):
            uncovered_pairs.discard(
                (
                    left_index,
                    combination[left_index],
                    right_index,
                    combination[right_index],
                )
            )


def _build_factor_row(
    factor_names: Sequence[str], selected_values: Sequence[str]
) -> dict[str, str]:
    if len(factor_names) != len(selected_values):
        raise ValueError("factor_names and selected_values must have equal length")
    return {
        factor_name: selected_values[factor_index]
        for factor_index, factor_name in enumerate(factor_names)
    }


def generate_pairwise_matrix(
    factors: Sequence[tuple[str, Sequence[str]]],
) -> list[dict[str, str]]:
    """Build a 2-way covering array via greedy NIST SP 800-142 pair selection."""
    factor_names = [name for name, _ in factors]
    level_lists = [list(levels) for _, levels in factors]
    uncovered_pairs = _build_uncovered_pairs(level_lists)
    all_candidates = list(itertools.product(*level_lists))
    selected_rows: list[dict[str, str]] = []
    while uncovered_pairs:
        best_tuple = max(
            all_candidates,
            key=lambda combo: _count_new_pairs(combo, uncovered_pairs),
        )
        selected_rows.append(_build_factor_row(factor_names, best_tuple))
        _discard_covered_pairs(best_tuple, uncovered_pairs)
    return selected_rows


def verify_full_two_way_coverage(
    factors: Sequence[tuple[str, Sequence[str]]],
    rows: Sequence[dict[str, str]],
) -> bool:
    """Return True iff every pair of factor levels appears in at least one matrix row."""
    for left_index, (left_name, left_levels) in enumerate(factors):
        for right_name, right_levels in factors[left_index + 1 :]:
            observed = {(row[left_name], row[right_name]) for row in rows}
            expected = set(itertools.product(left_levels, right_levels))
            if observed != expected:
                return False
    return True


class _WorkspaceModelDriver:
    """Shared stateful reference model used by both Hypothesis and stdlib drivers."""

    def __init__(self) -> None:
        self._temp_context = tempfile.TemporaryDirectory()
        self.workspace_dir = Path(self._temp_context.name)
        self.temp_probe_dir = self.workspace_dir / "temp_probe"
        self.temp_probe_dir.mkdir()
        self.outside_sentinel = self.workspace_dir / "outside_sentinel.bin"
        self.outside_sentinel.write_bytes(b"STATEFUL_SENTINEL_V1")
        self.outside_sentinel.chmod(0o600)
        self.skeleton_model: dict[str, dict[str, tuple[bytes, int]]] = {}
        self.untracked_model: dict[str, dict[str, bytes]] = {}
        self.clean_katas: set[str] = set()

    def close(self) -> None:
        self._temp_context.cleanup()

    def _replace_skeleton_file(
        self, file_path: Path, payload: bytes, file_mode: int
    ) -> None:
        if file_path.exists() or file_path.is_symlink():
            file_path.unlink()
        file_path.write_bytes(payload)
        file_path.chmod(file_mode)

    def create_kata(self, kata_name: str, payload_tag: str, executable: bool) -> None:
        kata_dir = self.workspace_dir / "practice" / kata_name
        skeleton_dir = kata_dir / ".skeleton"
        skeleton_dir.mkdir(parents=True, exist_ok=True)
        python_source_bytes = f"# {payload_tag}\nprint('{payload_tag}')\n".encode()
        self._replace_skeleton_file(skeleton_dir / "main.py", python_source_bytes, 0o444)
        entries: dict[str, tuple[bytes, int]] = {"main.py": (python_source_bytes, 0o644)}
        helper_path = skeleton_dir / "helper.sh"
        if executable:
            tool_bytes = f"#!/bin/sh\necho '{payload_tag}'\n".encode()
            self._replace_skeleton_file(helper_path, tool_bytes, 0o755)
            entries["helper.sh"] = (tool_bytes, 0o755)
        elif helper_path.exists() or helper_path.is_symlink():
            helper_path.unlink()
        self.skeleton_model[kata_name] = entries
        self.untracked_model.setdefault(kata_name, {})
        self.clean_katas.discard(kata_name)

    def corrupt_kata(self, kata_name: str, corruption_kind: str) -> None:
        if kata_name not in self.skeleton_model:
            return
        kata_dir = self.workspace_dir / "practice" / kata_name
        target_file = kata_dir / "main.py"
        if target_file.exists() or target_file.is_symlink():
            target_file.unlink()
        if corruption_kind == "overwrite":
            target_file.write_bytes(b"CORRUPTED_BYTES")
        elif corruption_kind == "readonly":
            target_file.write_bytes(b"READONLY_CORRUPT")
            target_file.chmod(0o444)
        elif corruption_kind == "symlink":
            os.symlink(str(self.outside_sentinel), target_file)
        self.clean_katas.discard(kata_name)

    def add_untracked_note(self, kata_name: str, note_text: str) -> None:
        if kata_name not in self.skeleton_model:
            return
        note_bytes = f"{note_text}\n".encode()
        note_path = self.workspace_dir / "practice" / kata_name / "user_notes.txt"
        note_path.write_bytes(note_bytes)
        self.untracked_model[kata_name]["user_notes.txt"] = note_bytes

    def run_reset(self, kata_name: str | None) -> None:
        if kata_name is None:
            if not (self.workspace_dir / "practice").exists():
                return
            outcome = execute_script(
                "reset.sh", ["practice"], self.workspace_dir, self.temp_probe_dir
            )
            assert outcome.returncode == 0, outcome.stderr
            self.clean_katas.update(self.skeleton_model.keys())
            return
        if kata_name not in self.skeleton_model:
            return
        outcome = execute_script(
            "reset.sh",
            [f"practice/{kata_name}"],
            self.workspace_dir,
            self.temp_probe_dir,
        )
        assert outcome.returncode == 0, outcome.stderr
        self.clean_katas.add(kata_name)

    def run_python_and_check_readonly(self, kata_name: str) -> None:
        if kata_name not in self.clean_katas:
            return
        kata_dir = self.workspace_dir / "practice" / kata_name
        outcome = execute_script(
            "run.sh", [str(kata_dir)], self.workspace_dir, self.temp_probe_dir
        )
        assert outcome.returncode == 0, outcome.stderr
        assert not (kata_dir / "__pycache__").exists()

    def check_invariants(self) -> None:
        assert self.outside_sentinel.read_bytes() == b"STATEFUL_SENTINEL_V1"
        assert stat.S_IMODE(self.outside_sentinel.stat().st_mode) == MODE_SENTINEL_READWRITE
        assert os.listdir(self.temp_probe_dir) == []
        for kata_name, expected_entries in self.skeleton_model.items():
            kata_dir = self.workspace_dir / "practice" / kata_name
            assert list(kata_dir.glob(".reset.*")) == []
            self._check_kata_entries(kata_name, kata_dir, expected_entries)

    def _check_kata_entries(
        self,
        kata_name: str,
        kata_dir: Path,
        expected_entries: dict[str, tuple[bytes, int]],
    ) -> None:
        for file_name, (expected_bytes, expected_mode) in expected_entries.items():
            assert (kata_dir / ".skeleton" / file_name).read_bytes() == expected_bytes
            if kata_name in self.clean_katas:
                restored = kata_dir / file_name
                assert not restored.is_symlink()
                assert restored.read_bytes() == expected_bytes
                assert stat.S_IMODE(restored.stat().st_mode) == expected_mode
        for note_name, note_bytes in self.untracked_model[kata_name].items():
            assert (kata_dir / note_name).read_bytes() == note_bytes


if HAS_HYPOTHESIS:
    STATEFUL_KATA_NAMES = ("alpha", "-dash_kata", "한글 실습")
    STATEFUL_CORRUPTIONS = ("overwrite", "readonly", "symlink", "delete")

    class KataWorkspaceStateMachine(RuleBasedStateMachine):
        """Hypothesis rule-based state machine driving kata creation, corruption, reset, and execution."""

        def __init__(self) -> None:
            """Initialize the stateful workspace model driver."""
            super().__init__()
            self.driver = _WorkspaceModelDriver()

        def teardown(self) -> None:
            """Clean up temporary workspace files after each state machine run."""
            self.driver.close()

        @rule(
            kata_name=hypothesis_strategies.sampled_from(STATEFUL_KATA_NAMES),
            payload_tag=hypothesis_strategies.sampled_from(["v1", "v2", "v3"]),
            executable=hypothesis_strategies.booleans(),
        )
        def step_create_kata(
            self, kata_name: str, payload_tag: str, executable: bool
        ) -> None:
            """Create or refresh a kata skeleton in the model workspace."""
            self.driver.create_kata(kata_name, payload_tag, executable)

        @rule(
            kata_name=hypothesis_strategies.sampled_from(STATEFUL_KATA_NAMES),
            corruption_kind=hypothesis_strategies.sampled_from(STATEFUL_CORRUPTIONS),
        )
        def step_corrupt_kata(self, kata_name: str, corruption_kind: str) -> None:
            """Inject a deterministic corruption mode into an existing kata."""
            self.driver.corrupt_kata(kata_name, corruption_kind)

        @rule(
            kata_name=hypothesis_strategies.sampled_from(STATEFUL_KATA_NAMES),
            note_text=hypothesis_strategies.sampled_from(["memo_a", "memo_b"]),
        )
        def step_add_note(self, kata_name: str, note_text: str) -> None:
            """Add an untracked user note file that reset.sh must preserve."""
            self.driver.add_untracked_note(kata_name, note_text)

        @rule(
            kata_name=hypothesis_strategies.sampled_from([*STATEFUL_KATA_NAMES, None])
        )
        def step_reset(self, kata_name: str | None) -> None:
            """Run reset.sh against either one kata or the entire practice directory."""
            self.driver.run_reset(kata_name)

        @rule(kata_name=hypothesis_strategies.sampled_from(STATEFUL_KATA_NAMES))
        def step_run_python(self, kata_name: str) -> None:
            """Execute run.sh on a clean kata and verify zero bytecode pollution."""
            self.driver.run_python_and_check_readonly(kata_name)

        @invariant()
        def verify_model_invariants(self) -> None:
            """Assert sentinel integrity, zero temp leaks, and restored file contents."""
            self.driver.check_invariants()


class TestStatefulWorkspaceModel(unittest.TestCase):
    """Verify kata workspace state invariants under randomized command sequences."""

    def _apply_stdlib_step(
        self, driver: _WorkspaceModelDriver, random_gen: random.Random
    ) -> None:
        kata_names = ("alpha", "-dash_kata", "한글 실습")
        corruptions = ("overwrite", "readonly", "symlink", "delete")
        action = random_gen.choice(
            ("create", "corrupt", "note", "reset_one", "reset_all", "run")
        )
        kata_name = random_gen.choice(kata_names)
        if action == "create":
            driver.create_kata(
                kata_name,
                random_gen.choice(("v1", "v2", "v3")),
                random_gen.choice((True, False)),
            )
        elif action == "corrupt":
            driver.corrupt_kata(kata_name, random_gen.choice(corruptions))
        elif action == "note":
            driver.add_untracked_note(kata_name, "user_note")
        elif action == "reset_one":
            driver.run_reset(kata_name)
        elif action == "reset_all":
            driver.run_reset(None)
        else:
            driver.run_python_and_check_readonly(kata_name)
        driver.check_invariants()

    def _run_stdlib_state_machine(self, seed: int, rounds: int, steps: int) -> None:
        random_gen = random.Random(seed)
        for _round in range(rounds):
            driver = _WorkspaceModelDriver()
            try:
                for _step in range(steps):
                    self._apply_stdlib_step(driver, random_gen)
            finally:
                driver.close()

    def test_stateful_kata_workspace_invariants(self) -> None:
        """Execute stateful workspace transitions via Hypothesis or stdlib fallback."""
        if HAS_HYPOTHESIS:
            run_state_machine_as_test(
                KataWorkspaceStateMachine,
                settings=hypothesis_settings(
                    max_examples=10,
                    stateful_step_count=10,
                    deadline=None,
                    database=None,
                ),
            )
        else:
            self._run_stdlib_state_machine(seed=20261212, rounds=8, steps=12)


class TestCombinatorialPairwise(unittest.TestCase):
    """Verify 2-way combinatorial matrices across run, test, locate, snippets, and reset scripts."""

    def test_pairwise_run_and_test_matrix(self) -> None:
        """Verify 2-way run.sh/test.sh combinations including stdout and zero temp leaks."""
        factors = [
            ("script", ["run.sh", "test.sh"]),
            ("target_form", ["dir", "single_file", "practice_shortcut", "trailing_slash"]),
            ("path_kind", ["ascii", "space_unicode", "leading_dash", "leading_at"]),
            ("language", ["py", "c", "java", "sql"]),
            ("tmpdir_kind", ["normal", "trailing_slashes", "leading_dash", "relative"]),
        ]
        matrix = generate_pairwise_matrix(factors)
        self.assertTrue(verify_full_two_way_coverage(factors, matrix))
        self.assertLess(len(matrix), 40)

        for row in matrix:
            with self.subTest(pairwise_row=row):
                self._execute_pairwise_run_test_row(row)

    def _execute_pairwise_run_test_row(self, row: dict[str, str]) -> None:
        path_map = {
            "ascii": "pw_ascii",
            "space_unicode": "한글 공백",
            "leading_dash": "-pw_dash",
            "leading_at": "@pw_at",
        }
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            stub_bin_dir = workspace_dir / "stub_bin"
            create_stub_command(
                stub_bin_dir,
                "java",
                "#!/usr/bin/env bash\nprintf 'JAVA_STUB:%s\\n' \"$1\"\nexit 0\n",
            )
            kata_relative_name = path_map[row["path_kind"]]
            kata_dir = workspace_dir / "practice" / kata_relative_name
            kata_dir.mkdir(parents=True)
            prefix = "main" if row["script"] == "run.sh" else "test"
            source_file = self._write_pairwise_source(kata_dir, prefix, row["language"])

            target_arg = self._format_pairwise_target(
                row["target_form"], kata_dir, kata_relative_name, source_file
            )
            tmpdir_value, active_tmpdir = self._prepare_pairwise_tmpdir(
                workspace_dir, temp_probe_dir, row["tmpdir_kind"]
            )
            cli_args = ["--", target_arg] if target_arg.startswith("-") else [target_arg]
            outcome = execute_script(
                row["script"],
                cli_args,
                workspace_dir,
                temp_probe_dir,
                RunOptions(extra_bin=stub_bin_dir, tmpdir_override=tmpdir_value),
            )
            self.assertEqual(outcome.returncode, 0, f"{row}: {outcome.stderr}")
            self._assert_pairwise_run_test_stdout(row, prefix, outcome)
            self.assertEqual(os.listdir(active_tmpdir), [], f"temp leak for {row}")

    def _assert_pairwise_run_test_stdout(
        self, row: dict[str, str], prefix: str, outcome: ScriptOutcome
    ) -> None:
        language = row["language"]
        if language == "py":
            self.assertEqual(outcome.stdout, "PW_PY_OK\n", f"{row}")
        elif language == "c":
            self.assertEqual(outcome.stdout, "PW_C_OK\n", f"{row}")
        elif language == "java":
            self.assertTrue(
                outcome.stdout.startswith("JAVA_STUB:"),
                f"unexpected java stdout for {row}: {outcome.stdout!r}",
            )
            self.assertIn(f"{prefix}.java", outcome.stdout, f"{row}")
        elif row["script"] == "run.sh":
            self.assertEqual(outcome.stdout, "SELECT 1;\n", f"{row}")
        else:
            self.assertIn("SQL test verified:", outcome.stdout, f"{row}")
            self.assertIn("test.sql", outcome.stdout, f"{row}")

    def _write_pairwise_source(
        self, kata_dir: Path, prefix: str, language: str
    ) -> Path:
        if language == "py":
            path = kata_dir / f"{prefix}.py"
            path.write_text("print('PW_PY_OK')\n", encoding="utf-8")
            return path
        if language == "c":
            path = kata_dir / f"{prefix}.c"
            path.write_text(
                '#include <stdio.h>\nint main(void){ puts("PW_C_OK"); return 0; }\n',
                encoding="utf-8",
            )
            return path
        if language == "java":
            path = kata_dir / f"{prefix}.java"
            path.write_text("class Demo {}\n", encoding="utf-8")
            return path
        path = kata_dir / f"{prefix}.sql"
        path.write_text("SELECT 1;\n", encoding="utf-8")
        return path

    def _format_pairwise_target(
        self,
        target_form: str,
        kata_dir: Path,
        kata_relative_name: str,
        source_file: Path,
    ) -> str:
        if target_form == "dir":
            return str(kata_dir)
        if target_form == "single_file":
            return str(source_file)
        if target_form == "practice_shortcut":
            return kata_relative_name
        return f"{kata_dir}/"

    def _prepare_pairwise_tmpdir(
        self, workspace_dir: Path, temp_probe_dir: Path, tmpdir_kind: str
    ) -> tuple[str, Path]:
        if tmpdir_kind == "normal":
            return str(temp_probe_dir), temp_probe_dir
        if tmpdir_kind == "trailing_slashes":
            return f"{temp_probe_dir}///", temp_probe_dir
        if tmpdir_kind == "leading_dash":
            leading_dash_temp_dir = workspace_dir / "-dash_temp"
            leading_dash_temp_dir.mkdir()
            return "./-dash_temp", leading_dash_temp_dir
        relative_temp_dir = workspace_dir / "relative_temp"
        relative_temp_dir.mkdir()
        return "relative_temp", relative_temp_dir

    def test_pairwise_locate_and_snippets_matrix(self) -> None:
        """Verify 2-way locate.sh/snippets.sh combinations for output, binary safety, and NO_COLOR."""
        factors = [
            ("script", ["locate.sh", "snippets.sh"]),
            ("roots_state", ["both", "left_only", "right_only", "neither"]),
            (
                "query_kind",
                [
                    "default",
                    "normal_unicode",
                    "leading_dash",
                    "regex_meta",
                    "end_of_options",
                    "newline_invalid",
                ],
            ),
            ("content_kind", ["text_only", "binary_png_mixed"]),
            ("no_color_env", ["unset", "1"]),
        ]
        matrix = generate_pairwise_matrix(factors)
        self.assertTrue(verify_full_two_way_coverage(factors, matrix))

        for row in matrix:
            with self.subTest(pairwise_row=row):
                self._execute_pairwise_search_row(row)

    def _execute_pairwise_search_row(self, row: dict[str, str]) -> None:
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            right_root = "content_data" if row["script"] == "locate.sh" else "tips"
            active_roots: list[str] = []
            if row["roots_state"] in ("both", "left_only"):
                active_roots.append("practice")
            if row["roots_state"] in ("both", "right_only"):
                active_roots.append(right_root)

            for root_name in active_roots:
                target_dir = workspace_dir / root_name
                target_dir.mkdir(parents=True)
                (target_dir / "item.txt").write_text(
                    "@snippet 한글 -dash [meta.* --tree --status\n", encoding="utf-8"
                )
                if row["content_kind"] == "binary_png_mixed":
                    (target_dir / "img.png").write_bytes(
                        b"\x89PNG\r\n\x1a\n\x00"
                        + "@snippet 한글 -dash [meta.* --tree --status".encode()
                        + b"\x00"
                    )

            arguments = self._build_search_args(row["script"], row["query_kind"])
            no_color = "1" if row["no_color_env"] == "1" else None
            outcome = execute_script(
                row["script"],
                arguments,
                workspace_dir,
                temp_probe_dir,
                RunOptions(no_color=no_color),
            )
            if row["query_kind"] == "newline_invalid":
                self.assertNotEqual(outcome.returncode, 0)
            else:
                self.assertEqual(outcome.returncode, 0, f"{row}: {outcome.stderr}")
                self.assertNotIn("Binary file", outcome.stdout)
                self.assertNotIn("\x1b[", outcome.stdout)
                if row["roots_state"] == "neither":
                    self.assertEqual(outcome.stdout, "", f"{row}")
                else:
                    self.assertIn("item.txt", outcome.stdout, f"{row}")

    def _build_search_args(self, script_name: str, query_kind: str) -> list[str]:
        if query_kind == "default":
            return []
        if query_kind == "normal_unicode":
            return ["한글"]
        if query_kind == "leading_dash":
            return ["--", "-dash"]
        if query_kind == "regex_meta":
            return ["[meta.*"]
        if query_kind == "end_of_options":
            return ["--", "--tree" if script_name == "locate.sh" else "--status"]
        return ["line1\nline2"]

    def test_pairwise_reset_matrix(self) -> None:
        """Verify 2-way reset.sh combinations across modes, paths, destination states, and permissions."""
        factors = [
            ("mode", ["single", "recursive"]),
            ("path_kind", ["normal", "leading_space", "leading_dash", "unicode"]),
            (
                "destination_state",
                [
                    "clean",
                    "modified",
                    "deleted",
                    "readonly_0444",
                    "dest_symlink",
                    "dest_symlink_dir",
                ],
            ),
            ("skeleton_mode", ["normal_0644", "readonly_0444", "exec_0755"]),
        ]
        matrix = generate_pairwise_matrix(factors)
        self.assertTrue(verify_full_two_way_coverage(factors, matrix))

        for row in matrix:
            with self.subTest(pairwise_row=row):
                self._execute_pairwise_reset_row(row)

    def _execute_pairwise_reset_row(self, row: dict[str, str]) -> None:
        name_map = {
            "normal": "kata_norm",
            "leading_space": " spaced kata ",
            "leading_dash": "-dash_kata",
            "unicode": "한글 (실습)",
        }
        mode_map = {"normal_0644": 0o644, "readonly_0444": 0o444, "exec_0755": 0o755}
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            sentinel = workspace_dir / "sentinel.txt"
            sentinel.write_text("KEEP", encoding="utf-8")
            sentinel_dir = workspace_dir / "sentinel_dir"
            sentinel_dir.mkdir()
            kata_dir = workspace_dir / "practice" / name_map[row["path_kind"]]
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            skeleton_file = skeleton_dir / "main.py"
            skeleton_file.write_bytes(b"print('pw_ok')\n")
            skeleton_file.chmod(mode_map[row["skeleton_mode"]])

            destination_file = kata_dir / "main.py"
            self._prepare_reset_destination_state(
                destination_file, row["destination_state"], sentinel, sentinel_dir
            )

            target_arg = str(kata_dir) if row["mode"] == "single" else "practice"
            outcome = execute_script("reset.sh", [target_arg], workspace_dir, temp_probe_dir)
            self.assertEqual(outcome.returncode, 0, f"{row}: {outcome.stderr}")
            self.assertFalse(destination_file.is_symlink())
            self.assertEqual(destination_file.read_bytes(), b"print('pw_ok')\n")
            expected_mode = 0o755 if row["skeleton_mode"] == "exec_0755" else 0o644
            self.assertEqual(stat.S_IMODE(destination_file.stat().st_mode), expected_mode)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "KEEP")
            self.assertEqual(os.listdir(sentinel_dir), [])

    def _prepare_reset_destination_state(
        self,
        destination_file: Path,
        destination_state: str,
        sentinel: Path,
        sentinel_dir: Path,
    ) -> None:
        if destination_state == "clean":
            destination_file.write_bytes(b"print('pw_ok')\n")
        elif destination_state == "modified":
            destination_file.write_bytes(b"DIRTY\n")
        elif destination_state == "readonly_0444":
            destination_file.write_bytes(b"DIRTY\n")
            destination_file.chmod(0o444)
        elif destination_state == "dest_symlink":
            os.symlink(str(sentinel), destination_file)
        elif destination_state == "dest_symlink_dir":
            os.symlink(str(sentinel_dir), destination_file)


if __name__ == "__main__":
    sys.exit(unittest.main())

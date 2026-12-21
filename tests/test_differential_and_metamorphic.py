# ---
# title: tests/test_differential_and_metamorphic.py
# description: scripts/*.sh 6종의 크로스 셸 차분(bash/zsh)·Python 오라클 차분·변성 관계(MM-01~MM-06) 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 2,509줄 God 테스트 모듈에서 차분 테스트(Differential)와 변성 테스트(Metamorphic)를
#   단일 책임 모듈로 분리해 모듈 결합도(FF-06)를 낮추고 크로스 셸·로캘·유니코드·읽기전용 불변식을 독립 검증한다.
#   출처: W.M. McKeeman(1998) Differential Testing, T.Y. Chen et al.(2018) Metamorphic Testing,
#   『리팩터링 2판』 Ch.6(모듈 추출), 『클린 소프트웨어』(SRP), 『유닛 테스팅 단위 테스트』 Ch.4,
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·8·11, PEP 257, no-color.org,
#   POSIX.1-2024 Ch.12.2, ISO/IEC 25010:2023 Maintainability, Google Shell Style Guide.
# [동작] 입력: 격리 임시 작업공간 → 처리: 6종 스크립트 29개+ 시나리오를 사용 가능한 bash/zsh 전 조합에서 실행해
#   출력·종료코드·임시파일 일치 비교, Python 참조 검색 오라클 비교, 변성 관계 6종 검증 →
#   출력: 셸 차분 0건, 오라클 불일치 0건, `__pycache__`·로캘·경로·NFC/NFD 불변식 위반 0건 단언
# [확인] `python3 -B -m unittest tests/test_differential_and_metamorphic.py`, `pytest -p no:cacheprovider`,
#   `arch-fitness.py --strict tests`, `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] 차분 테스트는 로컬 머신에 설치된 `/bin/bash`, `/opt/homebrew/bin/bash`, `/bin/zsh` 실행 파일을 대상으로 한다.
"""Differential (bash/zsh and Python oracle) and metamorphic tests for track scripts."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import os
import sys
import tempfile
import unicodedata
import unittest
from collections.abc import Sequence
from pathlib import Path

from tests.script_test_harness import (
    RunOptions,
    ScriptOutcome,
    available_shell_binaries,
    collect_tree_snapshot,
    execute_script,
    get_active_scripts_dir,
)


def python_reference_fixed_search(
    workspace_dir: Path, root_names: Sequence[str], search_query: str
) -> list[str]:
    """Compute a deterministic fixed-string search reference matching grep -rnFI output."""
    matched_lines: list[str] = []
    for root_name in root_names:
        root_path = workspace_dir / root_name
        if not root_path.is_dir():
            continue
        _collect_reference_matches(workspace_dir, root_path, search_query, matched_lines)
    matched_lines.sort(key=lambda line: line.encode("utf-8"))
    return matched_lines


def _scan_single_reference_file(
    workspace_dir: Path,
    file_path: Path,
    search_query: str,
    matched_lines: list[str],
) -> None:
    if not file_path.is_file() or file_path.is_symlink():
        return
    raw_bytes = file_path.read_bytes()
    if b"\x00" in raw_bytes:
        return
    relative_path = file_path.relative_to(workspace_dir).as_posix()
    decoded_lines = raw_bytes.decode("utf-8", errors="replace").splitlines()
    for line_number, line_text in enumerate(decoded_lines, start=1):
        if search_query in line_text:
            matched_lines.append(f"{relative_path}:{line_number}:{line_text}")


def _collect_reference_matches(
    workspace_dir: Path,
    root_path: Path,
    search_query: str,
    matched_lines: list[str],
) -> None:
    for current_dir_text, dir_names, file_names in os.walk(root_path):
        dir_names.sort()
        file_names.sort()
        for file_name in file_names:
            _scan_single_reference_file(
                workspace_dir,
                Path(current_dir_text) / file_name,
                search_query,
                matched_lines,
            )


class TestDifferentialBashVsZshAndReference(unittest.TestCase):
    """Compare script behavior across bash/zsh shells and against a Python search oracle."""

    def _build_differential_workspace(self, workspace_dir: Path) -> Path:
        practice_dir = workspace_dir / "practice"
        kata_alpha = practice_dir / "한글 실습"
        (kata_alpha / ".skeleton").mkdir(parents=True)
        (kata_alpha / ".skeleton" / "main.py").write_text(
            "# @snippet alpha_tok\nimport sys\nprint('OK:' + ','.join(sys.argv[1:]))\n",
            encoding="utf-8",
        )
        (kata_alpha / ".skeleton" / "test.py").write_text(
            "import sys\nsys.exit(0)\n", encoding="utf-8"
        )
        (kata_alpha / "main.py").write_text("DIRTY\n", encoding="utf-8")

        empty_skeleton_kata = practice_dir / "empty_skeleton"
        (empty_skeleton_kata / ".skeleton").mkdir(parents=True)

        binary_dir = workspace_dir / "content_data"
        binary_dir.mkdir(parents=True)
        (binary_dir / "img.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00alpha_tok\x00")
        (binary_dir / "note.md").write_text(
            "line --tree literal --status -flag\n", encoding="utf-8"
        )

        sql_dir = practice_dir / "sql_case"
        sql_dir.mkdir(parents=True)
        (sql_dir / "test.sql").write_text(
            "-- comment SELECT false positive\nWITH cte AS (VALUES (1)) SELECT * FROM cte;\n",
            encoding="utf-8",
        )

        sql_block_dir = practice_dir / "sql_block_comment"
        sql_block_dir.mkdir(parents=True)
        (sql_block_dir / "test.sql").write_text("/* SELECT 1; */\n", encoding="utf-8")

        shell_dir = practice_dir / "sh_case"
        shell_dir.mkdir(parents=True)
        (shell_dir / "main.sh").write_text("printf 'SH_DIFF_RUN\\n'\n", encoding="utf-8")
        (shell_dir / "test.sh").write_text("printf 'SH_DIFF_TEST\\n'\n", encoding="utf-8")

        c_dir = practice_dir / "c_case"
        c_dir.mkdir(parents=True)
        (c_dir / "main.c").write_text(
            '#include <stdio.h>\nint main(void){ puts("C_DIFF_OK"); return 0; }\n',
            encoding="utf-8",
        )
        (c_dir / "test.c").write_text(
            '#include <stdio.h>\nint main(void){ puts("C_TEST_OK"); return 0; }\n',
            encoding="utf-8",
        )
        return kata_alpha

    def _build_differential_cases(self) -> list[tuple[str, list[str]]]:
        return [
            ("help.sh", []),
            ("help.sh", ["--help"]),
            ("help.sh", ["--version"]),
            ("help.sh", ["--bad"]),
            ("reset.sh", ["--version"]),
            ("reset.sh", ["practice"]),
            ("reset.sh", ["../outside_escape"]),
            ("locate.sh", ["--version"]),
            ("locate.sh", ["--tree"]),
            ("locate.sh", ["alpha_tok"]),
            ("locate.sh", ["--", "--tree"]),
            ("locate.sh", ["--", "-flag"]),
            ("locate.sh", ["-flag"]),
            ("locate.sh", ["a\nb"]),
            ("snippets.sh", ["--version"]),
            ("snippets.sh", ["alpha_tok"]),
            ("snippets.sh", ["--", "--status"]),
            ("snippets.sh", ["--status"]),
            ("snippets.sh", ["--export", "--export-path", "out.md"]),
            ("snippets.sh", ["--unknown-flag"]),
            ("run.sh", ["--version"]),
            ("run.sh", ["practice/한글 실습", "arg1"]),
            ("run.sh", ["practice/c_case"]),
            ("run.sh", ["practice/sh_case"]),
            ("test.sh", ["--version"]),
            ("test.sh", ["practice/한글 실습"]),
            ("test.sh", ["practice/한글 실습/test.py"]),
            ("test.sh", ["practice/c_case"]),
            ("test.sh", ["practice/sh_case"]),
            ("test.sh", ["practice/sql_case"]),
            ("test.sh", ["practice/sql_block_comment"]),
        ]

    def test_differential_bash32_bash53_zsh59_identical_outcomes(self) -> None:
        """Verify bash 3.2, bash 5.x, and zsh produce identical return codes, output, and cleanup."""
        shells = available_shell_binaries()
        self.assertGreaterEqual(len(shells), 2, f"expected >=2 shells, got {shells}")
        cases = self._build_differential_cases()

        results_by_shell: dict[str, list[tuple[ScriptOutcome, list[str]]]] = {}
        for shell_binary in shells:
            shell_records: list[tuple[ScriptOutcome, list[str]]] = []
            with tempfile.TemporaryDirectory() as temp_root:
                workspace_dir = Path(temp_root)
                temp_probe_dir = workspace_dir / "temp_probe"
                temp_probe_dir.mkdir()
                self._build_differential_workspace(workspace_dir)
                for script_name, arguments in cases:
                    outcome = execute_script(
                        script_name,
                        arguments,
                        workspace_dir,
                        temp_probe_dir,
                        RunOptions(shell_binary=shell_binary),
                    )
                    normalized_stderr = outcome.stderr.replace(
                        str(get_active_scripts_dir() / script_name), script_name
                    )
                    shell_records.append(
                        (
                            ScriptOutcome(
                                outcome.returncode, outcome.stdout, normalized_stderr
                            ),
                            os.listdir(temp_probe_dir),
                        )
                    )
            results_by_shell[shell_binary] = shell_records

        baseline_shell = shells[0]
        for other_shell in shells[1:]:
            self.assertEqual(
                results_by_shell[baseline_shell],
                results_by_shell[other_shell],
                f"differential mismatch between {baseline_shell} and {other_shell}",
            )

    def test_differential_locate_and_snippets_against_python_oracle(self) -> None:
        """Verify locate.sh and snippets.sh output matches a pure-Python fixed-string search oracle."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            (workspace_dir / "practice" / "ch01").mkdir(parents=True)
            (workspace_dir / "content_data" / "pages").mkdir(parents=True)
            (workspace_dir / "tips").mkdir(parents=True)
            (workspace_dir / "practice" / "ch01" / "main.py").write_text(
                "# @snippet [unclosed.*+? -dash 한글\n", encoding="utf-8"
            )
            (workspace_dir / "content_data" / "pages" / "bin.png").write_bytes(
                b"\x89PNG\r\n\x1a\n\x00"
                + "[unclosed.*+? -dash 한글".encode()
                + b"\x00"
            )
            (workspace_dir / "content_data" / "pages" / "doc.md").write_text(
                "found -dash and --tree here\n", encoding="utf-8"
            )
            (workspace_dir / "tips" / "tip.md").write_text(
                "tip [unclosed.*+? and --status\n", encoding="utf-8"
            )

            for query_text in ("[unclosed.*+?", "-dash", "한글", "--tree"):
                locate_args = (
                    ["--", query_text] if query_text.startswith("-") else [query_text]
                )
                actual = execute_script(
                    "locate.sh", locate_args, workspace_dir, temp_probe_dir
                )
                expected = python_reference_fixed_search(
                    workspace_dir, ("practice", "content_data"), query_text
                )
                self.assertEqual(actual.returncode, 0, actual.stderr)
                self.assertEqual(actual.stdout.splitlines(), expected)

            for query_text in ("[unclosed.*+?", "--status"):
                snippet_args = (
                    ["--", query_text] if query_text.startswith("-") else [query_text]
                )
                actual = execute_script(
                    "snippets.sh", snippet_args, workspace_dir, temp_probe_dir
                )
                expected = python_reference_fixed_search(
                    workspace_dir, ("practice", "tips"), query_text
                )
                self.assertEqual(actual.returncode, 0, actual.stderr)
                self.assertEqual(actual.stdout.splitlines(), expected)


class TestMetamorphicRelations(unittest.TestCase):
    """Verify metamorphic invariants across paths, locales, Unicode forms, and SQL comments."""

    def test_mm01_zero_pycache_and_mm02_path_equivalence(self) -> None:
        """Verify read-only execution without __pycache__ and path-form equivalence (MM-01/MM-02)."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "book1" / "ch01"
            (kata_dir / ".skeleton").mkdir(parents=True)
            (kata_dir / ".skeleton" / "helper_mod.py").write_text(
                "ANSWER = 42\n", encoding="utf-8"
            )
            (kata_dir / ".skeleton" / "main.py").write_text(
                "import sys, helper_mod\n"
                "assert sys.dont_write_bytecode is True\n"
                "print(helper_mod.ANSWER)\n",
                encoding="utf-8",
            )
            (kata_dir / ".skeleton" / "test.py").write_text(
                "import sys, helper_mod\n"
                "assert sys.dont_write_bytecode is True\n"
                "assert helper_mod.ANSWER == 42\n"
                "print('OK')\n",
                encoding="utf-8",
            )
            execute_script("reset.sh", ["practice"], workspace_dir, temp_probe_dir)
            before_snapshot = collect_tree_snapshot(workspace_dir / "practice")

            equivalent_paths = (
                "practice/book1/ch01",
                "book1/ch01",
                "practice/book1/ch01/",
                "./practice/book1/ch01",
            )
            for script_name in ("run.sh", "test.sh"):
                outcomes = [
                    execute_script(
                        script_name, [candidate_path], workspace_dir, temp_probe_dir
                    )
                    for candidate_path in equivalent_paths
                ]
                for outcome in outcomes:
                    self.assertEqual(outcome.returncode, 0, outcome.stderr)
                    self.assertEqual(outcome, outcomes[0])

            after_snapshot = collect_tree_snapshot(workspace_dir / "practice")
            self.assertEqual(before_snapshot, after_snapshot)
            self.assertFalse((kata_dir / "__pycache__").exists())

    def test_mm03_monotonicity_and_mm04_order_locale_invariance(self) -> None:
        """Verify search monotonicity and locale/creation-order invariance (MM-03/MM-04)."""
        file_specs = [
            ("practice/z_dir/a.txt", "token_xyz\n"),
            ("practice/a_dir/z.txt", "token_xyz\n"),
            ("practice/한글/b.txt", "token_xyz\n"),
            ("content_data/01/c.md", "token_xyz\n"),
        ]
        ordered_outputs: list[tuple[str, str]] = []
        for permutation in (
            file_specs,
            list(reversed(file_specs)),
            [file_specs[2], file_specs[0], file_specs[3], file_specs[1]],
        ):
            with tempfile.TemporaryDirectory() as temp_root:
                workspace_dir = Path(temp_root)
                temp_probe_dir = workspace_dir / "temp_probe"
                temp_probe_dir.mkdir()
                self._seed_permutation_files(workspace_dir, permutation)
                self._collect_locale_outputs(
                    workspace_dir, temp_probe_dir, ordered_outputs
                )
                self._assert_monotonic_growth(
                    workspace_dir, temp_probe_dir, ordered_outputs[-1]
                )

        for observed_pair in ordered_outputs[1:]:
            self.assertEqual(observed_pair, ordered_outputs[0])

    def _seed_permutation_files(
        self, workspace_dir: Path, permutation: Sequence[tuple[str, str]]
    ) -> None:
        for relative_path, content in permutation:
            full_path = workspace_dir / relative_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")

    def _collect_locale_outputs(
        self,
        workspace_dir: Path,
        temp_probe_dir: Path,
        ordered_outputs: list[tuple[str, str]],
    ) -> None:
        for locale_value in ("C", "en_US.UTF-8", "ko_KR.UTF-8"):
            tree_outcome = execute_script(
                "locate.sh",
                ["--tree"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(locale_value=locale_value),
            )
            search_outcome = execute_script(
                "locate.sh",
                ["token_xyz"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(locale_value=locale_value),
            )
            self.assertEqual(tree_outcome.returncode, 0)
            self.assertEqual(search_outcome.returncode, 0)
            ordered_outputs.append((tree_outcome.stdout, search_outcome.stdout))

    def _assert_monotonic_growth(
        self,
        workspace_dir: Path,
        temp_probe_dir: Path,
        baseline_pair: tuple[str, str],
    ) -> None:
        base_tree = set(baseline_pair[0].splitlines())
        base_search = set(baseline_pair[1].splitlines())
        added_file = workspace_dir / "practice" / "extra" / "d.txt"
        added_file.parent.mkdir(parents=True, exist_ok=True)
        added_file.write_text("token_xyz\n", encoding="utf-8")
        grown_tree = set(
            execute_script(
                "locate.sh", ["--tree"], workspace_dir, temp_probe_dir
            ).stdout.splitlines()
        )
        grown_search = set(
            execute_script(
                "locate.sh", ["token_xyz"], workspace_dir, temp_probe_dir
            ).stdout.splitlines()
        )
        self.assertTrue(base_tree.issubset(grown_tree))
        self.assertTrue(base_search.issubset(grown_search))
        self.assertGreater(len(grown_search), len(base_search))

    def test_mm05_unicode_nfc_nfd_and_mm06_single_file_and_sql_invariance(self) -> None:
        """Verify Unicode NFC/NFD equivalence, single-file dispatch, and SQL comment invariance."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            nfc_name = unicodedata.normalize("NFC", "한글실습")
            nfd_name = unicodedata.normalize("NFD", "한글실습")
            kata_dir = workspace_dir / "practice" / nfc_name
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.py").write_text("print('UNICODE_OK')\n", encoding="utf-8")
            (kata_dir / "test.py").write_text("print('TEST_UNICODE_OK')\n", encoding="utf-8")

            run_nfc = execute_script(
                "run.sh", [f"practice/{nfc_name}"], workspace_dir, temp_probe_dir
            )
            run_nfd = execute_script(
                "run.sh", [f"practice/{nfd_name}"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(run_nfc, run_nfd)
            self.assertEqual(run_nfc.stdout, "UNICODE_OK\n")

            test_dir_outcome = execute_script(
                "test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
            )
            test_file_outcome = execute_script(
                "test.sh", [str(kata_dir / "test.py")], workspace_dir, temp_probe_dir
            )
            self.assertEqual(test_dir_outcome, test_file_outcome)
            self.assertEqual(test_dir_outcome.returncode, 0)

            sql_comment_only = workspace_dir / "practice" / "sql_comment_only"
            sql_comment_only.mkdir(parents=True)
            (sql_comment_only / "test.sql").write_text(
                "-- TODO: unselected creative insertion explanation SELECT CREATE\n"
                "/* SELECT 1; */\n",
                encoding="utf-8",
            )
            comment_outcome = execute_script(
                "test.sh", [str(sql_comment_only)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(comment_outcome.returncode, 1)

            sql_modern = workspace_dir / "practice" / "sql_modern"
            sql_modern.mkdir(parents=True)
            (sql_modern / "test.sql").write_text(
                "-- leading note\n/* block note */\n"
                "WITH cte AS (VALUES (1)) UPDATE tbl SET col = 1;\n",
                encoding="utf-8",
            )
            modern_outcome = execute_script(
                "test.sh", [str(sql_modern)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(modern_outcome.returncode, 0, modern_outcome.stderr)


if __name__ == "__main__":
    sys.exit(unittest.main())

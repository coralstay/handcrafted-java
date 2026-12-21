# ---
# title: tests/test_scripts_idempotency.py
# description: scripts/*.sh 6종의 정적 메타데이터·회귀·멱등성·임시 파일 무누수·프로퍼티 기반 테스트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-11'
# updated_date: '2026-12-12'
# ---
# [왜] handcrafted 독립 트랙 공통 scripts/*.sh(doctree SSOT 2.0.0)에서 발생한 mktemp 임시 디렉토리 누수,
#   공백·특수문자 경로 처리 결함, 옵션 주입·pipefail 실패, CWE-22/CWE-59 트랙 루트 격리,
#   OpenJDK JEP 330 @argfile 방어, SQL 블록 주석(/* */)·단어 경계(SELECTOR/MY_SELECT)·GREP_OPTIONS·NO_COLOR·
#   FREERIDE_TRACK_ROOT·snippets --export-path·.sh/.ts/.mts/.js/.mjs 디스패치,
#   CLI-02(--version)·CLI-04(미지원 옵션 exit 2) 위반, .book-sources/ 무시 누락을 회귀·프로퍼티 테스트로 영구 고정한다.
#   또한 기존 579줄 God 클래스와 6인자 헬퍼를 단일 책임 클래스와 `KataCorruptionSpec` 파라미터 객체로 분리했다.
#   출처: Papadakis et al.(arXiv:1808.05969), ISTQB CTFL v4.0.1 §4.3, 『유닛 테스팅 단위 테스트』 Ch.4,
#   『리팩터링 2판』 Ch.6(클래스 추출·매개변수 객체 만들기), 『클린 소프트웨어』(SRP),
#   『Code Complete 2』 Ch.7·8·11(≤65줄·명확한 명명), 『읽기 쉬운 코드』 Ch.2–3,
#   『실용주의 프로그래머』 Ch.2(DRY), PEP 257, no-color.org, POSIX.1-2024 Ch.12.2, clig.dev,
#   Google Shell Style Guide, MITRE CWE-22/CWE-59, OpenJDK JEP 330.
# [동작] 준비: `script_test_harness`로 격리 임시 작업공간·TMPDIR·스텁 PATH 생성 → 실행: scripts/*.sh 6종을
#   실제 subprocess로 2회 연속 실행 및 bash -n/shellcheck/cli-audit --strict/git check-ignore 수행 →
#   단언: 종료 코드·출력·파일 바이트/권한 멱등성(f(f(x))==f(x)), 외부 디렉토리 무오염, TMPDIR 누수 0건 검증
# [확인] `python3 -B -m unittest`, `pytest -p no:cacheprovider`, `arch-fitness.py --strict tests`,
#   `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] 격리 실행 환경에서 java/tsx/node 런타임 직접 실행이 제한되므로
#   일부 언어 디스패치는 격리 PATH 스텁으로 위임 동작을 검증한다.
"""Static metadata, regression, idempotency, and property-based tests for track scripts."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import json
import os
import random
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from tests.script_test_harness import (
    REPO_ROOT,
    SCRIPT_NAMES,
    SCRIPTS_DIR,
    KataCorruptionSpec,
    RunOptions,
    ScriptOutcome,
    collect_tree_snapshot,
    create_stub_command,
    execute_script,
)

try:
    from hypothesis import given, settings
    from hypothesis import strategies as hypothesis_strategies

    HAS_HYPOTHESIS = True
except ImportError:
    HAS_HYPOTHESIS = False

FALLBACK_ITERATIONS = 100
FALLBACK_PYTHON_RATIO = 0.1
SAFE_DIR_ALPHABET = (
    "abcdefghijklmnopqrstuvwxyz0123456789 _-()[]가나다라마바사실습과제"
)
KEYWORD_ALPHABET = (
    "abcdefghijklmnopqrstuvwxyz0123456789 _-.*+?[]()가나다실습"
)


def _run_script(
    script_name: str,
    arguments: list[str],
    working_dir: Path,
    temp_probe_dir: Path,
    extra_bin: Path | None = None,
) -> ScriptOutcome:
    options = RunOptions(extra_bin=extra_bin) if extra_bin is not None else None
    return execute_script(script_name, arguments, working_dir, temp_probe_dir, options)


def _rand_dir_name(random_gen: random.Random) -> str:
    prefixes = ["", " ", "-", "한글 ", "kata "]
    suffixes = ["", " ", " 실습", "_01"]
    core_text = "".join(
        random_gen.choice(SAFE_DIR_ALPHABET) for _ in range(random_gen.randint(2, 10))
    )
    candidate_name = f"{random_gen.choice(prefixes)}{core_text}{random_gen.choice(suffixes)}"
    candidate_name = candidate_name.replace("/", "_").replace("\x00", "")
    if (
        not candidate_name.strip()
        or candidate_name in {".", "..", ".skeleton"}
        or candidate_name.startswith(".")
    ):
        return f"kata {random_gen.randint(1, 9999)}"
    return candidate_name


def _rand_keyword(random_gen: random.Random, forbidden_tokens: set[str]) -> str:
    prefixes = ["", "-", "--", "[", "한글-"]
    for _ in range(50):
        core_text = "".join(
            random_gen.choice(KEYWORD_ALPHABET)
            for _ in range(random_gen.randint(2, 12))
        )
        keyword = f"{random_gen.choice(prefixes)}{core_text}".strip("\r\n")
        if keyword and keyword not in forbidden_tokens:
            return keyword
    return "fallback-token"


def _dual_property(
    *,
    strategies_factory: Callable[[], dict[str, object]],
    fallback_generator: Callable[[random.Random], dict[str, object]],
    max_examples: int = 25,
    seed: int = 20261211,
) -> Callable[[Callable[..., None]], Callable[..., None]]:
    """Run with Hypothesis @given when available, else seeded stdlib loop."""

    def decorator(test_method: Callable[..., None]) -> Callable[..., None]:
        if HAS_HYPOTHESIS:
            strategy_kwargs = strategies_factory()

            @settings(max_examples=max_examples, deadline=None, database=None)
            @given(**strategy_kwargs)
            def wrapped_hypothesis(
                test_case: unittest.TestCase, **kwargs: object
            ) -> None:
                test_method(test_case, **kwargs)

            wrapped_hypothesis.__name__ = test_method.__name__
            return wrapped_hypothesis

        def wrapped_fallback(test_case: unittest.TestCase) -> None:
            random_gen = random.Random(seed)
            for iteration_index in range(FALLBACK_ITERATIONS):
                kwargs = fallback_generator(random_gen)
                with test_case.subTest(iteration=iteration_index):
                    test_method(test_case, **kwargs)

        wrapped_fallback.__name__ = test_method.__name__
        return wrapped_fallback

    return decorator


def _hyp_dir_name() -> object:
    return (
        hypothesis_strategies.text(alphabet=SAFE_DIR_ALPHABET, min_size=1, max_size=14)
        .filter(lambda text: text not in {".", "..", ".skeleton"})
        .filter(lambda text: not text.startswith(".") and bool(text.strip()))
    )


def _hyp_keyword(forbidden_tokens: set[str]) -> object:
    return hypothesis_strategies.text(
        alphabet=KEYWORD_ALPHABET, min_size=1, max_size=14
    ).filter(lambda text: text not in forbidden_tokens)


class TestScriptsStaticAndMetadata(unittest.TestCase):
    """Verify static syntax, linters, CLI audit contracts, .gitignore, and manifest hygiene."""

    def test_all_scripts_exist_executable_and_pass_bash_n(self) -> None:
        """Verify all six canonical scripts exist, are executable, and pass bash -n syntax checks."""
        for script_name in SCRIPT_NAMES:
            script_path = SCRIPTS_DIR / script_name
            self.assertTrue(script_path.is_file(), f"missing script: {script_path}")
            self.assertTrue(
                os.access(script_path, os.X_OK), f"script not executable: {script_path}"
            )
            syntax_result = subprocess.run(
                ["bash", "-n", str(script_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                syntax_result.returncode,
                0,
                f"bash -n failed for {script_name}: {syntax_result.stderr}",
            )

    def test_all_scripts_pass_shellcheck(self) -> None:
        """Verify all six canonical scripts pass shellcheck with zero findings."""
        shellcheck_bin = Path.home() / "githubs" / "bin" / "shellcheck"
        if not shellcheck_bin.exists():
            discovered = shutil.which("shellcheck")
            if not discovered:
                self.skipTest("shellcheck not found")
            shellcheck_bin = Path(discovered)
        lint_result = subprocess.run(
            [str(shellcheck_bin), *(str(SCRIPTS_DIR / name) for name in SCRIPT_NAMES)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            lint_result.returncode,
            0,
            f"shellcheck reported issues:\n{lint_result.stdout}\n{lint_result.stderr}",
        )

    def test_all_scripts_pass_cli_audit_strict(self) -> None:
        """Verify all six canonical scripts pass cli-audit --strict CLI contracts."""
        cli_audit_bin = Path.home() / "githubs" / "bin" / "cli-audit"
        if not cli_audit_bin.exists():
            self.skipTest("cli-audit not found")
        audit_result = subprocess.run(
            [
                str(cli_audit_bin),
                "--strict",
                *(str(SCRIPTS_DIR / name) for name in SCRIPT_NAMES),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            audit_result.returncode,
            0,
            f"cli-audit --strict failed:\n{audit_result.stdout}\n{audit_result.stderr}",
        )

    def test_gitignore_ignores_book_sources(self) -> None:
        """Verify .gitignore explicitly ignores .book-sources/ symlinks via git check-ignore."""
        gitignore_path = REPO_ROOT / ".gitignore"
        self.assertTrue(gitignore_path.is_file(), ".gitignore missing")
        gitignore_lines = [
            line.strip()
            for line in gitignore_path.read_text(encoding="utf-8").splitlines()
        ]
        self.assertTrue(
            any(
                ".book-sources/" in line and not line.startswith("#")
                for line in gitignore_lines
            ),
            ".gitignore must ignore .book-sources/",
        )
        with tempfile.TemporaryDirectory() as temp_root:
            repo_dir = Path(temp_root)
            subprocess.run(
                ["git", "init", "-q"],
                cwd=str(repo_dir),
                check=True,
                capture_output=True,
            )
            shutil.copy2(gitignore_path, repo_dir / ".gitignore")
            book_sources_dir = repo_dir / ".book-sources"
            book_sources_dir.mkdir()
            dummy_target = repo_dir / "dummy_target"
            dummy_target.mkdir()
            os.symlink(str(dummy_target), book_sources_dir / "sample-book")
            ignore_check = subprocess.run(
                ["git", "check-ignore", "-q", ".book-sources/sample-book"],
                cwd=str(repo_dir),
                check=False,
            )
            self.assertEqual(
                ignore_check.returncode,
                0,
                ".book-sources symlink not ignored by .gitignore",
            )

    def _assert_linked_package_entries(
        self,
        oss_dir: Path,
        linked_packages: list[dict[str, object]],
    ) -> None:
        for package_entry in linked_packages:
            symlink_relative_path = str(package_entry["symlink"])
            target_relative_path = str(package_entry["target"])
            self.assertTrue(
                (REPO_ROOT / symlink_relative_path).exists(), symlink_relative_path
            )
            self.assertTrue((oss_dir / target_relative_path).exists(), target_relative_path)
            doc_paths = package_entry.get("doc_paths", [])
            assert isinstance(doc_paths, list)
            for doc_relative_path in doc_paths:
                self.assertTrue(
                    (REPO_ROOT / str(doc_relative_path)).exists(), str(doc_relative_path)
                )

    def _assert_book_oss_bindings(
        self,
        oss_dir: Path,
        book_bindings: dict[str, dict[str, object]],
        migrated_slugs: set[str],
    ) -> None:
        for book_name, binding_info in book_bindings.items():
            oss_packages = binding_info.get("oss_packages", [])
            assert isinstance(oss_packages, list)
            for package_entry in oss_packages:
                slug = str(package_entry["slug"])
                self.assertNotIn(
                    slug, migrated_slugs, f"{book_name} still references {slug}"
                )
                local_path = str(package_entry["local_path"])
                central_path = str(package_entry["central_path"])
                self.assertTrue((REPO_ROOT / local_path).exists(), local_path)
                self.assertTrue((oss_dir / central_path).exists(), central_path)
                for doc_relative_path in package_entry.get("doc_paths", []):
                    self.assertTrue(
                        (REPO_ROOT / str(doc_relative_path)).exists(),
                        str(doc_relative_path),
                    )

    def test_migrated_book_sources_manifest_clean(self) -> None:
        """Verify .opensource manifests exclude migrated book slugs and match live symlinks."""
        if REPO_ROOT.name not in {"handcrafted-cpp", "handcrafted-java"}:
            return
        migrated_slugs = {"ostep-code", "tlpi-dist", "Pro-Spring-7"}
        oss_dir = REPO_ROOT / ".opensource"
        actual_symlinks = sorted(
            entry.name for entry in oss_dir.iterdir() if entry.is_symlink()
        )
        for manifest_name in ("MANIFEST.json", "BOOK_OSS_MAP.json"):
            manifest_path = oss_dir / manifest_name
            self.assertTrue(manifest_path.is_file(), f"missing {manifest_path}")
            manifest_doc = json.loads(manifest_path.read_text(encoding="utf-8"))
            linked_packages = manifest_doc["linked_packages"]
            slugs = sorted(pkg["slug"] for pkg in linked_packages)
            self.assertEqual(manifest_doc["linked_packages_count"], len(linked_packages))
            self.assertTrue(
                migrated_slugs.isdisjoint(slugs),
                f"migrated slug left in {manifest_name}",
            )
            self.assertEqual(slugs, actual_symlinks)
            self._assert_linked_package_entries(oss_dir, linked_packages)
            self._assert_book_oss_bindings(
                oss_dir, manifest_doc.get("book_oss_bindings", {}), migrated_slugs
            )


class TestHelpLocateSnippetsRegression(unittest.TestCase):
    """Verify regression, CLI flag, NO_COLOR, GREP_OPTIONS, and delegation contracts."""

    def test_help_sh_idempotency_and_flags(self) -> None:
        """Verify help.sh output idempotency, --help/--version flags, and exit-2 usage errors."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            for cli_args in ([], ["-h"], ["--help"]):
                first_run = _run_script("help.sh", cli_args, workspace_dir, temp_probe_dir)
                second_run = _run_script("help.sh", cli_args, workspace_dir, temp_probe_dir)
                self.assertEqual(first_run.returncode, 0)
                self.assertEqual(first_run.returncode, second_run.returncode)
                self.assertEqual(first_run.stdout, second_run.stdout)
                self.assertEqual(first_run.stderr, "")
                self.assertEqual(second_run.stderr, "")
                self.assertIn("./scripts/run.sh", first_run.stdout)
                self.assertEqual(os.listdir(temp_probe_dir), [])
            for version_args in (["-V"], ["--version"]):
                version_run = _run_script(
                    "help.sh", version_args, workspace_dir, temp_probe_dir
                )
                self.assertEqual(version_run.returncode, 0)
                self.assertEqual(version_run.stdout.strip(), "help.sh 2.0.0")
                self.assertEqual(version_run.stderr, "")
            for bad_args in (["--unknown-flag"], ["-z"], ["extra"], ["-h", "extra"]):
                error_run = _run_script("help.sh", bad_args, workspace_dir, temp_probe_dir)
                self.assertEqual(error_run.returncode, 2)
                self.assertNotEqual(error_run.stderr.strip(), "")

    def test_locate_sh_missing_dirs_and_edge_cases(self) -> None:
        """Verify locate.sh handles missing roots, Unicode paths, POSIX --, and usage errors."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            empty_run = _run_script("locate.sh", ["--tree"], workspace_dir, temp_probe_dir)
            self.assertEqual(empty_run.returncode, 0)
            self.assertEqual(empty_run.stdout, "")

            kata_dir = workspace_dir / "practice" / "도서 1" / "01 장"
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.py").write_text(
                "print('hello -flag [item]')\n", encoding="utf-8"
            )

            default_run = _run_script("locate.sh", [], workspace_dir, temp_probe_dir)
            tree_run = _run_script("locate.sh", ["--tree"], workspace_dir, temp_probe_dir)
            empty_arg_run = _run_script("locate.sh", [""], workspace_dir, temp_probe_dir)
            self.assertEqual(default_run.returncode, 0)
            self.assertEqual(default_run.stdout, tree_run.stdout)
            self.assertEqual(empty_arg_run.returncode, 0)
            self.assertEqual(empty_arg_run.stdout, tree_run.stdout)
            self.assertIn("practice/도서 1/01 장/main.py", default_run.stdout)

            dash_first = _run_script(
                "locate.sh", ["--", "-flag"], workspace_dir, temp_probe_dir
            )
            dash_second = _run_script(
                "locate.sh", ["--", "-flag"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(dash_first.returncode, 0)
            self.assertEqual(dash_first.stdout, dash_second.stdout)
            self.assertIn("-flag", dash_first.stdout)

            for bad_args in (["-flag"], ["--unknown-flag"], ["a", "b"], ["--"]):
                bad_run = _run_script("locate.sh", bad_args, workspace_dir, temp_probe_dir)
                self.assertEqual(bad_run.returncode, 2, f"expected exit 2 for {bad_args}")
                self.assertNotEqual(bad_run.stderr.strip(), "")
            self.assertEqual(
                _run_script("locate.sh", ["--help"], workspace_dir, temp_probe_dir).returncode,
                0,
            )
            for version_args in (["-V"], ["--version"]):
                version_run = _run_script(
                    "locate.sh", version_args, workspace_dir, temp_probe_dir
                )
                self.assertEqual(version_run.returncode, 0)
                self.assertEqual(version_run.stdout.strip(), "locate.sh 2.0.0")
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def test_snippets_sh_fallback_and_doctree_delegation(self) -> None:
        """Verify snippets.sh offline fallback, doctree-only flag errors, and exec delegation."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()

            self.assertEqual(
                _run_script("snippets.sh", [], workspace_dir, temp_probe_dir).returncode, 0
            )

            practice_dir = workspace_dir / "practice" / "한글 책"
            practice_dir.mkdir(parents=True)
            (practice_dir / "main.py").write_text(
                "# @snippet demo_func -flag\n", encoding="utf-8"
            )

            first_run = _run_script("snippets.sh", [], workspace_dir, temp_probe_dir)
            second_run = _run_script("snippets.sh", [""], workspace_dir, temp_probe_dir)
            self.assertEqual(first_run.returncode, 0)
            self.assertEqual(second_run.returncode, 0)
            self.assertEqual(first_run.stdout, second_run.stdout)
            self.assertIn("demo_func", first_run.stdout)

            dash_run = _run_script(
                "snippets.sh", ["--", "-flag"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(dash_run.returncode, 0)
            self.assertIn("-flag", dash_run.stdout)

            self._assert_snippets_error_and_meta_flags(workspace_dir, temp_probe_dir)
            self._assert_snippets_doctree_delegation(workspace_dir, temp_probe_dir)

    def _assert_snippets_error_and_meta_flags(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        for doctree_args in (
            ["--status"],
            ["--verify", "sym"],
            ["--export"],
            ["--export", "--export-path", "dashboard.md"],
            ["--export-blog", "--export-blog-dir", "blog", "--include-unverified"],
            ["--list"],
        ):
            error_run = _run_script(
                "snippets.sh", doctree_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(error_run.returncode, 1, f"expected exit 1 for {doctree_args}")
            self.assertIn("doctree", error_run.stderr)

        for usage_args in (["--unknown-flag"], ["-z"], ["a", "b"], ["--"]):
            usage_run = _run_script(
                "snippets.sh", usage_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(usage_run.returncode, 2, f"expected exit 2 for {usage_args}")
            self.assertNotEqual(usage_run.stderr.strip(), "")

        self.assertEqual(
            _run_script("snippets.sh", ["--help"], workspace_dir, temp_probe_dir).returncode,
            0,
        )
        for version_args in (["-V"], ["--version"]):
            version_run = _run_script(
                "snippets.sh", version_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(version_run.returncode, 0)
            self.assertEqual(version_run.stdout.strip(), "snippets.sh 2.0.0")

    def _assert_snippets_doctree_delegation(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        stub_bin_dir = workspace_dir / "stub_bin"
        create_stub_command(
            stub_bin_dir,
            "doctree",
            "#!/usr/bin/env bash\nprintf 'MOCK:%s\\n' \"$*\"\nexit 7\n",
        )
        first_mock = _run_script(
            "snippets.sh",
            ["--verify", "my_sym"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        second_mock = _run_script(
            "snippets.sh",
            ["--verify", "my_sym"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        self.assertEqual(first_mock.returncode, 7)
        self.assertEqual(first_mock.stdout, "MOCK:snippet --verify my_sym\n")
        self.assertEqual(first_mock.stdout, second_mock.stdout)

        export_mock = _run_script(
            "snippets.sh",
            ["--export", "--export-path", "out.md"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        self.assertEqual(export_mock.returncode, 7)
        self.assertEqual(export_mock.stdout, "MOCK:snippet --export --export-path out.md\n")
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_search_script_env_hardening(
        self,
        script_name: str,
        track_root: Path,
        other_cwd: Path,
        temp_probe_dir: Path,
    ) -> None:
        color_outcome = execute_script(
            script_name,
            ["track_token"],
            track_root,
            temp_probe_dir,
            RunOptions(no_color="1", extra_env={"GREP_OPTIONS": "--color=always"}),
        )
        self.assertEqual(color_outcome.returncode, 0, color_outcome.stderr)
        self.assertIn("track_token", color_outcome.stdout)
        self.assertNotIn("\x1b[", color_outcome.stdout)

        invert_hit = execute_script(
            script_name,
            ["track_token"],
            track_root,
            temp_probe_dir,
            RunOptions(extra_env={"GREP_OPTIONS": "-v"}),
        )
        invert_miss = execute_script(
            script_name,
            ["NONEXISTENT_TOKEN_999"],
            track_root,
            temp_probe_dir,
            RunOptions(extra_env={"GREP_OPTIONS": "-v"}),
        )
        self.assertEqual(invert_hit.returncode, 0)
        self.assertIn("track_token", invert_hit.stdout)
        self.assertEqual(invert_miss.stdout, "")

        track_outcome = execute_script(
            script_name,
            ["track_token"],
            other_cwd,
            temp_probe_dir,
            RunOptions(extra_env={"FREERIDE_TRACK_ROOT": str(track_root)}),
        )
        self.assertEqual(track_outcome.returncode, 0, track_outcome.stderr)
        self.assertIn("track_token", track_outcome.stdout)

    def test_locate_and_snippets_grep_options_no_color_and_track_root(self) -> None:
        """Verify locate.sh and snippets.sh neutralize GREP_OPTIONS/NO_COLOR and honor track root."""
        with tempfile.TemporaryDirectory() as temp_root:
            base_dir = Path(temp_root)
            track_root = base_dir / "track"
            other_cwd = base_dir / "other_cwd"
            temp_probe_dir = base_dir / "temp_probe"
            (track_root / "practice" / "demo").mkdir(parents=True)
            other_cwd.mkdir()
            temp_probe_dir.mkdir()
            (track_root / "practice" / "demo" / "main.py").write_text(
                "# @snippet track_token\nprint('track_token')\n", encoding="utf-8"
            )

            for script_name in ("locate.sh", "snippets.sh"):
                self._assert_search_script_env_hardening(
                    script_name, track_root, other_cwd, temp_probe_dir
                )

            stub_bin_dir = base_dir / "stub_bin"
            create_stub_command(
                stub_bin_dir,
                "doctree",
                "#!/usr/bin/env bash\nprintf '%s\\n' \"$@\"\n",
            )
            delegated = execute_script(
                "snippets.sh",
                ["--status"],
                other_cwd,
                temp_probe_dir,
                RunOptions(
                    extra_bin=stub_bin_dir,
                    extra_env={"FREERIDE_TRACK_ROOT": str(track_root)},
                ),
            )
            self.assertEqual(delegated.returncode, 0, delegated.stderr)
            self.assertEqual(
                delegated.stdout.splitlines(),
                ["snippet", f"--path={track_root}", "--status"],
            )


class TestResetRegression(unittest.TestCase):
    """Verify reset.sh path handling, symlink defenses, and idempotency regressions."""

    def _seed_special_reset_katas(
        self, workspace_dir: Path, special_names: list[str]
    ) -> None:
        for index, kata_name in enumerate(special_names):
            kata_dir = workspace_dir / "practice" / kata_name
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            original_bytes = f"# clean {index}\nprint({index})\n".encode()
            (skeleton_dir / "main.py").write_bytes(original_bytes)
            (skeleton_dir / "test.sql").write_bytes(b"SELECT 1;\n")
            (kata_dir / "main.py").write_bytes(b"BROKEN")
            (kata_dir / "main.py").chmod(0o444)
            outside_file = workspace_dir / f"outside_{index}.txt"
            outside_file.write_text("DO NOT OVERWRITE", encoding="utf-8")
            os.symlink(str(outside_file), kata_dir / "test.sql")

    def _assert_special_katas_restored(
        self, workspace_dir: Path, special_names: list[str]
    ) -> None:
        for index, kata_name in enumerate(special_names):
            kata_dir = workspace_dir / "practice" / kata_name
            self.assertEqual(
                (kata_dir / "main.py").read_bytes(),
                f"# clean {index}\nprint({index})\n".encode(),
            )
            self.assertEqual(stat.S_IMODE((kata_dir / "main.py").stat().st_mode), 0o644)
            self.assertFalse((kata_dir / "test.sql").is_symlink())
            self.assertEqual((kata_dir / "test.sql").read_bytes(), b"SELECT 1;\n")
            self.assertEqual(
                (workspace_dir / f"outside_{index}.txt").read_text(encoding="utf-8"),
                "DO NOT OVERWRITE",
            )

    def _assert_reset_usage_and_version_flags(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        for usage_args in ([], [""], ["practice", "extra"], ["--unknown-flag"], ["-dash-kata"]):
            self.assertEqual(
                _run_script(
                    "reset.sh", usage_args, workspace_dir, temp_probe_dir
                ).returncode,
                2,
                f"expected exit 2 for {usage_args}",
            )
        self.assertEqual(
            _run_script(
                "reset.sh", ["nonexistent_xyz"], workspace_dir, temp_probe_dir
            ).returncode,
            1,
        )
        self.assertEqual(
            _run_script("reset.sh", ["--help"], workspace_dir, temp_probe_dir).returncode,
            0,
        )
        for version_args in (["-V"], ["--version"]):
            version_run = _run_script(
                "reset.sh", version_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(version_run.returncode, 0)
            self.assertEqual(version_run.stdout.strip(), "reset.sh 2.0.0")
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def test_reset_sh_special_paths_symlinks_and_errors(self) -> None:
        """Verify reset.sh restores special-character paths idempotently and rejects bad usage."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            special_names = [
                " leading space ",
                "-dash-kata",
                "한글 공백 (실습) [1]",
                "line1\nline2",
            ]
            self._seed_special_reset_katas(workspace_dir, special_names)

            first_run = _run_script("reset.sh", ["practice/"], workspace_dir, temp_probe_dir)
            first_snapshot = collect_tree_snapshot(workspace_dir / "practice")
            second_run = _run_script("reset.sh", ["practice"], workspace_dir, temp_probe_dir)
            second_snapshot = collect_tree_snapshot(workspace_dir / "practice")

            self.assertEqual(first_run.returncode, 0, first_run.stderr)
            self.assertEqual(second_run.returncode, 0, second_run.stderr)
            self.assertEqual(first_run.stdout, second_run.stdout)
            self.assertEqual(first_snapshot, second_snapshot)
            self._assert_special_katas_restored(workspace_dir, special_names)

            dash_relative = _run_script(
                "reset.sh", ["--", "-dash-kata"], workspace_dir, temp_probe_dir
            )
            self.assertEqual(dash_relative.returncode, 0, dash_relative.stderr)

            collision_kata = workspace_dir / "practice" / "dir_collision"
            (collision_kata / ".skeleton").mkdir(parents=True)
            (collision_kata / ".skeleton" / "main.py").write_text("ok\n", encoding="utf-8")
            (collision_kata / "main.py").mkdir()
            collision_run = _run_script(
                "reset.sh", [str(collision_kata)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(collision_run.returncode, 1)
            self.assertTrue((collision_kata / "main.py").is_dir())
            self.assertEqual(list(collision_kata.glob(".reset.*")), [])
            self._assert_reset_usage_and_version_flags(workspace_dir, temp_probe_dir)

    def test_reset_sh_cwe59_symlink_to_directory_no_escape(self) -> None:
        """Verify reset.sh replaces destination directory symlinks without touching external dirs."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            external_dir = workspace_dir / "external_victim_dir"
            external_dir.mkdir()
            chained_link = workspace_dir / "chained_dir_link"
            os.symlink(str(external_dir), chained_link)

            kata_dir = workspace_dir / "practice" / "cwe59_kata"
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            (skeleton_dir / "main.py").write_bytes(b"print('restored')\n")
            helper_skeleton_file = skeleton_dir / "tool.sh"
            helper_skeleton_file.write_bytes(b"#!/bin/sh\necho ok\n")
            helper_skeleton_file.chmod(0o755)

            os.symlink(str(external_dir), kata_dir / "main.py")
            os.symlink(str(chained_link), kata_dir / "tool.sh")

            first_run = _run_script(
                "reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
            )
            second_run = _run_script(
                "reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(first_run.returncode, 0, first_run.stderr)
            self.assertEqual(second_run.returncode, 0, second_run.stderr)
            self.assertEqual(os.listdir(external_dir), [])
            self.assertTrue(chained_link.is_symlink())
            self.assertFalse((kata_dir / "main.py").is_symlink())
            self.assertEqual((kata_dir / "main.py").read_bytes(), b"print('restored')\n")
            self.assertEqual(stat.S_IMODE((kata_dir / "main.py").stat().st_mode), 0o644)
            self.assertFalse((kata_dir / "tool.sh").is_symlink())
            self.assertEqual((kata_dir / "tool.sh").read_bytes(), b"#!/bin/sh\necho ok\n")
            self.assertEqual(stat.S_IMODE((kata_dir / "tool.sh").stat().st_mode), 0o755)
            self.assertEqual(list(kata_dir.glob(".reset.*")), [])
            self.assertEqual(os.listdir(temp_probe_dir), [])


class TestRunAndTestRegression(unittest.TestCase):
    """Verify multi-language run.sh/test.sh dispatch, SQL verification, and zero temp leaks."""

    def _assert_run_cpp_cases(self, workspace_dir: Path, temp_probe_dir: Path) -> None:
        cpp_ok_dir = workspace_dir / "practice" / "한글 C++ 실습"
        cpp_ok_dir.mkdir(parents=True)
        (cpp_ok_dir / "main.cpp").write_text(
            "#include <cstdio>\n"
            "int main(int argc, char** argv) {\n"
            '  std::printf("CPP:%s\\n", argc > 1 ? argv[1] : "none");\n'
            "  return 0;\n"
            "}\n",
            encoding="utf-8",
        )
        first_run = _run_script(
            "run.sh", [str(cpp_ok_dir), "arg 1"], workspace_dir, temp_probe_dir
        )
        self.assertEqual(os.listdir(temp_probe_dir), [], "TMPDIR leaked after run.sh cpp ok")
        second_run = _run_script(
            "run.sh", [str(cpp_ok_dir), "arg 1"], workspace_dir, temp_probe_dir
        )
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after 2nd run.sh cpp ok"
        )
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        self.assertEqual(first_run.stdout, "CPP:arg 1\n")
        self.assertEqual(first_run, second_run)

        cpp_exit_dir = workspace_dir / "practice" / "-cpp-rc"
        cpp_exit_dir.mkdir(parents=True)
        (cpp_exit_dir / "main.cpp").write_text(
            "int main() { return 19; }\n", encoding="utf-8"
        )
        shortcut_run = _run_script(
            "run.sh", ["--", "-cpp-rc"], workspace_dir, temp_probe_dir
        )
        direct_run = _run_script(
            "run.sh", [str(cpp_exit_dir / "main.cpp")], workspace_dir, temp_probe_dir
        )
        self.assertEqual(shortcut_run.returncode, 19)
        self.assertEqual(direct_run.returncode, 19)
        self.assertEqual(os.listdir(temp_probe_dir), [], "TMPDIR leaked after run.sh cpp rc")

        cpp_broken_dir = workspace_dir / "practice" / "cpp broken"
        cpp_broken_dir.mkdir(parents=True)
        (cpp_broken_dir / "main.cpp").write_text(
            "int main( { BROKEN\n", encoding="utf-8"
        )
        error_run = _run_script(
            "run.sh", [str(cpp_broken_dir)], workspace_dir, temp_probe_dir
        )
        self.assertNotEqual(error_run.returncode, 0)
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after run.sh compile error"
        )

    def _assert_run_java_python_sql_cases(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        stub_bin_dir = workspace_dir / "stub_bin"
        create_stub_command(
            stub_bin_dir,
            "java",
            "#!/usr/bin/env bash\nprintf 'JAVA:%s|%s\\n' \"$1\" \"${2:-}\"\nexit 0\n",
        )
        java_dir = workspace_dir / "practice" / "자바 실습"
        java_dir.mkdir(parents=True)
        (java_dir / "main.java").write_text("class Main {}\n", encoding="utf-8")
        java_first = _run_script(
            "run.sh",
            [str(java_dir), "hello"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        java_second = _run_script(
            "run.sh",
            [str(java_dir), "hello"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        self.assertEqual(java_first.returncode, 0)
        self.assertEqual(java_first.stdout, java_second.stdout)
        self.assertIn("main.java|hello", java_first.stdout)

        python_dir = workspace_dir / "practice" / "파이썬 실습"
        python_dir.mkdir(parents=True)
        (python_dir / "main.py").write_text(
            "import sys\nprint('PY:' + ','.join(sys.argv[1:]))\n", encoding="utf-8"
        )
        python_first_run = _run_script(
            "run.sh", [str(python_dir), "--help", "-v"], workspace_dir, temp_probe_dir
        )
        python_second_run = _run_script(
            "run.sh",
            [str(python_dir / "main.py"), "--help", "-v"],
            workspace_dir,
            temp_probe_dir,
        )
        self.assertEqual(python_first_run.returncode, 0)
        self.assertEqual(python_first_run.stdout, "PY:--help,-v\n")
        self.assertEqual(python_first_run.stdout, python_second_run.stdout)

    def _assert_run_sql_and_error_cases(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        sql_dir = workspace_dir / "practice" / "SQL 실습"
        sql_dir.mkdir(parents=True)
        (sql_dir / "main.sql").write_text("SELECT 42;\n", encoding="utf-8")
        sql_first = _run_script("run.sh", [str(sql_dir)], workspace_dir, temp_probe_dir)
        sql_second = _run_script("run.sh", [f"{sql_dir}/"], workspace_dir, temp_probe_dir)
        self.assertEqual(sql_first.returncode, 0)
        self.assertEqual(sql_first.stdout, "SELECT 42;\n")
        self.assertEqual(sql_first.stdout, sql_second.stdout)

        empty_dir = workspace_dir / "practice" / "empty_dir"
        empty_dir.mkdir()
        (empty_dir / "README.txt").write_text("not runnable", encoding="utf-8")
        for usage_args in ([], [""], ["--"], ["--unknown-flag"], ["-cpp-rc"]):
            self.assertEqual(
                _run_script("run.sh", usage_args, workspace_dir, temp_probe_dir).returncode,
                2,
                f"expected exit 2 for {usage_args}",
            )
        for runtime_error_args in (
            ["missing_dir"],
            [str(empty_dir)],
            [str(empty_dir / "README.txt")],
        ):
            self.assertEqual(
                _run_script(
                    "run.sh", runtime_error_args, workspace_dir, temp_probe_dir
                ).returncode,
                1,
            )
        self.assertEqual(
            _run_script("run.sh", ["--help"], workspace_dir, temp_probe_dir).returncode, 0
        )
        for version_args in (["-V"], ["--version"]):
            version_run = _run_script(
                "run.sh", version_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(version_run.returncode, 0)
            self.assertEqual(version_run.stdout.strip(), "run.sh 2.0.0")
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_run_c_cases(self, workspace_dir: Path, temp_probe_dir: Path) -> None:
        c_ok_dir = workspace_dir / "practice" / "한글 C 실습"
        c_ok_dir.mkdir(parents=True)
        (c_ok_dir / "main.c").write_text(
            "#include <stdio.h>\n"
            "int main(int argc, char **argv) {\n"
            '  printf("C:%s\\n", argc > 1 ? argv[1] : "none");\n'
            "  return 0;\n"
            "}\n",
            encoding="utf-8",
        )
        first_run = _run_script(
            "run.sh", [str(c_ok_dir), "arg 1"], workspace_dir, temp_probe_dir
        )
        second_run = _run_script(
            "run.sh", [str(c_ok_dir / "main.c"), "arg 1"], workspace_dir, temp_probe_dir
        )
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        self.assertEqual(first_run.stdout, "C:arg 1\n")
        self.assertEqual(first_run, second_run)
        cpp_alt_file = c_ok_dir / "alt.cc"
        cpp_alt_file.write_text(
            '#include <cstdio>\nint main(){ std::puts("CC_OK"); return 0; }\n',
            encoding="utf-8",
        )
        cpp_alt_run = _run_script(
            "run.sh", [str(cpp_alt_file)], workspace_dir, temp_probe_dir
        )
        self.assertEqual(cpp_alt_run.returncode, 0, cpp_alt_run.stderr)
        self.assertEqual(cpp_alt_run.stdout, "CC_OK\n")
        self.assertEqual(os.listdir(temp_probe_dir), [], "TMPDIR leaked after run.sh c/cc")

    def test_run_sh_cpp_java_py_sql_and_zero_temp_leaks(self) -> None:
        """Verify run.sh dispatches C++, C, Java, Python, and SQL cleanly with zero temp leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            self._assert_run_cpp_cases(workspace_dir, temp_probe_dir)
            self._assert_run_c_cases(workspace_dir, temp_probe_dir)
            self._assert_run_java_python_sql_cases(workspace_dir, temp_probe_dir)
            self._assert_run_sql_and_error_cases(workspace_dir, temp_probe_dir)

    def _assert_test_cpp_cases(self, workspace_dir: Path, temp_probe_dir: Path) -> None:
        cpp_pass_dir = workspace_dir / "practice" / "한글 C++ 테스트"
        cpp_pass_dir.mkdir(parents=True)
        (cpp_pass_dir / "test.cpp").write_text(
            '#include <cstdio>\nint main() { std::puts("PASS"); return 0; }\n',
            encoding="utf-8",
        )
        first_run = _run_script(
            "test.sh", [str(cpp_pass_dir)], workspace_dir, temp_probe_dir
        )
        second_run = _run_script(
            "test.sh", [f"{cpp_pass_dir}/"], workspace_dir, temp_probe_dir
        )
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        self.assertEqual(first_run, second_run)
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after test.sh cpp pass"
        )

        cpp_fail_dir = workspace_dir / "practice" / "cpp fail"
        cpp_fail_dir.mkdir(parents=True)
        (cpp_fail_dir / "test.cpp").write_text(
            "int main() { return 5; }\n", encoding="utf-8"
        )
        fail_run = _run_script(
            "test.sh", [str(cpp_fail_dir)], workspace_dir, temp_probe_dir
        )
        self.assertEqual(fail_run.returncode, 5)
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after test.sh cpp fail"
        )

        cpp_error_dir = workspace_dir / "practice" / "cpp syntax error"
        cpp_error_dir.mkdir(parents=True)
        (cpp_error_dir / "test.cpp").write_text("syntax error ;;;\n", encoding="utf-8")
        compile_error_run = _run_script(
            "test.sh", [str(cpp_error_dir)], workspace_dir, temp_probe_dir
        )
        self.assertNotEqual(compile_error_run.returncode, 0)
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after test.sh compile error"
        )

    def _assert_test_java_and_sql_cases(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        stub_bin_dir = workspace_dir / "stub_bin"
        create_stub_command(
            stub_bin_dir,
            "java",
            "#!/usr/bin/env bash\nprintf 'JTEST:%s\\n' \"$1\"\nexit 0\n",
        )
        java_dir = workspace_dir / "practice" / "자바 테스트"
        java_dir.mkdir(parents=True)
        (java_dir / "test.java").write_text("class Test {}\n", encoding="utf-8")
        java_first = _run_script(
            "test.sh",
            [str(java_dir)],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        java_second = _run_script(
            "test.sh",
            [str(java_dir)],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        self.assertEqual(java_first.returncode, 0)
        self.assertEqual(java_first.stdout, java_second.stdout)

        sql_ok_dir = workspace_dir / "practice" / "SQL 테스트"
        sql_ok_dir.mkdir(parents=True)
        (sql_ok_dir / "test.sql").write_text("explain select 1;\n", encoding="utf-8")
        sql_first = _run_script("test.sh", [str(sql_ok_dir)], workspace_dir, temp_probe_dir)
        sql_second = _run_script(
            "test.sh", [f"{sql_ok_dir}/"], workspace_dir, temp_probe_dir
        )
        self.assertEqual(sql_first.returncode, 0)
        self.assertEqual(sql_first.stdout, sql_second.stdout)
        self.assertNotIn("//test.sql", sql_second.stdout)

        sql_bad_dir = workspace_dir / "practice" / "SQL 실패"
        sql_bad_dir.mkdir(parents=True)
        (sql_bad_dir / "test.sql").write_text("-- empty comment only\n", encoding="utf-8")
        sql_bad = _run_script("test.sh", [str(sql_bad_dir)], workspace_dir, temp_probe_dir)
        self.assertNotEqual(sql_bad.returncode, 0)
        self.assertNotEqual(sql_bad.stderr.strip(), "")
        self._assert_test_usage_and_version_flags(workspace_dir, temp_probe_dir, sql_ok_dir)

    def _assert_test_usage_and_version_flags(
        self, workspace_dir: Path, temp_probe_dir: Path, sql_ok_dir: Path
    ) -> None:
        for usage_args in ([], [""], ["--"], ["--unknown-flag"], [str(sql_ok_dir), "extra"]):
            self.assertEqual(
                _run_script(
                    "test.sh", usage_args, workspace_dir, temp_probe_dir
                ).returncode,
                2,
                f"expected exit 2 for {usage_args}",
            )
        self.assertEqual(
            _run_script(
                "test.sh", ["missing_xyz"], workspace_dir, temp_probe_dir
            ).returncode,
            1,
        )
        self.assertEqual(
            _run_script("test.sh", ["--help"], workspace_dir, temp_probe_dir).returncode,
            0,
        )
        for version_args in (["-V"], ["--version"]):
            version_run = _run_script(
                "test.sh", version_args, workspace_dir, temp_probe_dir
            )
            self.assertEqual(version_run.returncode, 0)
            self.assertEqual(version_run.stdout.strip(), "test.sh 2.0.0")
        self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_test_c_cases(self, workspace_dir: Path, temp_probe_dir: Path) -> None:
        c_pass_dir = workspace_dir / "practice" / "한글 C 테스트"
        c_pass_dir.mkdir(parents=True)
        (c_pass_dir / "test.c").write_text(
            '#include <stdio.h>\nint main(void) { puts("C_PASS"); return 0; }\n',
            encoding="utf-8",
        )
        first_run = _run_script("test.sh", [str(c_pass_dir)], workspace_dir, temp_probe_dir)
        second_run = _run_script(
            "test.sh", [str(c_pass_dir / "test.c")], workspace_dir, temp_probe_dir
        )
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        self.assertEqual(first_run.stdout, "C_PASS\n")
        self.assertEqual(first_run, second_run)
        c_fail_dir = workspace_dir / "practice" / "c fail"
        c_fail_dir.mkdir(parents=True)
        (c_fail_dir / "test.c").write_text(
            "int main(void) { return 7; }\n", encoding="utf-8"
        )
        fail_run = _run_script("test.sh", [str(c_fail_dir)], workspace_dir, temp_probe_dir)
        self.assertEqual(fail_run.returncode, 7)
        self.assertEqual(
            os.listdir(temp_probe_dir), [], "TMPDIR leaked after test.sh c cases"
        )

    def test_test_sh_cpp_java_py_sql_and_zero_temp_leaks(self) -> None:
        """Verify test.sh dispatches C++, C, Java, and SQL tests cleanly with zero temp leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            self._assert_test_cpp_cases(workspace_dir, temp_probe_dir)
            self._assert_test_c_cases(workspace_dir, temp_probe_dir)
            self._assert_test_java_and_sql_cases(workspace_dir, temp_probe_dir)

    def test_sql_block_comments_grep_options_and_shell_ts_js_dispatch(self) -> None:
        """Verify SQL block/word-boundary checks, JEP 330 @argfile, and sh/ts/js dispatch."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            self._assert_sql_block_comment_and_grep_options(workspace_dir, temp_probe_dir)
            self._assert_test_java_atfile_and_sql_word_boundaries(
                workspace_dir, temp_probe_dir
            )
            self._assert_shell_typescript_javascript_dispatch(workspace_dir, temp_probe_dir)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_test_java_atfile_and_sql_word_boundaries(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        stub_bin_dir = workspace_dir / "java_atfile_bin"
        create_stub_command(
            stub_bin_dir,
            "java",
            '#!/usr/bin/env bash\ncase "$1" in @*) exit 99 ;; esac\nprintf \'JAT:%s\\n\' "$1"\n',
        )
        (workspace_dir / "@evil.java").write_text("class EvilTest {}\n", encoding="utf-8")
        atfile_outcome = _run_script(
            "test.sh",
            ["@evil.java"],
            workspace_dir,
            temp_probe_dir,
            extra_bin=stub_bin_dir,
        )
        self.assertEqual(atfile_outcome.returncode, 0, atfile_outcome.stderr)
        self.assertEqual(atfile_outcome.stdout, "JAT:./@evil.java\n")

        boundary_dir = workspace_dir / "practice" / "sql_word_boundary"
        boundary_dir.mkdir(parents=True)
        for non_keyword_sql in (
            "SELECTOR;\n",
            "CREATED_AT UPDATED_BY;\n",
            "MY_SELECT SUB_VALUES;\n",
            "WITHIN_BOUNDS DROPPED_FLAG;\n",
        ):
            (boundary_dir / "test.sql").write_text(non_keyword_sql, encoding="utf-8")
            boundary_outcome = execute_script(
                "test.sh", [str(boundary_dir)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(
                boundary_outcome.returncode,
                1,
                f"word-boundary bypass accepted: {non_keyword_sql!r}",
            )

    def _assert_sql_block_comment_and_grep_options(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        block_sql_dir = workspace_dir / "practice" / "sql_block"
        block_sql_dir.mkdir(parents=True)
        for blocked_sql in ("/* SELECT 1; */\n", "/*\nSELECT * FROM users;\n*/\n"):
            (block_sql_dir / "test.sql").write_text(blocked_sql, encoding="utf-8")
            blocked_outcome = execute_script(
                "test.sh", [str(block_sql_dir)], workspace_dir, temp_probe_dir
            )
            self.assertEqual(blocked_outcome.returncode, 1, blocked_sql)

        (block_sql_dir / "test.sql").write_text("SELECT 1;\n", encoding="utf-8")
        grep_valid = execute_script(
            "test.sh",
            [str(block_sql_dir)],
            workspace_dir,
            temp_probe_dir,
            RunOptions(extra_env={"GREP_OPTIONS": "-v"}),
        )
        self.assertEqual(grep_valid.returncode, 0, grep_valid.stderr)

        (block_sql_dir / "test.sql").write_text("-- comment only\n", encoding="utf-8")
        grep_invalid = execute_script(
            "test.sh",
            [str(block_sql_dir)],
            workspace_dir,
            temp_probe_dir,
            RunOptions(extra_env={"GREP_OPTIONS": "-v"}),
        )
        self.assertEqual(grep_invalid.returncode, 1)

    def _assert_shell_typescript_javascript_dispatch(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        stub_bin_dir = workspace_dir / "stub_bin"
        create_stub_command(
            stub_bin_dir,
            "tsx",
            "#!/usr/bin/env bash\nprintf 'TSX:%s|%s\\n' \"$1\" \"${2:-}\"\n",
        )
        create_stub_command(
            stub_bin_dir,
            "node",
            "#!/usr/bin/env bash\nshift\nprintf 'NODE:%s|%s\\n' \"$1\" \"${2:-}\"\n",
        )
        script_cases = (
            ("sh", "printf 'SH:%s\\n' \"${1:-ok}\"\n", "SH:arg1\n", "SH:ok\n"),
            ("ts", "console.log('ts');\n", "TSX:", "TSX:"),
            ("mts", "console.log('mts');\n", "TSX:", "TSX:"),
            ("js", "console.log('js');\n", "NODE:", "NODE:"),
            ("mjs", "console.log('mjs');\n", "NODE:", "NODE:"),
        )
        for extension, source_body, run_marker, test_marker in script_cases:
            kata_dir = workspace_dir / "practice" / f"kata_{extension}"
            kata_dir.mkdir(parents=True)
            (kata_dir / f"main.{extension}").write_text(source_body, encoding="utf-8")
            (kata_dir / f"test.{extension}").write_text(source_body, encoding="utf-8")

            run_outcome = _run_script(
                "run.sh",
                [str(kata_dir), "arg1"],
                workspace_dir,
                temp_probe_dir,
                extra_bin=stub_bin_dir,
            )
            test_outcome = _run_script(
                "test.sh",
                [str(kata_dir)],
                workspace_dir,
                temp_probe_dir,
                extra_bin=stub_bin_dir,
            )
            self.assertEqual(run_outcome.returncode, 0, f"{extension} run: {run_outcome.stderr}")
            self.assertEqual(test_outcome.returncode, 0, f"{extension} test: {test_outcome.stderr}")
            self.assertIn(run_marker, run_outcome.stdout)
            self.assertIn(test_marker, test_outcome.stdout)
        self._assert_missing_ts_js_runtimes(workspace_dir, temp_probe_dir)

    def _assert_missing_ts_js_runtimes(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        empty_bin = workspace_dir / "no_ts_js_bin"
        empty_bin.mkdir()
        ts_missing = execute_script(
            "run.sh",
            [str(workspace_dir / "practice" / "kata_ts" / "main.ts")],
            workspace_dir,
            temp_probe_dir,
            RunOptions(minimal_path_without=f"{empty_bin}:/bin"),
        )
        js_missing = execute_script(
            "test.sh",
            [str(workspace_dir / "practice" / "kata_js" / "test.js")],
            workspace_dir,
            temp_probe_dir,
            RunOptions(minimal_path_without=f"{empty_bin}:/bin"),
        )
        self.assertEqual(ts_missing.returncode, 1)
        self.assertIn("TypeScript", ts_missing.stderr)
        self.assertEqual(js_missing.returncode, 1)
        self.assertIn("JavaScript", js_missing.stderr)


class TestScriptsPropertyBased(unittest.TestCase):
    """Verify idempotency and exit-code invariants across property-generated inputs."""

    @_dual_property(
        strategies_factory=lambda: {
            "arguments": hypothesis_strategies.lists(
                hypothesis_strategies.text(
                    alphabet=KEYWORD_ALPHABET, min_size=0, max_size=12
                ),
                min_size=1,
                max_size=3,
            ).filter(lambda items: items not in (["-h"], ["--help"], ["-V"], ["--version"]))
        },
        fallback_generator=lambda random_gen: {
            "arguments": [
                _rand_keyword(random_gen, {"-h", "--help", "-V", "--version"})
                for _ in range(random_gen.randint(1, 3))
            ]
        },
        max_examples=30,
        seed=101,
    )
    def test_pbt_help_rejects_arbitrary_non_help_args(
        self, arguments: list[str]
    ) -> None:
        """Verify help.sh rejects arbitrary non-help/non-version argument lists with exit 2."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            first_run = _run_script("help.sh", arguments, workspace_dir, temp_probe_dir)
            second_run = _run_script("help.sh", arguments, workspace_dir, temp_probe_dir)
            self.assertEqual(first_run.returncode, 2)
            self.assertEqual(first_run, second_run)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    @_dual_property(
        strategies_factory=lambda: {
            "dir_name": _hyp_dir_name(),
            "keyword": _hyp_keyword({"-h", "--help", "-V", "--version", "--tree"}),
        },
        fallback_generator=lambda random_gen: {
            "dir_name": _rand_dir_name(random_gen),
            "keyword": _rand_keyword(
                random_gen, {"-h", "--help", "-V", "--version", "--tree"}
            ),
        },
        max_examples=30,
        seed=202,
    )
    def test_pbt_locate_fixed_string_and_idempotency(
        self, dir_name: str, keyword: str
    ) -> None:
        """Verify locate.sh searches arbitrary fixed strings idempotently across random paths."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / dir_name
            kata_dir.mkdir(parents=True)
            (kata_dir / "note.txt").write_text(
                f"prefix {keyword} suffix\n", encoding="utf-8"
            )

            cli_args = ["--", keyword] if keyword.startswith("-") else [keyword]
            first_run = _run_script("locate.sh", cli_args, workspace_dir, temp_probe_dir)
            second_run = _run_script("locate.sh", cli_args, workspace_dir, temp_probe_dir)
            self.assertEqual(
                first_run.returncode,
                0,
                f"failed for keyword={keyword!r}: {first_run.stderr}",
            )
            self.assertEqual(first_run.stdout, second_run.stdout)
            self.assertIn(keyword, first_run.stdout)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    @_dual_property(
        strategies_factory=lambda: {
            "dir_name": _hyp_dir_name(),
            "keyword": _hyp_keyword(
                {
                    "-h",
                    "--help",
                    "-V",
                    "--version",
                    "--status",
                    "--verify",
                    "--export",
                    "--export-blog",
                    "--list",
                }
            ),
        },
        fallback_generator=lambda random_gen: {
            "dir_name": _rand_dir_name(random_gen),
            "keyword": _rand_keyword(
                random_gen,
                {
                    "-h",
                    "--help",
                    "-V",
                    "--version",
                    "--status",
                    "--verify",
                    "--export",
                    "--export-blog",
                    "--list",
                },
            ),
        },
        max_examples=30,
        seed=303,
    )
    def test_pbt_snippets_fallback_fixed_string_and_idempotency(
        self, dir_name: str, keyword: str
    ) -> None:
        """Verify snippets.sh offline fallback matches arbitrary fixed strings idempotently."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / dir_name
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.py").write_text(f"# token: {keyword}\n", encoding="utf-8")

            cli_args = ["--", keyword] if keyword.startswith("-") else [keyword]
            first_run = _run_script("snippets.sh", cli_args, workspace_dir, temp_probe_dir)
            second_run = _run_script("snippets.sh", cli_args, workspace_dir, temp_probe_dir)
            self.assertEqual(
                first_run.returncode,
                0,
                f"failed for keyword={keyword!r}: {first_run.stderr}",
            )
            self.assertEqual(first_run.stdout, second_run.stdout)
            self.assertIn(keyword, first_run.stdout)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _corrupt_kata_entries(
        self, kata_dir: Path, corruption_spec: KataCorruptionSpec
    ) -> None:
        skeleton_dir = kata_dir / ".skeleton"
        skeleton_dir.mkdir(parents=True, exist_ok=True)
        for file_name, payload in corruption_spec.skeleton_payloads.items():
            (skeleton_dir / file_name).write_bytes(payload)
            self._apply_single_corruption(kata_dir / file_name, corruption_spec)

    def _apply_single_corruption(
        self, destination_file: Path, corruption_spec: KataCorruptionSpec
    ) -> None:
        if destination_file.exists() or destination_file.is_symlink():
            destination_file.unlink()
        if corruption_spec.mutation_kind == "overwrite":
            destination_file.write_bytes(corruption_spec.corrupt_bytes)
        elif corruption_spec.mutation_kind == "readonly":
            destination_file.write_bytes(corruption_spec.corrupt_bytes)
            destination_file.chmod(0o444)
        elif corruption_spec.mutation_kind == "symlink":
            os.symlink(str(corruption_spec.sentinel_path), destination_file)
        elif corruption_spec.mutation_kind == "symlink_dir":
            os.symlink(str(corruption_spec.sentinel_dir), destination_file)

    @_dual_property(
        strategies_factory=lambda: {
            "dir_names": hypothesis_strategies.lists(
                _hyp_dir_name(), min_size=1, max_size=3, unique=True
            ),
            "skeleton_payloads": hypothesis_strategies.fixed_dictionaries(
                {
                    "main.py": hypothesis_strategies.binary(min_size=0, max_size=80),
                    "test.py": hypothesis_strategies.binary(min_size=0, max_size=80),
                    "main.sql": hypothesis_strategies.binary(min_size=0, max_size=80),
                }
            ),
            "mutation_kind": hypothesis_strategies.sampled_from(
                ["overwrite", "delete", "readonly", "symlink", "symlink_dir"]
            ),
            "corrupt_bytes": hypothesis_strategies.binary(min_size=0, max_size=60),
        },
        fallback_generator=lambda random_gen: {
            "dir_names": list(
                dict.fromkeys(
                    _rand_dir_name(random_gen)
                    for _ in range(random_gen.randint(1, 3))
                )
            ),
            "skeleton_payloads": {
                "main.py": random_gen.randbytes(random_gen.randint(0, 80)),
                "test.py": random_gen.randbytes(random_gen.randint(0, 80)),
                "main.sql": random_gen.randbytes(random_gen.randint(0, 80)),
            },
            "mutation_kind": random_gen.choice(
                ["overwrite", "delete", "readonly", "symlink", "symlink_dir"]
            ),
            "corrupt_bytes": random_gen.randbytes(random_gen.randint(0, 60)),
        },
        max_examples=30,
        seed=404,
    )
    def test_pbt_reset_idempotency_and_corruption_recovery(
        self,
        dir_names: list[str],
        skeleton_payloads: dict[str, bytes],
        mutation_kind: str,
        corrupt_bytes: bytes,
    ) -> None:
        """Verify reset.sh recovers arbitrary corruptions idempotently without touching sentinels."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            sentinel_path = workspace_dir / "sentinel.txt"
            sentinel_path.write_bytes(b"SENTINEL")
            sentinel_dir = workspace_dir / "sentinel_dir"
            sentinel_dir.mkdir()
            corruption_spec = KataCorruptionSpec(
                skeleton_payloads=skeleton_payloads,
                mutation_kind=mutation_kind,
                corrupt_bytes=corrupt_bytes,
                sentinel_path=sentinel_path,
                sentinel_dir=sentinel_dir,
            )

            for dir_name in dir_names:
                self._corrupt_kata_entries(
                    workspace_dir / "practice" / dir_name, corruption_spec
                )

            first_run = _run_script("reset.sh", ["practice"], workspace_dir, temp_probe_dir)
            first_snapshot = collect_tree_snapshot(workspace_dir / "practice")
            second_run = _run_script("reset.sh", ["practice"], workspace_dir, temp_probe_dir)
            second_snapshot = collect_tree_snapshot(workspace_dir / "practice")

            self.assertEqual(first_run.returncode, 0, first_run.stderr)
            self.assertEqual(second_run.returncode, 0, second_run.stderr)
            self.assertEqual(first_run, second_run)
            self.assertEqual(first_snapshot, second_snapshot, "reset(reset(x)) != reset(x)")
            self.assertEqual(sentinel_path.read_bytes(), b"SENTINEL")
            self.assertEqual(os.listdir(sentinel_dir), [])
            self._assert_restored_payloads(workspace_dir, dir_names, skeleton_payloads)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_restored_payloads(
        self,
        workspace_dir: Path,
        dir_names: list[str],
        skeleton_payloads: dict[str, bytes],
    ) -> None:
        for dir_name in dir_names:
            kata_dir = workspace_dir / "practice" / dir_name
            for file_name, payload in skeleton_payloads.items():
                destination_file = kata_dir / file_name
                self.assertFalse(destination_file.is_symlink())
                self.assertEqual(destination_file.read_bytes(), payload)
                self.assertEqual(
                    stat.S_IMODE(destination_file.stat().st_mode), 0o644
                )

    @_dual_property(
        strategies_factory=lambda: {
            "dir_name": _hyp_dir_name(),
            "kind": hypothesis_strategies.sampled_from(["sql", "sql", "py"]),
            "payload": hypothesis_strategies.text(
                alphabet=KEYWORD_ALPHABET, min_size=1, max_size=40
            ),
            "exit_code": hypothesis_strategies.integers(min_value=0, max_value=125),
        },
        fallback_generator=lambda random_gen: {
            "dir_name": _rand_dir_name(random_gen),
            "kind": "py" if random_gen.random() < FALLBACK_PYTHON_RATIO else "sql",
            "payload": _rand_keyword(random_gen, set()),
            "exit_code": random_gen.randint(0, 125),
        },
        max_examples=25,
        seed=505,
    )
    def test_pbt_run_sh_idempotency_and_exit_code(
        self, dir_name: str, kind: str, payload: str, exit_code: int
    ) -> None:
        """Verify run.sh preserves stdout and exit codes idempotently across random inputs."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / dir_name
            kata_dir.mkdir(parents=True)
            if kind == "sql":
                sql_content = f"-- {payload}\nSELECT 1;\n"
                (kata_dir / "main.sql").write_text(sql_content, encoding="utf-8")
                expected_exit_code = 0
                expected_stdout = sql_content
                cli_args = [str(kata_dir)]
            else:
                (kata_dir / "main.py").write_text(
                    "import sys\n"
                    "print(sys.argv[1])\n"
                    f"sys.exit({exit_code})\n",
                    encoding="utf-8",
                )
                expected_exit_code = exit_code
                expected_stdout = f"{payload}\n"
                cli_args = [str(kata_dir), payload]

            first_run = _run_script("run.sh", cli_args, workspace_dir, temp_probe_dir)
            second_run = _run_script("run.sh", cli_args, workspace_dir, temp_probe_dir)
            self.assertEqual(first_run.returncode, expected_exit_code)
            self.assertEqual(first_run.stdout, expected_stdout)
            self.assertEqual(first_run, second_run)
            self.assertEqual(os.listdir(temp_probe_dir), [])

    @_dual_property(
        strategies_factory=lambda: {
            "dir_name": _hyp_dir_name(),
            "mode": hypothesis_strategies.sampled_from(["sql_valid", "sql_invalid", "py"]),
            "keyword": hypothesis_strategies.sampled_from(
                ["SELECT", "select", "CREATE", "INSERT", "EXPLAIN", "Explain"]
            ),
            "exit_code": hypothesis_strategies.integers(min_value=0, max_value=125),
        },
        fallback_generator=lambda random_gen: {
            "dir_name": _rand_dir_name(random_gen),
            "mode": "py"
            if random_gen.random() < FALLBACK_PYTHON_RATIO
            else random_gen.choice(["sql_valid", "sql_invalid"]),
            "keyword": random_gen.choice(
                ["SELECT", "select", "CREATE", "INSERT", "EXPLAIN", "Explain"]
            ),
            "exit_code": random_gen.randint(0, 125),
        },
        max_examples=25,
        seed=606,
    )
    def test_pbt_test_sh_idempotency_and_verdict(
        self, dir_name: str, mode: str, keyword: str, exit_code: int
    ) -> None:
        """Verify test.sh produces idempotent SQL/Python verdicts and zero temp leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / dir_name
            kata_dir.mkdir(parents=True)
            if mode == "sql_valid":
                (kata_dir / "test.sql").write_text(f"{keyword} 1;\n", encoding="utf-8")
                expected_exit_code = 0
            elif mode == "sql_invalid":
                (kata_dir / "test.sql").write_text(
                    "-- no ddl or dml here\n", encoding="utf-8"
                )
                expected_exit_code = 1
            else:
                (kata_dir / "test.py").write_text(
                    f"import sys\nsys.exit({exit_code})\n", encoding="utf-8"
                )
                expected_exit_code = exit_code

            first_run = _run_script("test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir)
            second_run = _run_script("test.sh", [str(kata_dir)], workspace_dir, temp_probe_dir)
            self.assertEqual(first_run.returncode, expected_exit_code)
            self.assertEqual(first_run, second_run)
            self.assertEqual(os.listdir(temp_probe_dir), [])


if __name__ == "__main__":
    sys.exit(unittest.main())

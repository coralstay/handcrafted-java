# ---
# title: tests/test_architectural_fitness.py
# description: Neal Ford Architectural Fitness Functions(FF-01~FF-10 · 셸 길이 · CC · 결합도 · 명명 · SSOT) 게이트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 자체 구현 피트니스 테스트는 FF-06(총 import≤15·Ce≤12), McCabe 순환복잡도(≤12),
#   셸 함수 길이(≤65줄), Python 장기 로컬·전역 변수 명명(FF-05), 프로세스 치환(`< <(find ...)`) 차단,
#   `arch-fitness.py --strict` 정본 게이트 실행, readonly 셸 상수·GREP_OPTIONS/NO_COLOR/FREERIDE_TRACK_ROOT·
#   변이 스펙 비순환 실제 스위트 정합성(private 프로브 차단), 도구 누락 시 침묵 통과 금지(`skipTest`), `ruff` 린트,
#   `doctree` SSOT 드리프트 검출(FF-10)을 강제한다.
#   출처: Neal Ford Evolutionary Fitness Functions(https://nealford.com),
#   Papadakis et al. 2019 (DOI:10.1016/bs.adcom.2018.03.015), ISO/IEC/IEEE 29119-4,
#   source-header decision-1, 『소프트웨어 아키텍처 The Hard Parts』 Ch.1–2·8, 『리팩터링 2판』 Ch.6,
#   『오브젝트』, 『클린 소프트웨어』(SRP·ADP), 『Code Complete 2』 Ch.7·8·11, 『읽기 쉬운 코드』 Ch.2–3,
#   PEP 257, ISO/IEC 25010:2023 Maintainability/Reliability, MITRE CWE-22/CWE-59,
#   OpenJDK JEP 330, POSIX.1-2024 Ch.12.2, no-color.org, Google Shell Style Guide.
# [동작] 입력: `scripts/*.sh` 6종 및 `tests/*.py` 전체 → 처리: AST/정규식 정적 분석으로
#   FF-01(Python·셸 ≤65줄), FF-02(파라미터 ≤7), FF-03(실중첩 ≤3·McCabe CC ≤12), FF-04(순환 import 0건),
#   FF-05(셸·Python 전역/인자/장기 로컬 명명), FF-06(import ≤15·Ce ≤12), FF-07(Py3.9+ 호환),
#   FF-08(`arch-fitness.py --strict`), FF-09(shellcheck/cli-audit/source-header/ruff/pipefail/readonly 상수/
#   무프로세스치환/pwd -P 격리/GREP_OPTIONS·NO_COLOR·FREERIDE_TRACK_ROOT/변이 스펙 일치),
#   FF-10(`doctree` SSOT 템플릿 드리프트 검사) 평가 →
#   출력: 모든 피트니스 규칙 위반 0건 단언
# [확인] `python3 -B -m unittest tests/test_architectural_fitness.py`, `arch-fitness.py --strict tests`,
#   `pytest -p no:cacheprovider`, `ruff check --no-cache tests`, `source-header lint --strict scripts tests` 통과.
# [한계] 동적 `importlib.import_module`은 정적 AST 분석 범위 밖이며,
#   외부 `doctree` SSOT 파일 본문 및 저장소 루트의 기존 미커밋 스캐폴드 문서 수정은 담당 경계 밖이다.
"""Architectural fitness function gates (FF-01 to FF-10) for scripts and test modules."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import ast
import re
import shutil
import subprocess
import sys
import unittest
from collections.abc import Sequence
from pathlib import Path

from tests.mutation_probes import SHELL_MUTANTS, validate_real_behavioral_test_id
from tests.script_test_harness import (
    REPO_ROOT,
    SCRIPT_NAMES,
    SCRIPTS_DIR,
    TESTS_DIR,
    available_shell_binaries,
)

MAX_FUNCTION_LINES = 65
MAX_PARAMETERS = 7
MAX_NESTING_DEPTH = 3
MAX_MCCABE_COMPLEXITY = 12
MAX_TOTAL_IMPORTS = 15
MAX_INTERNAL_FAN_OUT = 12
LONG_LIVED_LOCAL_MIN_SPAN = 5
DOCTREE_FRAGMENT_PLACEHOLDERS: tuple[tuple[str, str], ...] = (
    ("{{COMMON_KATA_RUNNER}}", "common_kata_runner.sh.frag"),
    ("{{COMMON_SEARCH_RUNNER}}", "common_search_runner.sh.frag"),
    ("{{COMMON_TOOLCHAIN_CLI}}", "common_toolchain_cli.sh.frag"),
)

FORBIDDEN_SHELL_IDENTIFIERS = frozenset(
    {
        "kdir",
        "sdir",
        "skel",
        "src",
        "dest",
        "rc",
        "out",
        "tmp_dir",
        "tmp_base",
        "fp",
        "fn",
        "tok",
        "dlen",
        "elen",
        "excl",
        "dir",
        "roots",
        "file",
        "query",
        "target",
        "candidate",
        "usage",
        "reset_kata_dir",
        "run_cpp",
        "run_file",
    }
)

FORBIDDEN_PYTHON_IDENTIFIERS = frozenset(
    {
        "res",
        "tmp",
        "kdir",
        "sdir",
        "skel",
        "dest",
        "rc",
        "tmp_dir",
        "tmp_base",
        "fp",
        "fn",
        "tok",
        "dlen",
        "elen",
        "excl",
        "td",
        "ws",
        "dp",
        "st",
        "ev",
        "rec",
        "hdr",
        "sz",
        "val",
        "cfg",
        "ctx",
        "idx",
        "cnt",
        "buf",
        "pos",
        "off",
        "chk",
        "pgroup",
        "cmd",
        "proc",
        "binfo",
        "fpath",
        "fname",
        "dname",
        "r1",
        "r2",
        "tmp_probe",
        "ver_run",
        "cc_file",
        "cc_run",
        "dash_tmp",
        "rel_tmp",
        "outside_rel",
        "victim_rel",
        "outside_abs",
        "victim_abs",
    }
)

PYTHON_310_PLUS_STDLIB_SYMBOLS = frozenset(
    {
        ("itertools", "pairwise"),
        ("itertools", "batched"),
        ("datetime", "UTC"),
        ("enum", "StrEnum"),
    }
)
PYTHON_310_PLUS_MODULES = frozenset({"tomllib"})
PYTHON_310_DATACLASS_KWARGS = frozenset({"slots", "kw_only", "match_args"})


def compute_real_nesting_depth(function_node: ast.AST) -> int:
    """Measure control-flow nesting depth without penalizing flat if/elif chains."""
    maximum_depth = 0

    def walk_body(statements: Sequence[ast.stmt], current_depth: int) -> None:
        nonlocal maximum_depth
        for statement in statements:
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            if isinstance(statement, ast.If):
                _walk_if_chain(statement, current_depth + 1)
            elif isinstance(
                statement, (ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith)
            ):
                next_depth = current_depth + 1
                maximum_depth = max(maximum_depth, next_depth)
                walk_body(statement.body, next_depth)
                walk_body(getattr(statement, "orelse", []), next_depth)
            elif isinstance(statement, ast.Try):
                next_depth = current_depth + 1
                maximum_depth = max(maximum_depth, next_depth)
                walk_body(statement.body, next_depth)
                for handler in statement.handlers:
                    walk_body(handler.body, next_depth)
                walk_body(statement.orelse, next_depth)
                walk_body(statement.finalbody, next_depth)

    def _walk_if_chain(if_node: ast.If, branch_depth: int) -> None:
        nonlocal maximum_depth
        maximum_depth = max(maximum_depth, branch_depth)
        walk_body(if_node.body, branch_depth)
        if len(if_node.orelse) == 1 and isinstance(if_node.orelse[0], ast.If):
            _walk_if_chain(if_node.orelse[0], branch_depth)
        else:
            walk_body(if_node.orelse, branch_depth)

    walk_body(getattr(function_node, "body", []), 0)
    return maximum_depth


def compute_mccabe_complexity(function_node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Compute McCabe cyclomatic complexity excluding nested function/class definitions."""
    complexity = 1
    stack: list[ast.AST] = list(function_node.body)
    while stack:
        current = stack.pop()
        if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(
            current, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)
        ):
            complexity += 1
        elif isinstance(current, ast.BoolOp):
            complexity += max(0, len(current.values) - 1)
        elif isinstance(current, ast.comprehension):
            complexity += 1 + len(current.ifs)
        stack.extend(ast.iter_child_nodes(current))
    return complexity


def count_function_parameters(function_node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Count declared function parameters excluding leading self and cls."""
    arguments = function_node.args
    regular_args = [
        arg.arg
        for arg in [*arguments.posonlyargs, *arguments.args]
        if arg.arg not in {"self", "cls"}
    ]
    total = len(regular_args) + len(arguments.kwonlyargs)
    if arguments.vararg is not None:
        total += 1
    if arguments.kwarg is not None:
        total += 1
    return total


def _is_forbidden_python_name(name: str) -> bool:
    stripped = name.lstrip("_")
    if not stripped:
        return False
    if len(stripped) == 1 and stripped.isalpha():
        return True
    return stripped in FORBIDDEN_PYTHON_IDENTIFIERS


def extract_shell_identifiers(script_text: str) -> set[str]:
    """Extract shell function and variable identifiers outside comments and heredocs."""
    identifiers: set[str] = set()
    in_heredoc = False
    for raw_line in script_text.splitlines():
        stripped = raw_line.strip()
        if in_heredoc:
            if stripped == "EOF":
                in_heredoc = False
            continue
        if "<< 'EOF'" in stripped or "<<'EOF'" in stripped:
            in_heredoc = True
            continue
        if not stripped or stripped.startswith("#"):
            continue
        code_segment = stripped.split(" #", 1)[0]
        _collect_shell_line_identifiers(code_segment, identifiers)
    return identifiers


def _collect_shell_line_identifiers(code_segment: str, identifiers: set[str]) -> None:
    func_match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*\(\)", code_segment)
    if func_match:
        identifiers.add(func_match.group(1))
    local_match = re.match(r"^local\s+(.+)$", code_segment)
    if local_match:
        for token in local_match.group(1).split():
            var_name = token.split("=", 1)[0]
            if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", var_name):
                identifiers.add(var_name)
    assign_match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)=", code_segment)
    if assign_match:
        identifiers.add(assign_match.group(1))
    for_match = re.search(r"\bfor\s+([A-Za-z_][A-Za-z0-9_]*)\s+in\b", code_segment)
    if for_match:
        identifiers.add(for_match.group(1))
    read_match = re.search(r"\bread\b.*?\s([A-Za-z_][A-Za-z0-9_]*)\s*;", code_segment)
    if read_match:
        identifiers.add(read_match.group(1))


def measure_shell_function_lengths(script_text: str) -> list[tuple[str, int]]:
    """Return (function_name, line_count) for every top-level shell function."""
    results: list[tuple[str, int]] = []
    active_name: str | None = None
    start_line = 0
    for line_number, line in enumerate(script_text.splitlines(), start=1):
        open_match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*\(\)\s*\{", line)
        if open_match:
            active_name = open_match.group(1)
            start_line = line_number
        elif active_name is not None and line == "}":
            results.append((active_name, line_number - start_line + 1))
            active_name = None
    return results


def _count_toplevel_imports_and_edges(
    syntax_tree: ast.Module,
    known_modules: frozenset[str],
    self_module: str,
) -> tuple[int, set[str]]:
    total_imports = 0
    internal_edges: set[str] = set()

    def walk_statements(statements: Sequence[ast.stmt]) -> None:
        nonlocal total_imports
        for statement in statements:
            if isinstance(statement, ast.Import):
                total_imports += 1
                _add_matching_edges(
                    [alias.name for alias in statement.names],
                    known_modules,
                    self_module,
                    internal_edges,
                )
            elif isinstance(statement, ast.ImportFrom):
                total_imports += 1
                if statement.module:
                    _add_matching_edges(
                        [statement.module], known_modules, self_module, internal_edges
                    )
            elif isinstance(statement, ast.Try):
                walk_statements(statement.body)
                for handler in statement.handlers:
                    walk_statements(handler.body)
                walk_statements(statement.orelse)
                walk_statements(statement.finalbody)

    walk_statements(syntax_tree.body)
    return total_imports, internal_edges


def _add_matching_edges(
    module_candidates: Sequence[str],
    known_modules: frozenset[str],
    self_module: str,
    internal_edges: set[str],
) -> None:
    for candidate_name in module_candidates:
        if candidate_name in known_modules and candidate_name != self_module:
            internal_edges.add(candidate_name)
        elif (
            candidate_name.startswith("tests.")
            and candidate_name[6:] in known_modules
            and candidate_name[6:] != self_module
        ):
            internal_edges.add(candidate_name[6:])


class TestArchitecturalFitnessFunctions(unittest.TestCase):
    """Enforce FF-01 through FF-10 structural, naming, Py3.9, linter, and SSOT fitness gates."""

    def test_ff01_shell_identifiers_and_function_length_limits(self) -> None:
        """Enforce shell identifier clarity and maximum shell function line count (FF-01)."""
        violations: list[str] = []
        for script_name in SCRIPT_NAMES:
            script_text = (SCRIPTS_DIR / script_name).read_text(encoding="utf-8")
            for identifier in sorted(extract_shell_identifiers(script_text)):
                if identifier in FORBIDDEN_SHELL_IDENTIFIERS or len(identifier) == 1:
                    violations.append(f"{script_name}: forbidden identifier '{identifier}'")
            for func_name, line_count in measure_shell_function_lengths(script_text):
                if line_count > MAX_FUNCTION_LINES:
                    violations.append(
                        f"{script_name}:{func_name} length={line_count} > {MAX_FUNCTION_LINES}"
                    )
        self.assertEqual(violations, [], "\n".join(violations))

    def test_ff02_to_ff07_python_metrics_coupling_naming_and_py39(self) -> None:
        """Enforce Python length, arity, nesting, McCabe CC, coupling, naming, and Py3.9 rules."""
        python_files = sorted(TESTS_DIR.glob("*.py"))
        self.assertGreaterEqual(len(python_files), 6)
        violations: list[str] = []
        import_graph: dict[str, set[str]] = {}
        known_modules = frozenset(
            {path.stem for path in python_files}
            | {f"tests.{path.stem}" for path in python_files}
        )

        for python_file in python_files:
            source_text = python_file.read_text(encoding="utf-8")
            syntax_tree = ast.parse(source_text, filename=str(python_file))
            total_imports, internal_edges = _count_toplevel_imports_and_edges(
                syntax_tree, known_modules, python_file.stem
            )
            import_graph[python_file.stem] = internal_edges
            if total_imports > MAX_TOTAL_IMPORTS:
                violations.append(
                    f"{python_file.name}: total imports={total_imports} > {MAX_TOTAL_IMPORTS}"
                )
            if len(internal_edges) > MAX_INTERNAL_FAN_OUT:
                violations.append(
                    f"{python_file.name}: internal fan-out Ce={len(internal_edges)} > {MAX_INTERNAL_FAN_OUT}"
                )
            self._check_python_tree_limits(python_file.name, syntax_tree, violations)

        cycles = self._detect_import_cycles(import_graph)
        self.assertEqual(cycles, [], f"circular imports detected: {cycles}")
        self.assertEqual(violations, [], "\n".join(violations))

    def _detect_import_cycles(self, graph: dict[str, set[str]]) -> list[list[str]]:
        visited: set[str] = set()
        active_stack: list[str] = []
        cycles: list[list[str]] = []

        def depth_first_search(node_name: str) -> None:
            visited.add(node_name)
            active_stack.append(node_name)
            for neighbor in sorted(graph.get(node_name, set())):
                if neighbor in active_stack:
                    start_index = active_stack.index(neighbor)
                    cycles.append([*active_stack[start_index:], neighbor])
                elif neighbor not in visited:
                    depth_first_search(neighbor)
            active_stack.pop()

        for module_name in sorted(graph):
            if module_name not in visited:
                depth_first_search(module_name)
        return cycles

    def _check_single_function_limits(
        self,
        file_name: str,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        violations: list[str],
    ) -> None:
        line_span = (node.end_lineno or node.lineno) - node.lineno + 1
        if line_span > MAX_FUNCTION_LINES:
            violations.append(f"{file_name}:{node.name} length={line_span} > {MAX_FUNCTION_LINES}")
        param_count = count_function_parameters(node)
        if param_count > MAX_PARAMETERS:
            violations.append(f"{file_name}:{node.name} params={param_count} > {MAX_PARAMETERS}")
        nesting_depth = compute_real_nesting_depth(node)
        if nesting_depth > MAX_NESTING_DEPTH:
            violations.append(
                f"{file_name}:{node.name} nesting={nesting_depth} > {MAX_NESTING_DEPTH}"
            )
        complexity = compute_mccabe_complexity(node)
        if complexity > MAX_MCCABE_COMPLEXITY:
            violations.append(
                f"{file_name}:{node.name} cc={complexity} > {MAX_MCCABE_COMPLEXITY}"
            )
        self._check_function_identifiers(file_name, node, violations)

    def _check_module_global_names(
        self, file_name: str, syntax_tree: ast.Module, violations: list[str]
    ) -> None:
        for statement in syntax_tree.body:
            if not isinstance(statement, ast.Assign):
                continue
            for target_node in statement.targets:
                if isinstance(target_node, ast.Name) and _is_forbidden_python_name(
                    target_node.id
                ):
                    violations.append(
                        f"{file_name}: forbidden module global '{target_node.id}'"
                    )

    def _check_py310_import(
        self, file_name: str, node: ast.Import, violations: list[str]
    ) -> None:
        for alias in node.names:
            if alias.name.split(".", 1)[0] in PYTHON_310_PLUS_MODULES:
                violations.append(f"{file_name}: py3.10+ module {alias.name}")

    def _check_python_tree_limits(
        self, file_name: str, syntax_tree: ast.Module, violations: list[str]
    ) -> None:
        self._check_module_global_names(file_name, syntax_tree, violations)
        for node in ast.walk(syntax_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self._check_single_function_limits(file_name, node, violations)
            elif isinstance(node, ast.Import):
                self._check_py310_import(file_name, node, violations)
            elif isinstance(node, ast.ImportFrom) and node.module:
                self._check_py310_import_from(file_name, node, violations)
            elif isinstance(node, ast.Call):
                self._check_py310_dataclass_call(file_name, node, violations)

    def _check_py310_import_from(
        self, file_name: str, node: ast.ImportFrom, violations: list[str]
    ) -> None:
        if node.module and node.module.split(".", 1)[0] in PYTHON_310_PLUS_MODULES:
            violations.append(f"{file_name}: py3.10+ module {node.module}")
        for alias in node.names:
            if (node.module, alias.name) in PYTHON_310_PLUS_STDLIB_SYMBOLS:
                violations.append(f"{file_name}: py3.10+ import {node.module}.{alias.name}")

    def _check_py310_dataclass_call(
        self, file_name: str, node: ast.Call, violations: list[str]
    ) -> None:
        func_name = node.func.id if isinstance(node.func, ast.Name) else ""
        if func_name != "dataclass":
            return
        for keyword in node.keywords:
            if keyword.arg in PYTHON_310_DATACLASS_KWARGS:
                violations.append(
                    f"{file_name}:{node.lineno} py3.10+ dataclass kwarg '{keyword.arg}'"
                )

    def _check_function_identifiers(
        self,
        file_name: str,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        violations: list[str],
    ) -> None:
        all_arg_names = [
            arg.arg
            for arg in [
                *node.args.posonlyargs,
                *node.args.args,
                *node.args.kwonlyargs,
            ]
            if arg.arg not in {"self", "cls"}
        ]
        for identifier in [node.name, *all_arg_names]:
            if _is_forbidden_python_name(identifier):
                violations.append(
                    f"{file_name}:{node.name} forbidden identifier '{identifier}'"
                )
        self._check_long_lived_local_names(file_name, node, violations)

    def _check_long_lived_local_names(
        self,
        file_name: str,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        violations: list[str],
    ) -> None:
        line_ranges: dict[str, list[int]] = {}
        stack: list[ast.AST] = list(node.body)
        while stack:
            current = stack.pop()
            if isinstance(
                current,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.ListComp,
                    ast.SetComp,
                    ast.DictComp,
                    ast.GeneratorExp,
                ),
            ):
                continue
            if isinstance(current, ast.Name):
                line_ranges.setdefault(current.id, []).append(
                    getattr(current, "lineno", 0)
                )
            stack.extend(ast.iter_child_nodes(current))

        for local_name, lines in sorted(line_ranges.items()):
            if (
                _is_forbidden_python_name(local_name)
                and (max(lines) - min(lines)) >= LONG_LIVED_LOCAL_MIN_SPAN
            ):
                violations.append(
                    f"{file_name}:{node.name} long-lived abbreviated local '{local_name}'"
                )

    def test_ff08_external_arch_fitness_strict_gate(self) -> None:
        """Run external arch-fitness.py --strict against tests/ and require zero violations."""
        arch_fitness_bin = (
            REPO_ROOT.parent.parent / "dev-tools" / "engineering-baselines" / "arch-fitness.py"
        )
        if not arch_fitness_bin.exists():
            self.skipTest("arch-fitness.py not found in workspace")
        completed = subprocess.run(
            [
                sys.executable,
                "-B",
                str(arch_fitness_bin),
                "--repo-root",
                str(REPO_ROOT),
                "--strict",
                "tests",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            completed.returncode,
            0,
            f"arch-fitness.py --strict failed:\n{completed.stdout}\n{completed.stderr}",
        )

    def test_ff09_shell_invariants_lint_headers_cli_audit_and_mutants(self) -> None:
        """Verify shell syntax, reliability invariants, mutant alignment, and external linters."""
        for shell_binary in available_shell_binaries():
            for script_name in SCRIPT_NAMES:
                syntax_check = subprocess.run(
                    [shell_binary, "-n", str(SCRIPTS_DIR / script_name)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    syntax_check.returncode,
                    0,
                    f"{shell_binary} -n failed on {script_name}: {syntax_check.stderr}",
                )

        self._assert_shell_reliability_and_confinement_invariants()
        self._assert_mutation_specs_aligned_with_live_scripts()
        self._assert_external_linters_and_headers_pass()

    def _assert_shell_reliability_and_confinement_invariants(self) -> None:
        for script_name in SCRIPT_NAMES:
            script_text = (SCRIPTS_DIR / script_name).read_text(encoding="utf-8")
            lines = script_text.splitlines()
            executable_lines = [
                line for line in lines if line.strip() and not line.lstrip().startswith("#")
            ]
            self.assertIn("set -euo pipefail", executable_lines, script_name)
            self.assertIn('readonly SCRIPT_NAME="$0"', executable_lines, script_name)
            self.assertIn(
                f'readonly SCRIPT_VERSION="{script_name} 2.0.0"',
                executable_lines,
                script_name,
            )
            for line in executable_lines:
                self.assertNotRegex(
                    line,
                    r"<\s*<\(",
                    f"{script_name} must not use process substitution (swallows exit codes): {line}",
                )
        reset_text = (SCRIPTS_DIR / "reset.sh").read_text(encoding="utf-8")
        self.assertIn("pwd -P", reset_text)
        self.assertIn("is_within_track_root", reset_text)
        for grep_script in ("locate.sh", "snippets.sh", "test.sh"):
            grep_text = (SCRIPTS_DIR / grep_script).read_text(encoding="utf-8")
            self.assertIn("unset GREP_OPTIONS", grep_text, grep_script)
            self.assertIn("--color=never", grep_text, grep_script)
        for search_script in ("locate.sh", "snippets.sh"):
            search_text = (SCRIPTS_DIR / search_script).read_text(encoding="utf-8")
            self.assertIn("FREERIDE_TRACK_ROOT", search_text, search_script)

    def _assert_no_private_mutation_probes(self) -> None:
        catalog_path = TESTS_DIR / "mutation_probes.py"
        catalog_tree = ast.parse(
            catalog_path.read_text(encoding="utf-8"), filename=str(catalog_path)
        )
        for statement in catalog_tree.body:
            if isinstance(statement, ast.FunctionDef):
                self.assertFalse(
                    statement.name.startswith("probe_"),
                    f"circular private probe function forbidden: {statement.name}",
                )
            elif isinstance(statement, ast.Assign):
                assigned_names = [
                    target.id for target in statement.targets if isinstance(target, ast.Name)
                ]
                self.assertNotIn("MUTATION_PROBES", assigned_names)
            elif isinstance(statement, ast.AnnAssign) and isinstance(
                statement.target, ast.Name
            ):
                self.assertNotEqual(statement.target.id, "MUTATION_PROBES")

    def _assert_mutation_specs_aligned_with_live_scripts(self) -> None:
        self._assert_no_private_mutation_probes()
        loader = unittest.TestLoader()
        for mutant in SHELL_MUTANTS:
            self.assertTrue(
                mutant.killer_test_ids,
                f"{mutant.mutant_id} missing real behavioral killer test IDs",
            )
            for test_id in mutant.killer_test_ids:
                validate_real_behavioral_test_id(test_id)
                loaded_suite = loader.loadTestsFromName(test_id)
                self.assertGreater(loaded_suite.countTestCases(), 0, test_id)
            script_lines = (SCRIPTS_DIR / mutant.script_name).read_text(
                encoding="utf-8"
            ).splitlines()
            match_count = sum(
                1
                for line in script_lines
                if not line.lstrip().startswith("#") and mutant.target_snippet in line
            )
            self.assertGreaterEqual(
                match_count,
                mutant.occurrence,
                f"{mutant.mutant_id} snippet occurrence {mutant.occurrence} not found in "
                f"{mutant.script_name}: {mutant.target_snippet!r}",
            )

    def _assert_external_linters_and_headers_pass(self) -> None:
        checked_paths = [
            *(SCRIPTS_DIR / name for name in SCRIPT_NAMES),
            *sorted(TESTS_DIR.glob("*.py")),
        ]
        self._assert_required_header_citations(checked_paths)
        self._assert_external_tool_gates(checked_paths)

    def _assert_required_header_citations(self, checked_paths: Sequence[Path]) -> None:
        required_tokens = (
            "[왜]",
            "[동작]",
            "[확인]",
            "[한계]",
            "읽기 쉬운 코드",
            "Code Complete 2",
            "POSIX.1-2024",
            "Google Shell Style Guide",
        )
        for file_path in checked_paths:
            content = file_path.read_text(encoding="utf-8")
            for required_token in required_tokens:
                self.assertIn(
                    required_token,
                    content,
                    f"{file_path.name} missing citation/section '{required_token}'",
                )

    def _resolve_gate_tool(self, bin_dir: Path, tool_name: str) -> Path | None:
        candidate_bin = bin_dir / tool_name
        if candidate_bin.exists():
            return candidate_bin
        discovered = shutil.which(tool_name)
        return Path(discovered) if discovered else None

    def _assert_external_tool_gates(self, checked_paths: Sequence[Path]) -> None:
        bin_dir = Path.home() / "githubs" / "bin"
        script_args = [str(SCRIPTS_DIR / name) for name in SCRIPT_NAMES]
        tool_checks = (
            ("shellcheck", ["-S", "style", *script_args]),
            ("cli-audit", ["--strict", *script_args]),
            (
                "source-header",
                ["lint", "--strict", *(str(path) for path in checked_paths)],
            ),
            ("ruff", ["check", "--no-cache", str(TESTS_DIR)]),
        )
        missing_tools: list[str] = []
        for label, tool_args in tool_checks:
            resolved_bin = self._resolve_gate_tool(bin_dir, label)
            if resolved_bin is None:
                missing_tools.append(label)
                continue
            tool_result = subprocess.run(
                [str(resolved_bin), *tool_args],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                tool_result.returncode,
                0,
                f"{label} failed:\n{tool_result.stdout}\n{tool_result.stderr}",
            )
        if missing_tools:
            self.skipTest(f"missing external gate tool(s): {', '.join(missing_tools)}")

    def _render_doctree_canonical_script(
        self, templates_dir: Path, script_name: str
    ) -> str:
        rendered = (templates_dir / f"{script_name}.tmpl").read_text(encoding="utf-8")
        for placeholder, fragment_name in DOCTREE_FRAGMENT_PLACEHOLDERS:
            if placeholder in rendered:
                fragment_text = (
                    (templates_dir / fragment_name).read_text(encoding="utf-8").rstrip("\n")
                )
                rendered = rendered.replace(placeholder, fragment_text)
        return rendered

    def test_ff10_doctree_ssot_script_alignment(self) -> None:
        """Verify all six scripts stay aligned with doctree SSOT templates without drift."""
        templates_dir = (
            REPO_ROOT.parent
            / "doctree"
            / "src"
            / "doctree"
            / "runtime_env"
            / "scaffold_templates"
        )
        if not templates_dir.is_dir():
            self.skipTest(f"doctree SSOT templates directory not found: {templates_dir}")

        for script_name in SCRIPT_NAMES:
            actual_text = (SCRIPTS_DIR / script_name).read_text(encoding="utf-8")
            ssot_text = self._render_doctree_canonical_script(templates_dir, script_name)
            self.assertEqual(
                actual_text,
                ssot_text,
                f"{script_name} drifted from doctree SSOT template",
            )


if __name__ == "__main__":
    sys.exit(unittest.main())

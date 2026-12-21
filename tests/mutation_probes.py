# ---
# title: tests/mutation_probes.py
# description: scripts/*.sh 6종의 60종 대표 변이체(MT-01~MT-60) 및 실제 행동 unittest 테스트 매핑 카탈로그
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 private 프로브(`MUTATION_PROBES`) 기반 변이 테스트는 실제 행동 테스트 스위트의 공백(12개
#   변이 생존)을 가리는 순환 검증 결함이 있었다. 모든 private 프로브를 전면 제거하고, 60종 변이체
#   (`MT-01`~`MT-60`) 각각을 `tests/test_*.py`의 실제 `unittest.TestCase` 행동 테스트에 직접 매핑한다.
#   출처: Papadakis et al. 2019 (DOI:10.1016/bs.adcom.2018.03.015), Jia & Harman(2011) Mutation Testing,
#   OpenJDK JEP 330 (https://openjdk.org/jeps/330), ISO/IEC/IEEE 29119-4,
#   ISTQB CTFL v4.0.1 §4.3, 『유닛 테스팅 단위 테스트』 Ch.4,
#   『리팩터링 2판』 Ch.6(모듈 추출), 『클린 소프트웨어』(SRP),
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·8·11, PEP 257,
#   MITRE CWE-22/CWE-59/CWE-367, POSIX.1-2024 Ch.12.2, Google Shell Style Guide.
# [동작] 입력: 변이체 사양(`ShellMutantSpec`)과 테스트 식별자 문자열 → 처리: 비순환 실제 행동 테스트
#   식별자 규약 검증(`validate_real_behavioral_test_id`) 및 60종 변이 카탈로그 제공 →
#   출력: `SHELL_MUTANTS` 불변 튜플 및 식별자 검증 결과
# [확인] `tests/test_shell_mutation.py` 실제 행동 테스트 스위트 기반 60/60(100%) 사살,
#   `tests/test_architectural_fitness.py`, `arch-fitness.py --strict tests`, `ruff check --no-cache tests`,
#   `source-header lint --strict scripts tests` 통과.
# [한계] 본 카탈로그는 핵심 보안·자원·정확성 불변식 60종에 집중하며, 실행 및 사살 판정은
#   `tests/test_shell_mutation.py`가 실제 행동 테스트 스위트를 직접 호출해 수행한다.
"""Declarative shell mutation catalog (MT-01 to MT-60) mapped strictly to real unittest tests."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

from dataclasses import dataclass

FORBIDDEN_MUTATION_TEST_MODULES = frozenset(
    {
        "test_shell_mutation",
        "mutation_probes",
        "test_architectural_fitness",
    }
)
TEST_ID_SEGMENT_COUNT = 4

TEST_HELP_FLAGS = (
    "tests.test_scripts_idempotency.TestHelpLocateSnippetsRegression."
    "test_help_sh_idempotency_and_flags"
)
TEST_LOCATE_EDGE = (
    "tests.test_scripts_idempotency.TestHelpLocateSnippetsRegression."
    "test_locate_sh_missing_dirs_and_edge_cases"
)
TEST_SNIPPETS_FALLBACK = (
    "tests.test_scripts_idempotency.TestHelpLocateSnippetsRegression."
    "test_snippets_sh_fallback_and_doctree_delegation"
)
TEST_ENV_HARDENING = (
    "tests.test_scripts_idempotency.TestHelpLocateSnippetsRegression."
    "test_locate_and_snippets_grep_options_no_color_and_track_root"
)
TEST_RESET_CWE59_DIR_LINK = (
    "tests.test_scripts_idempotency.TestResetRegression."
    "test_reset_sh_cwe59_symlink_to_directory_no_escape"
)
TEST_SQL_BLOCK_AND_DISPATCH = (
    "tests.test_scripts_idempotency.TestRunAndTestRegression."
    "test_sql_block_comments_grep_options_and_shell_ts_js_dispatch"
)
TEST_PYTHON_ORACLE = (
    "tests.test_differential_and_metamorphic.TestDifferentialBashVsZshAndReference."
    "test_differential_locate_and_snippets_against_python_oracle"
)
TEST_MM01_PYCACHE = (
    "tests.test_differential_and_metamorphic.TestMetamorphicRelations."
    "test_mm01_zero_pycache_and_mm02_path_equivalence"
)
TEST_MM05_SINGLE_SQL = (
    "tests.test_differential_and_metamorphic.TestMetamorphicRelations."
    "test_mm05_unicode_nfc_nfd_and_mm06_single_file_and_sql_invariance"
)
TEST_FIFO_NONBLOCK = (
    "tests.test_concurrency_and_faults.TestFaultInjectionAndSignalChaos."
    "test_fifo_nonblocking_missing_runtime_and_sigpipe"
)
TEST_RESET_CONFINEMENT = (
    "tests.test_script_guards_and_contracts.TestResetGuardContracts."
    "test_reset_symlink_and_workspace_confinement_guards"
)
TEST_RESET_PREVAL = (
    "tests.test_script_guards_and_contracts.TestResetGuardContracts."
    "test_reset_prevalidation_atomic_on_unreadable_symlink_and_dir_collision"
)
TEST_RESET_DS_STORE = (
    "tests.test_script_guards_and_contracts.TestResetGuardContracts."
    "test_reset_skips_ds_store_in_prevalidation_and_restore"
)
TEST_RESET_TMPDIR = (
    "tests.test_script_guards_and_contracts.TestResetGuardContracts."
    "test_reset_tmpdir_validation_and_normalization"
)
TEST_RESET_ZSH_ZERR = (
    "tests.test_script_guards_and_contracts.TestResetGuardContracts."
    "test_reset_zsh_zerr_cleans_recursive_temp_files"
)
TEST_RUN_ATFILE = (
    "tests.test_script_guards_and_contracts.TestRunAndTestGuardContracts."
    "test_run_sh_java_atfile_and_leading_dash_protection"
)
TEST_NATIVE_TMPDIR = (
    "tests.test_script_guards_and_contracts.TestRunAndTestGuardContracts."
    "test_run_and_test_sh_tmpdir_validation_and_normalization"
)
TEST_SQL_QUOTES = (
    "tests.test_script_guards_and_contracts.TestRunAndTestGuardContracts."
    "test_test_sh_sql_single_quote_literal_preservation"
)
TEST_SQL_ALL_KEYWORDS = (
    "tests.test_script_guards_and_contracts.TestRunAndTestGuardContracts."
    "test_test_sh_sql_all_eleven_keywords_isolated_and_case_insensitive"
)
TEST_SQL_PERMISSION = (
    "tests.test_script_guards_and_contracts.TestRunAndTestGuardContracts."
    "test_test_sh_sql_unreadable_file_reports_permission_error"
)
TEST_LOCATE_RC2_NEWLINE = (
    "tests.test_script_guards_and_contracts.TestLocateAndSnippetsGuardContracts."
    "test_locate_sh_grep_rc2_propagation_and_newline_rejection"
)
TEST_SNIPPETS_RC2_BINARY = (
    "tests.test_script_guards_and_contracts.TestLocateAndSnippetsGuardContracts."
    "test_snippets_sh_grep_rc2_propagation_and_binary_skip"
)
TEST_SNIPPETS_EXPLICIT_PATH = (
    "tests.test_script_guards_and_contracts.TestLocateAndSnippetsGuardContracts."
    "test_snippets_sh_explicit_path_precedence_over_track_root"
)
TEST_SNIPPETS_MISSING_VALUE = (
    "tests.test_script_guards_and_contracts.TestLocateAndSnippetsGuardContracts."
    "test_snippets_sh_missing_option_value_rejected_with_exit_2"
)


@dataclass(frozen=True)
class ShellMutantSpec:
    """Declarative specification for one executable-line shell mutation."""

    mutant_id: str
    script_name: str
    target_snippet: str
    replacement_snippet: str
    killer_test_ids: tuple[str, ...]
    occurrence: int = 1


def validate_real_behavioral_test_id(test_case_id: str) -> None:
    """Reject non-behavioral or circular test IDs so private probes cannot return."""
    segments = test_case_id.split(".")
    if len(segments) != TEST_ID_SEGMENT_COUNT or segments[0] != "tests":
        raise ValueError(f"invalid behavioral test id format: {test_case_id!r}")
    module_name, class_name, method_name = segments[1], segments[2], segments[3]
    if not module_name.startswith("test_") or module_name in FORBIDDEN_MUTATION_TEST_MODULES:
        raise ValueError(f"forbidden or circular mutant killer module: {test_case_id!r}")
    if not class_name.startswith("Test") or not method_name.startswith("test_"):
        raise ValueError(f"killer must target a real unittest TestCase method: {test_case_id!r}")


SHELL_MUTANTS: tuple[ShellMutantSpec, ...] = (
    ShellMutantSpec(
        "MT-01", "help.sh", '[ "$#" -eq 0 ]', '[ "$#" -ge 0 ]', (TEST_HELP_FLAGS,)
    ),
    ShellMutantSpec(
        "MT-02", "help.sh", "-h|--help)", "-x|--help)", (TEST_HELP_FLAGS,)
    ),
    ShellMutantSpec(
        "MT-03",
        "locate.sh",
        "grep -rnFI -D skip --color=never --",
        "grep -rnF -D skip --color=never --",
        (TEST_PYTHON_ORACLE,),
    ),
    ShellMutantSpec(
        "MT-04",
        "locate.sh",
        "grep -rnFI -D skip --color=never --",
        "grep -rnI -D skip --color=never --",
        (TEST_PYTHON_ORACLE,),
    ),
    ShellMutantSpec(
        "MT-05",
        "locate.sh",
        "grep -rnFI -D skip --color=never --",
        "grep -rnFI --color=never --",
        (TEST_FIFO_NONBLOCK,),
    ),
    ShellMutantSpec(
        "MT-06", "locate.sh", '*"$newline_char"*)', '*"NEVER_NL"*)', (TEST_LOCATE_RC2_NEWLINE,)
    ),
    ShellMutantSpec("MT-07", "locate.sh", "    --)", "    ---)", (TEST_LOCATE_EDGE,)),
    ShellMutantSpec(
        "MT-08",
        "snippets.sh",
        "grep -rnFI -D skip --color=never --",
        "grep -rnF -D skip --color=never --",
        (TEST_SNIPPETS_RC2_BINARY,),
    ),
    ShellMutantSpec(
        "MT-09",
        "snippets.sh",
        'if is_doctree_snippet_option "$arg_token"; then',
        "if false; then",
        (TEST_SNIPPETS_FALLBACK,),
    ),
    ShellMutantSpec(
        "MT-10",
        "snippets.sh",
        'exec doctree snippet "$@"',
        "printf 'NOOP\\n' #",
        (TEST_SNIPPETS_FALLBACK,),
    ),
    ShellMutantSpec(
        "MT-11",
        "reset.sh",
        'if [ -L "$skeleton_dir" ]; then',
        "if false; then",
        (TEST_RESET_CONFINEMENT,),
    ),
    ShellMutantSpec(
        "MT-12",
        "reset.sh",
        'if [ -L "$source_file" ]; then',
        "if false; then",
        (TEST_RESET_PREVAL,),
    ),
    ShellMutantSpec(
        "MT-13",
        "reset.sh",
        "((source_bits & 8#755) | 8#600)",
        "((source_bits & 8#644) | 8#600)",
        (TEST_RESET_CWE59_DIR_LINK,),
    ),
    ShellMutantSpec(
        "MT-14",
        "reset.sh",
        'chmod -- "$preserved_mode" "$target_temp_file"',
        'chmod -- 600 "$target_temp_file"',
        (TEST_RESET_CWE59_DIR_LINK,),
    ),
    ShellMutantSpec(
        "MT-15", "run.sh", "exec python3 -B --", "exec python3 --", (TEST_MM01_PYCACHE,)
    ),
    ShellMutantSpec("MT-16", "run.sh", "-*|@*)", "-*)", (TEST_RUN_ATFILE,)),
    ShellMutantSpec(
        "MT-17",
        "run.sh",
        "trap 'cleanup_temp_dir' EXIT",
        "trap ':' EXIT",
        (TEST_NATIVE_TMPDIR,),
    ),
    ShellMutantSpec(
        "MT-18", "test.sh", 'if (pair == "--")', 'if (pair == "NEVER")', (TEST_MM05_SINGLE_SQL,)
    ),
    ShellMutantSpec(
        "MT-19", "test.sh", "exec python3 -B --", "exec python3 --", (TEST_MM01_PYCACHE,)
    ),
    ShellMutantSpec(
        "MT-20",
        "test.sh",
        'elif [ -f "$target_path" ]; then',
        "elif false; then",
        (TEST_MM05_SINGLE_SQL,),
    ),
    ShellMutantSpec(
        "MT-21",
        "reset.sh",
        'atomic_replace_file "$temp_file" "$destination_file"',
        'mv -f -- "$temp_file" "$destination_file"',
        (TEST_RESET_CWE59_DIR_LINK,),
    ),
    ShellMutantSpec(
        "MT-22",
        "locate.sh",
        "printf '오류: 알 수 없는 옵션입니다: %s\\n' \"$1\" >&2",
        "exit 0 #",
        (TEST_LOCATE_EDGE,),
    ),
    ShellMutantSpec(
        "MT-23",
        "snippets.sh",
        'if ! is_doctree_snippet_option "$option_token"; then',
        "if false; then",
        (TEST_SNIPPETS_FALLBACK,),
    ),
    ShellMutantSpec("MT-24", "run.sh", "*.c)", "*.never_c)", (TEST_NATIVE_TMPDIR,)),
    ShellMutantSpec("MT-25", "test.sh", "*.c)", "*.never_c)", (TEST_NATIVE_TMPDIR,)),
    ShellMutantSpec(
        "MT-26", "reset.sh", "*) return 1 ;;", "*) return 0 ;;", (TEST_RESET_CONFINEMENT,)
    ),
    ShellMutantSpec(
        "MT-27",
        "reset.sh",
        'if [ -L "$current_probe" ]; then',
        "if false; then",
        (TEST_RESET_CONFINEMENT,),
    ),
    ShellMutantSpec(
        "MT-28",
        "reset.sh",
        'if [ "$recursive_find_exit_code" -ne 0 ]; then',
        "if false; then",
        (TEST_RESET_CONFINEMENT,),
    ),
    ShellMutantSpec(
        "MT-29",
        "test.sh",
        'if (pair == "/*") { block_depth = 1;',
        'if (pair == "NEVER") { block_depth = 1;',
        (TEST_SQL_BLOCK_AND_DISPATCH,),
    ),
    ShellMutantSpec(
        "MT-30", "test.sh", "unset GREP_OPTIONS", "true", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-31", "locate.sh", "unset GREP_OPTIONS", "true", (TEST_ENV_HARDENING,)
    ),
    ShellMutantSpec(
        "MT-32",
        "locate.sh",
        'local root_dir="${FREERIDE_TRACK_ROOT:-}"',
        'local root_dir=""',
        (TEST_ENV_HARDENING,),
    ),
    ShellMutantSpec(
        "MT-33",
        "snippets.sh",
        "--export-path|--export-path=*",
        "--never-export-path",
        (TEST_SNIPPETS_FALLBACK,),
    ),
    ShellMutantSpec(
        "MT-34", "run.sh", "*.sh)", "*.never_sh)", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-35", "test.sh", "*.sh)", "*.never_sh)", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-36",
        "reset.sh",
        '"$root_canonical"|"$root_canonical"/*)',
        '"$root_canonical"*)',
        (TEST_RESET_CONFINEMENT,),
    ),
    ShellMutantSpec(
        "MT-37", "test.sh", "-*|@*)", "-*)", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-38",
        "test.sh",
        "VALUES)([^[:alnum:]_]|$)",
        "VALUES)",
        (TEST_SQL_BLOCK_AND_DISPATCH,),
    ),
    ShellMutantSpec(
        "MT-39",
        "test.sh",
        "(^|[^[:alnum:]_])(SELECT",
        "(SELECT",
        (TEST_SQL_BLOCK_AND_DISPATCH,),
    ),
    ShellMutantSpec(
        "MT-40", "run.sh", "*.ts|*.mts|*.cts)", "*.never_ts)", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-41", "test.sh", "*.js|*.mjs|*.cjs)", "*.never_js)", (TEST_SQL_BLOCK_AND_DISPATCH,)
    ),
    ShellMutantSpec(
        "MT-42",
        "reset.sh",
        'rm -f -- "$find_raw_file" "$recursive_list_file"',
        "true",
        (TEST_RESET_ZSH_ZERR,),
        occurrence=2,
    ),
    ShellMutantSpec(
        "MT-43",
        "reset.sh",
        'if [ ! -r "$source_file" ]; then',
        "if false; then",
        (TEST_RESET_PREVAL,),
    ),
    ShellMutantSpec(
        "MT-44",
        "reset.sh",
        'if ! prevalidate_skeleton_entries "$kata_dir" "$skeleton_list_file"; then',
        "if false; then",
        (TEST_RESET_PREVAL,),
    ),
    ShellMutantSpec(
        "MT-45",
        "reset.sh",
        '[ "$base_name" = ".DS_Store" ] && continue',
        "false && continue",
        (TEST_RESET_DS_STORE,),
        occurrence=1,
    ),
    ShellMutantSpec(
        "MT-46",
        "reset.sh",
        '[ "$base_name" = ".DS_Store" ] && continue',
        "false && continue",
        (TEST_RESET_DS_STORE,),
        occurrence=2,
    ),
    ShellMutantSpec(
        "MT-47",
        "reset.sh",
        'if [ ! -d "$candidate_root" ]; then',
        "if false; then",
        (TEST_RESET_TMPDIR,),
    ),
    ShellMutantSpec(
        "MT-48",
        "reset.sh",
        'local candidate_root="${TMPDIR:-/tmp}"',
        'local candidate_root="/tmp"',
        (TEST_RESET_TMPDIR,),
    ),
    ShellMutantSpec(
        "MT-49",
        "run.sh",
        'if [ ! -d "$candidate_root" ]; then',
        "if false; then",
        (TEST_NATIVE_TMPDIR,),
    ),
    ShellMutantSpec(
        "MT-50",
        "run.sh",
        'local candidate_root="${TMPDIR:-/tmp}"',
        'local candidate_root="/tmp"',
        (TEST_NATIVE_TMPDIR,),
    ),
    ShellMutantSpec(
        "MT-51",
        "test.sh",
        'if (current_char == "\\047")',
        'if (current_char == "NEVER")',
        (TEST_SQL_QUOTES,),
        occurrence=1,
    ),
    ShellMutantSpec(
        "MT-52",
        "test.sh",
        'if (current_char == "\\047")',
        'if (current_char == "NEVER")',
        (TEST_SQL_QUOTES,),
        occurrence=2,
    ),
    ShellMutantSpec(
        "MT-53",
        "test.sh",
        "|DELETE|ALTER|DROP|EXPLAIN|PRAGMA|",
        "|NEVER_DEL|NEVER_ALT|DROP|EXPLAIN|NEVER_PRAGMA|",
        (TEST_SQL_ALL_KEYWORDS,),
    ),
    ShellMutantSpec(
        "MT-54",
        "test.sh",
        'if [ ! -r "$source_file" ]; then',
        "if false; then",
        (TEST_SQL_PERMISSION,),
    ),
    ShellMutantSpec(
        "MT-55",
        "locate.sh",
        'if [ "$grep_exit_code" -gt 1 ]; then',
        "if false; then",
        (TEST_LOCATE_RC2_NEWLINE,),
    ),
    ShellMutantSpec(
        "MT-56",
        "snippets.sh",
        'if [ "$grep_exit_code" -gt 1 ]; then',
        "if false; then",
        (TEST_SNIPPETS_RC2_BINARY,),
    ),
    ShellMutantSpec(
        "MT-57",
        "snippets.sh",
        "--path|--path=*)",
        "--never-path)",
        (TEST_SNIPPETS_EXPLICIT_PATH,),
    ),
    ShellMutantSpec(
        "MT-58",
        "snippets.sh",
        "--verify|--reviewer|--export-path|--export-blog-dir)",
        "--never-skip)",
        (TEST_SNIPPETS_EXPLICIT_PATH,),
    ),
    ShellMutantSpec(
        "MT-59",
        "snippets.sh",
        "--verify|--reviewer|--path|--export-path|--export-blog-dir)",
        "--never-req)",
        (TEST_SNIPPETS_MISSING_VALUE,),
    ),
    ShellMutantSpec(
        "MT-60",
        "snippets.sh",
        'if [ "$expect_value" -eq 1 ]; then',
        "if false; then",
        (TEST_SNIPPETS_MISSING_VALUE,),
        occurrence=2,
    ),
)

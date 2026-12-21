# ---
# title: tests/script_test_harness.py
# description: scripts/*.sh 6종 테스트 스위트 공통 실행 하네스·스냅샷·파라미터 객체(Introduce Parameter Object) 모듈
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 2,509줄 God 테스트 모듈(23개 import)과 6–7개 위치 인자 헬퍼(Connascence of Position)를
#   단일 책임 모듈과 불변 파라미터 데이터클래스로 분리해 결합도와 중복(DRY)을 낮추고,
#   `override_scripts_dir` 컨텍스트로 실제 행동 테스트 스위트가 변이 샌드박스 스크립트를 직접 검증하도록 지원한다.
#   출처: Papadakis et al. 2019 (DOI:10.1016/bs.adcom.2018.03.015), 『유닛 테스팅 단위 테스트』 Ch.4,
#   『리팩터링 2판』 Ch.6(매개변수 객체 만들기·모듈 추출), 『오브젝트』 Ch.6,
#   『클린 소프트웨어』(SRP·ADP), 『실용주의 프로그래머』 Ch.2(DRY),
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·11, PEP 257,
#   ISO/IEC 25010:2023 Maintainability, POSIX.1-2024, Google Shell Style Guide.
# [동작] 입력: 실행할 스크립트명·인자·작업 디렉토리·TMPDIR·RunOptions/SignalProbeSpec/KataCorruptionSpec →
#   처리: 활성 스크립트 경로 해석(`override_scripts_dir` 우선)·격리 PATH/TMPDIR/LC_ALL/환경 오버라이드 구성 후
#   subprocess 실행, 디렉토리 트리 스냅샷, 스텁 바이너리 생성 →
#   출력: 불변 ScriptOutcome 값 객체 및 결정적 트리 스냅샷 딕셔너리
# [확인] `python3 -B -m unittest`, `pytest -p no:cacheprovider`, `arch-fitness.py --strict tests`,
#   `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] 실행 환경 PATH에 `/bin/bash` 또는 `/bin/zsh`가 존재하는 POSIX/macOS 환경을 전제로 한다.
"""Shared subprocess harness, tree snapshots, and parameter objects for script tests."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import contextlib
import os
import signal
import stat
import subprocess
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
TESTS_DIR = REPO_ROOT / "tests"
SCRIPTS_DIR_OVERRIDE_ENV = "HANDCRAFTED_SCRIPTS_DIR_OVERRIDE"
SCRIPT_NAMES: tuple[str, ...] = (
    "help.sh",
    "locate.sh",
    "reset.sh",
    "run.sh",
    "snippets.sh",
    "test.sh",
)


class _ScriptsDirContext:
    """Mutable holder redirecting behavioral test runs to a sandboxed scripts copy."""

    active_dir: Path | None = None


def get_active_scripts_dir() -> Path:
    """Return the active scripts directory, honoring mutation sandbox overrides."""
    if _ScriptsDirContext.active_dir is not None:
        return _ScriptsDirContext.active_dir
    override_path = os.environ.get(SCRIPTS_DIR_OVERRIDE_ENV)
    if override_path:
        return Path(override_path)
    return SCRIPTS_DIR


@contextlib.contextmanager
def override_scripts_dir(scripts_dir: Path) -> Iterator[None]:
    """Temporarily direct behavioral test execution to an isolated scripts directory."""
    previous_dir = _ScriptsDirContext.active_dir
    previous_env = os.environ.get(SCRIPTS_DIR_OVERRIDE_ENV)
    _ScriptsDirContext.active_dir = scripts_dir
    os.environ[SCRIPTS_DIR_OVERRIDE_ENV] = str(scripts_dir)
    try:
        yield
    finally:
        _ScriptsDirContext.active_dir = previous_dir
        if previous_env is None:
            os.environ.pop(SCRIPTS_DIR_OVERRIDE_ENV, None)
        else:
            os.environ[SCRIPTS_DIR_OVERRIDE_ENV] = previous_env


@dataclass(frozen=True)
class ScriptOutcome:
    """Immutable subprocess result returned by execute_script."""

    returncode: int
    stdout: str
    stderr: str


@dataclass(frozen=True)
class RunOptions:
    """Parameter object grouping optional execution controls for scripts/*.sh."""

    shell_binary: str | None = None
    scripts_dir: Path | None = None
    extra_bin: Path | None = None
    locale_value: str = "C"
    tmpdir_override: str | None = None
    no_color: str | None = None
    minimal_path_without: str | None = None
    extra_env: Mapping[str, str] | None = None
    timeout_seconds: float = 15.0


@dataclass(frozen=True)
class SignalProbeSpec:
    """Parameter object eliminating positional connascence in signal chaos probes."""

    shell_binary: str
    script_name: str
    sent_signal: signal.Signals
    expected_exit_code: int


@dataclass(frozen=True)
class KataCorruptionSpec:
    """Parameter object encapsulating kata corruption inputs for PBT recovery tests."""

    skeleton_payloads: dict[str, bytes]
    mutation_kind: str
    corrupt_bytes: bytes
    sentinel_path: Path
    sentinel_dir: Path


def build_isolated_env(
    temp_probe_dir: Path,
    options: RunOptions | None = None,
) -> dict[str, str]:
    """Construct a deterministic environment mapping for isolated script execution."""
    resolved = options if options is not None else RunOptions()
    environment = os.environ.copy()
    base_path = "/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin"
    if resolved.minimal_path_without is not None:
        environment["PATH"] = resolved.minimal_path_without
    elif resolved.extra_bin is not None:
        environment["PATH"] = f"{resolved.extra_bin}:{base_path}"
    else:
        environment["PATH"] = base_path
    environment["TMPDIR"] = (
        resolved.tmpdir_override
        if resolved.tmpdir_override is not None
        else str(temp_probe_dir)
    )
    environment["LC_ALL"] = resolved.locale_value
    environment.pop("PYTHONDONTWRITEBYTECODE", None)
    environment.pop("FREERIDE_TRACK_ROOT", None)
    environment.pop("GREP_OPTIONS", None)
    environment.pop(SCRIPTS_DIR_OVERRIDE_ENV, None)
    if resolved.no_color is None:
        environment.pop("NO_COLOR", None)
    else:
        environment["NO_COLOR"] = resolved.no_color
    if resolved.extra_env is not None:
        environment.update(resolved.extra_env)
    return environment


def execute_script(
    script_name: str,
    arguments: Sequence[str],
    working_dir: Path,
    temp_probe_dir: Path,
    options: RunOptions | None = None,
) -> ScriptOutcome:
    """Run one canonical shell script in an isolated subprocess and capture its outcome."""
    resolved = options if options is not None else RunOptions()
    effective_scripts_dir = (
        resolved.scripts_dir
        if resolved.scripts_dir is not None
        else get_active_scripts_dir()
    )
    script_path = str(effective_scripts_dir / script_name)
    command_args = (
        [resolved.shell_binary, script_path, *arguments]
        if resolved.shell_binary
        else [script_path, *arguments]
    )
    completed = subprocess.run(
        command_args,
        cwd=str(working_dir),
        env=build_isolated_env(temp_probe_dir, resolved),
        capture_output=True,
        text=True,
        timeout=resolved.timeout_seconds,
        check=False,
    )
    return ScriptOutcome(completed.returncode, completed.stdout, completed.stderr)


def create_stub_command(bin_dir: Path, command_name: str, script_body: str) -> Path:
    """Write an executable stub command script into the given binary directory."""
    bin_dir.mkdir(parents=True, exist_ok=True)
    stub_path = bin_dir / command_name
    stub_path.write_text(script_body, encoding="utf-8")
    stub_path.chmod(0o755)
    return stub_path


def available_shell_binaries() -> list[str]:
    """Return executable POSIX shell binaries available locally for differential testing."""
    candidates = ["/bin/bash", "/opt/homebrew/bin/bash", "/bin/zsh"]
    return [shell_path for shell_path in candidates if os.access(shell_path, os.X_OK)]


def collect_tree_snapshot(root_dir: Path) -> dict[str, tuple[str, bytes | str, int]]:
    """Capture a deterministic mapping of relative paths to file types, contents, and modes."""
    tree_snapshot: dict[str, tuple[str, bytes | str, int]] = {}
    if not root_dir.exists():
        return tree_snapshot
    for current_dir_text, dir_names, file_names in os.walk(root_dir):
        dir_names.sort()
        file_names.sort()
        current_dir = Path(current_dir_text)
        for entry_name in dir_names:
            _store_snapshot_entry(tree_snapshot, root_dir, current_dir / entry_name, True)
        for entry_name in file_names:
            _store_snapshot_entry(
                tree_snapshot, root_dir, current_dir / entry_name, False
            )
    return tree_snapshot


def _store_snapshot_entry(
    tree_snapshot: dict[str, tuple[str, bytes | str, int]],
    root_dir: Path,
    entry_path: Path,
    is_directory: bool,
) -> None:
    relative_path = entry_path.relative_to(root_dir).as_posix()
    if entry_path.is_symlink():
        tree_snapshot[relative_path] = ("symlink", os.readlink(entry_path), 0)
        return
    file_mode = stat.S_IMODE(entry_path.lstat().st_mode)
    if is_directory:
        tree_snapshot[relative_path] = ("dir", b"", file_mode)
    else:
        tree_snapshot[relative_path] = ("file", entry_path.read_bytes(), file_mode)

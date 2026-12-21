# ---
# title: tests/test_concurrency_and_faults.py
# description: scripts/*.sh 동시성·TOCTOU 경합·시그널 무고아/무누수·CWE-22/59 격리·find 권한 오류·zsh 무누수 검증 스위트
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 2,509줄 God 모듈에서 동시성/TOCTOU 및 결함·시그널 주입 검증을 독립 모듈로 분리하고,
#   7개 위치 인자 헬퍼를 `SignalProbeSpec` 파라미터 객체로 치환했으며,
#   doctree SSOT 정준 스크립트의 POSIX WCE 시그널 종료(-SIGTERM/-SIGINT/-SIGHUP)·CWE-59/CWE-22 형제 접두사
#   트랙 루트 격리·bash/zsh chmod 000 무누수 및 find 오류 전파 회귀를 영구 차단한다.
#   출처: Papadakis et al.(arXiv:1808.05969), 『데이터 중심 어플리케이션 설계』 Ch.7–8,
#   『리팩터링 2판』 Ch.6(매개변수 객체 만들기·모듈 추출), 『유닛 테스팅 단위 테스트』 Ch.4,
#   『클린 소프트웨어』(SRP), 『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7–8·11, PEP 257,
#   MITRE CWE-22/CWE-59/CWE-367, POSIX.1-2024 pipefail/trap/rename(2),
#   ISO/IEC 25010:2023 Reliability, Google Shell Style Guide.
# [동작] 입력: 격리 임시 작업공간 및 `SignalProbeSpec` → 처리: 8프로세스 동시 reset, 라이브 파일 심링크 TOCTOU,
#   반복 디렉토리 심링크 교체, bash/zsh SIGTERM·SIGINT·SIGHUP 자식 회수·TMPDIR 무누수,
#   CWE-22 형제 접두사·CWE-59 외부 탈출·bash/zsh chmod 000 무누수·find 오류 전파·FIFO 비블로킹 실행 →
#   출력: 동시성 실패 0건, 외부 피해 파일 무변경, 고아 프로세스·임시 파일 누수 0건 단언
# [확인] `python3 -B -m unittest tests/test_concurrency_and_faults.py`, `pytest -p no:cacheprovider`,
#   `arch-fitness.py --strict tests`, `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] 동시성·TOCTOU 검증은 결정적 성공을 위해 다회 반복 실측하며, doctree SSOT reset.sh의
#   트랙 내부 상위 심링크 정책과 비원자 rm+mv 디렉토리 심링크 라이브 경합 경계는 업스트림 규격을 따른다.
"""Concurrency, TOCTOU, POSIX signal cleanup, CWE-22/59 confinement, and fault-injection tests."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tests.script_test_harness import (
    RunOptions,
    ScriptOutcome,
    SignalProbeSpec,
    available_shell_binaries,
    build_isolated_env,
    execute_script,
    get_active_scripts_dir,
)


class TestConcurrencyAndToctou(unittest.TestCase):
    """Verify multi-process reset/compile concurrency and symlink replacement safety."""

    def test_concurrent_eight_processes_reset_zero_failures(self) -> None:
        """Verify 8 concurrent reset.sh workers restore every file atomically with zero temp leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "race_kata"
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)

            expected_files: dict[str, tuple[bytes, int]] = {}
            for file_index in range(16):
                file_name = f"module_{file_index:02d}.py"
                content = f"# skeleton {file_index}\nVALUE = {file_index}\n".encode()
                skeleton_file = skeleton_dir / file_name
                skeleton_file.write_bytes(content)
                skeleton_file.chmod(0o444)
                expected_files[file_name] = (content, 0o644)

            helper_script = skeleton_dir / "helper.sh"
            helper_script.write_bytes(b"#!/bin/sh\necho ok\n")
            helper_script.chmod(0o755)
            expected_files["helper.sh"] = (b"#!/bin/sh\necho ok\n", 0o755)

            outcomes: list[ScriptOutcome] = []
            for _round in range(5):
                with ThreadPoolExecutor(max_workers=8) as executor:
                    futures = [
                        executor.submit(
                            execute_script,
                            "reset.sh",
                            [str(kata_dir)],
                            workspace_dir,
                            temp_probe_dir,
                        )
                        for _worker in range(8)
                    ]
                    outcomes.extend(future.result() for future in futures)

            failures = [item for item in outcomes if item.returncode != 0]
            self.assertEqual(len(failures), 0, f"concurrent reset failures: {failures[:3]}")
            self._assert_kata_files_exact(kata_dir, expected_files)
            self.assertEqual(list(kata_dir.glob(".reset.*")), [])
            self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_kata_files_exact(
        self, kata_dir: Path, expected_files: dict[str, tuple[bytes, int]]
    ) -> None:
        for file_name, (expected_bytes, expected_mode) in expected_files.items():
            restored_path = kata_dir / file_name
            self.assertFalse(restored_path.is_symlink())
            self.assertEqual(restored_path.read_bytes(), expected_bytes)
            self.assertEqual(stat.S_IMODE(restored_path.stat().st_mode), expected_mode)

    def _run_symlink_swap_attack(
        self,
        kata_dir: Path,
        swap_target: Path,
        workspace_dir: Path,
        temp_probe_dir: Path,
    ) -> None:
        stop_event = threading.Event()
        target_file = kata_dir / "main.py"

        def attacker_loop() -> None:
            while not stop_event.is_set():
                try:
                    if target_file.exists() or target_file.is_symlink():
                        target_file.unlink()
                    os.symlink(str(swap_target), target_file)
                except OSError:
                    pass
                time.sleep(0.001)

        attacker_thread = threading.Thread(target=attacker_loop, daemon=True)
        attacker_thread.start()
        try:
            for _attempt in range(12):
                outcome = execute_script(
                    "reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                )
                self.assertEqual(outcome.returncode, 0, outcome.stderr)
        finally:
            stop_event.set()
            attacker_thread.join(timeout=3.0)

    def test_toctou_live_symlink_swap_never_corrupts_outside_victim(self) -> None:
        """Verify live file-to-symlink swaps during reset.sh never modify external victim files."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            victim_path = workspace_dir / "outside_victim.txt"
            victim_path.write_bytes(b"IMMUTABLE_OUTSIDE_SECRET")
            victim_path.chmod(0o600)

            kata_dir = workspace_dir / "practice" / "toctou_kata"
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            (skeleton_dir / "main.py").write_bytes(b"print('clean')\n")

            self._run_symlink_swap_attack(kata_dir, victim_path, workspace_dir, temp_probe_dir)
            final_outcome = execute_script(
                "reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
            )
            target_file = kata_dir / "main.py"
            self.assertEqual(final_outcome.returncode, 0, final_outcome.stderr)
            self.assertEqual(victim_path.read_bytes(), b"IMMUTABLE_OUTSIDE_SECRET")
            self.assertEqual(stat.S_IMODE(victim_path.stat().st_mode), 0o600)
            self.assertFalse(target_file.is_symlink())
            self.assertEqual(target_file.read_bytes(), b"print('clean')\n")
            self.assertEqual(list(kata_dir.glob(".reset.*")), [])

    def test_repeated_symlink_to_directory_reset_never_pollutes_external_dir(
        self,
    ) -> None:
        """Verify repeated resets over directory symlinks never write into external target directories."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            external_dir = workspace_dir / "outside_dir_victim"
            external_dir.mkdir()

            kata_dir = workspace_dir / "practice" / "dir_symlink_kata"
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            (skeleton_dir / "main.py").write_bytes(b"print('clean_dir')\n")
            target_file = kata_dir / "main.py"

            for _attempt in range(6):
                if target_file.exists() or target_file.is_symlink():
                    target_file.unlink()
                os.symlink(str(external_dir), target_file)
                outcome = execute_script(
                    "reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir
                )
                self.assertEqual(outcome.returncode, 0, outcome.stderr)
                self.assertEqual(os.listdir(external_dir), [])
                self.assertFalse(target_file.is_symlink())
                self.assertEqual(target_file.read_bytes(), b"print('clean_dir')\n")
                self.assertEqual(list(kata_dir.glob(".reset.*")), [])

    def test_concurrent_cpp_run_and_test_isolated_temp_dirs(self) -> None:
        """Verify parallel C++ run.sh and test.sh executions isolate and remove all temp dirs."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "parallel_cpp"
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.cpp").write_text(
                '#include <cstdio>\nint main(){ std::puts("RUN_OK"); return 0; }\n',
                encoding="utf-8",
            )
            (kata_dir / "test.cpp").write_text(
                '#include <cstdio>\nint main(){ std::puts("TEST_OK"); return 0; }\n',
                encoding="utf-8",
            )

            with ThreadPoolExecutor(max_workers=8) as executor:
                run_futures = [
                    executor.submit(
                        execute_script,
                        "run.sh",
                        [str(kata_dir)],
                        workspace_dir,
                        temp_probe_dir,
                    )
                    for _ in range(4)
                ]
                test_futures = [
                    executor.submit(
                        execute_script,
                        "test.sh",
                        [str(kata_dir)],
                        workspace_dir,
                        temp_probe_dir,
                    )
                    for _ in range(4)
                ]
                run_outcomes = [future.result() for future in run_futures]
                test_outcomes = [future.result() for future in test_futures]

            for outcome in run_outcomes:
                self.assertEqual(outcome.returncode, 0, outcome.stderr)
                self.assertEqual(outcome.stdout, "RUN_OK\n")
            for outcome in test_outcomes:
                self.assertEqual(outcome.returncode, 0, outcome.stderr)
                self.assertEqual(outcome.stdout, "TEST_OK\n")
            self.assertEqual(os.listdir(temp_probe_dir), [])


class TestFaultInjectionAndSignalChaos(unittest.TestCase):
    """Verify signal-safe cleanup, CWE-59 confinement, permission errors, and FIFO handling."""

    def _assert_signal_reaps_child_and_cleans_tmpdir(
        self,
        signal_probe: SignalProbeSpec,
        kata_dir: Path,
        workspace_dir: Path,
        temp_probe_dir: Path,
    ) -> None:
        process = subprocess.Popen(
            [
                signal_probe.shell_binary,
                str(get_active_scripts_dir() / signal_probe.script_name),
                str(kata_dir),
            ],
            cwd=str(workspace_dir),
            env=build_isolated_env(temp_probe_dir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        assert process.stdout is not None and process.stderr is not None
        try:
            pid_line = process.stdout.readline().strip()
            if not pid_line.isdigit():
                stderr_preview = process.stderr.read()
                self.fail(
                    f"{signal_probe.shell_binary} {signal_probe.script_name} "
                    f"failed to emit child PID: {stderr_preview}"
                )
            child_pid = int(pid_line)
            entries_while_running = os.listdir(temp_probe_dir)
            self.assertEqual(
                len(entries_while_running),
                1,
                f"TMPDIR not used (vacuous leak check prevented): {entries_while_running}",
            )
            process.send_signal(signal_probe.sent_signal)
            actual_returncode = process.wait(timeout=5.0)
            stderr_output = process.stderr.read()
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(timeout=3.0)
            process.stdout.close()
            process.stderr.close()

        self.assertEqual(actual_returncode, signal_probe.expected_exit_code)
        self.assertEqual(stderr_output, "")
        self.assertEqual(os.listdir(temp_probe_dir), [])
        self._assert_process_dead(child_pid)

    def _assert_process_dead(self, child_pid: int) -> None:
        for _ in range(20):
            try:
                os.kill(child_pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.02)
        self.fail(f"orphan child process remained alive: pid={child_pid}")

    def test_sigterm_sigint_sighup_zero_leaks_and_zero_orphans_across_shells(
        self,
    ) -> None:
        """Verify SIGTERM, SIGINT, and SIGHUP reap native children and leave zero temp files."""
        cpp_sleeper = (
            "#include <cstdio>\n"
            "#include <unistd.h>\n"
            "int main() {\n"
            '  std::printf("%d\\n", static_cast<int>(getpid()));\n'
            "  std::fflush(stdout);\n"
            "  sleep(30);\n"
            "  return 0;\n"
            "}\n"
        )
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "signal_cpp"
            kata_dir.mkdir(parents=True)
            (kata_dir / "main.cpp").write_text(cpp_sleeper, encoding="utf-8")
            (kata_dir / "test.cpp").write_text(cpp_sleeper, encoding="utf-8")

            sigterm_probes = [
                SignalProbeSpec(
                    shell_binary=shell_binary,
                    script_name=script_name,
                    sent_signal=signal.SIGTERM,
                    expected_exit_code=-int(signal.SIGTERM),
                )
                for shell_binary in available_shell_binaries()
                for script_name in ("run.sh", "test.sh")
            ]
            for signal_probe in sigterm_probes:
                with self.subTest(
                    shell=signal_probe.shell_binary, script=signal_probe.script_name
                ):
                    self._assert_signal_reaps_child_and_cleans_tmpdir(
                        signal_probe, kata_dir, workspace_dir, temp_probe_dir
                    )
            for extra_signal in (signal.SIGINT, signal.SIGHUP):
                signal_probe = SignalProbeSpec(
                    shell_binary="/bin/bash",
                    script_name="run.sh",
                    sent_signal=extra_signal,
                    expected_exit_code=-int(extra_signal),
                )
                with self.subTest(signal=extra_signal.name):
                    self._assert_signal_reaps_child_and_cleans_tmpdir(
                        signal_probe, kata_dir, workspace_dir, temp_probe_dir
                    )

    def test_reset_blocks_all_symlink_escapes_and_readonly_directory(self) -> None:
        """Verify reset.sh rejects skeleton symlinks, handles dest dir symlinks, and checks write access."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            secret_file = workspace_dir / "outside_secret.txt"
            secret_file.write_text("TOP_SECRET", encoding="utf-8")
            outside_dir = workspace_dir / "outside_dir"
            outside_dir.mkdir()
            (outside_dir / "leaked.py").write_text("SECRET_DIR\n", encoding="utf-8")

            self._assert_skeleton_file_symlink_blocked(
                workspace_dir, temp_probe_dir, secret_file
            )
            self._assert_skeleton_dir_symlink_blocked(
                workspace_dir, temp_probe_dir, outside_dir
            )
            self._assert_destination_dir_symlink_replaced_safely(
                workspace_dir, temp_probe_dir, outside_dir
            )
            self._assert_readonly_kata_dir_fails_cleanly(workspace_dir, temp_probe_dir)

    def test_reset_blocks_cwe59_external_escapes_and_propagates_find_errors(
        self,
    ) -> None:
        """Verify reset.sh blocks CWE-22/CWE-59 escapes and propagates permission errors with zero leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            base_dir = Path(temp_root)
            workspace_dir = base_dir / "workspace"
            temp_probe_dir = base_dir / "temp_probe"
            (workspace_dir / "practice").mkdir(parents=True)
            temp_probe_dir.mkdir()

            self._assert_external_confinement_escapes_blocked(
                base_dir, workspace_dir, temp_probe_dir
            )
            self._assert_unreadable_skeleton_and_subdir_fail_nonzero(
                workspace_dir, temp_probe_dir
            )
            self._assert_unreadable_skeleton_file_leaves_no_temp_files(workspace_dir)

    def _seed_victim_kata(self, kata_dir: Path, payload: str) -> Path:
        (kata_dir / ".skeleton").mkdir(parents=True)
        (kata_dir / ".skeleton" / "victim.txt").write_text(payload, encoding="utf-8")
        victim_file = kata_dir / "victim.txt"
        victim_file.write_text("SAFE_ORIGINAL", encoding="utf-8")
        return victim_file

    def _assert_external_confinement_escapes_blocked(
        self, base_dir: Path, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        outside_relative_dir = base_dir / "outside1"
        victim_relative_file = self._seed_victim_kata(
            outside_relative_dir / "kata", "OVERWRITTEN_BY_RESET"
        )
        os.symlink(str(outside_relative_dir), workspace_dir / "practice" / "escape_dir")

        outside_absolute_dir = base_dir / "outside_absolute"
        victim_absolute_file = self._seed_victim_kata(
            outside_absolute_dir / "kata", "OVERWRITTEN_ABS"
        )

        outside_dotdot_dir = base_dir / "outside2"
        victim_dotdot_file = self._seed_victim_kata(
            outside_dotdot_dir / "kata", "OVERWRITTEN_DOTDOT"
        )

        internal_secret_dir = workspace_dir / "internal_secret"
        victim_internal_file = self._seed_victim_kata(
            internal_secret_dir / "kata", "OVERWRITTEN_INTERNAL"
        )
        os.symlink(
            str(internal_secret_dir / "kata"), workspace_dir / "practice" / "direct_link"
        )

        sibling_prefix_dir = base_dir / f"{workspace_dir.name}_evil"
        victim_sibling_file = self._seed_victim_kata(
            sibling_prefix_dir / "kata", "OVERWRITTEN_SIBLING_PREFIX"
        )
        os.symlink(
            str(sibling_prefix_dir), workspace_dir / "practice" / "sibling_prefix_link"
        )

        escape_vectors = (
            ("practice/escape_dir/kata", victim_relative_file),
            (str(outside_absolute_dir / "kata"), victim_absolute_file),
            ("../outside2/kata", victim_dotdot_file),
            ("practice/direct_link", victim_internal_file),
            (str(sibling_prefix_dir / "kata"), victim_sibling_file),
            (f"../{sibling_prefix_dir.name}/kata", victim_sibling_file),
            ("practice/sibling_prefix_link/kata", victim_sibling_file),
        )
        for shell_binary in available_shell_binaries():
            for attack_arg, victim_file in escape_vectors:
                with self.subTest(shell=shell_binary, attack=attack_arg):
                    outcome = execute_script(
                        "reset.sh",
                        [attack_arg],
                        workspace_dir,
                        temp_probe_dir,
                        RunOptions(shell_binary=shell_binary),
                    )
                    self.assertEqual(outcome.returncode, 1, f"{attack_arg}: {outcome}")
                    self.assertEqual(victim_file.read_text(encoding="utf-8"), "SAFE_ORIGINAL")
                    self.assertEqual(os.listdir(temp_probe_dir), [])

    def _assert_unreadable_skeleton_and_subdir_fail_nonzero(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        locked_kata = workspace_dir / "practice" / "k1"
        locked_skeleton = locked_kata / ".skeleton"
        locked_skeleton.mkdir(parents=True)
        (locked_skeleton / "main.py").write_text("print(1)\n", encoding="utf-8")
        locked_cases = [
            (shell_binary, target_arg)
            for shell_binary in available_shell_binaries()
            for target_arg in ("practice/k1", "practice")
        ]
        locked_skeleton.chmod(0o000)
        try:
            for shell_binary, target_arg in locked_cases:
                with self.subTest(shell=shell_binary, target=target_arg):
                    outcome = execute_script(
                        "reset.sh",
                        [target_arg],
                        workspace_dir,
                        temp_probe_dir,
                        RunOptions(shell_binary=shell_binary),
                    )
                    self.assertNotEqual(outcome.returncode, 0, f"{shell_binary} {target_arg}")
                    self.assertNotIn("초기화 완료: practice/k1", outcome.stdout)
                    self.assertEqual(
                        os.listdir(temp_probe_dir),
                        [],
                        f"temp leak for {shell_binary} {target_arg}",
                    )
        finally:
            locked_skeleton.chmod(0o755)

        unreadable_dir = workspace_dir / "practice" / "unreadable_dir"
        unreadable_dir.mkdir()
        unreadable_dir.chmod(0o000)
        try:
            for shell_binary in available_shell_binaries():
                outcome = execute_script(
                    "reset.sh",
                    ["practice"],
                    workspace_dir,
                    temp_probe_dir,
                    RunOptions(shell_binary=shell_binary),
                )
                self.assertNotEqual(outcome.returncode, 0, f"{shell_binary} unreadable_dir")
                self.assertEqual(
                    os.listdir(temp_probe_dir),
                    [],
                    f"temp leak for {shell_binary} unreadable_dir",
                )
        finally:
            unreadable_dir.chmod(0o755)

    def _assert_unreadable_skeleton_file_leaves_no_temp_files(
        self, workspace_dir: Path
    ) -> None:
        if os.geteuid() == 0:
            return
        locked_file_kata = workspace_dir / "practice" / "locked_file_kata"
        locked_skeleton = locked_file_kata / ".skeleton"
        locked_skeleton.mkdir(parents=True)
        locked_temp_probe = workspace_dir / "locked_file_temp_probe"
        locked_temp_probe.mkdir()
        unreadable_source = locked_skeleton / "main.py"
        unreadable_source.write_text("print('secret')\n", encoding="utf-8")
        unreadable_source.chmod(0o000)
        try:
            for shell_binary in available_shell_binaries():
                for target_arg in ("practice/locked_file_kata", "practice"):
                    outcome = execute_script(
                        "reset.sh",
                        [target_arg],
                        workspace_dir,
                        locked_temp_probe,
                        RunOptions(shell_binary=shell_binary),
                    )
                    self.assertEqual(outcome.returncode, 1, f"{shell_binary} {target_arg}")
                    self.assertEqual(list(locked_file_kata.glob(".reset.*")), [])
                    self.assertEqual(
                        os.listdir(locked_temp_probe),
                        [],
                        f"temp leak for {shell_binary} {target_arg}",
                    )
        finally:
            unreadable_source.chmod(0o644)

    def _assert_skeleton_file_symlink_blocked(
        self, workspace_dir: Path, temp_probe_dir: Path, secret_file: Path
    ) -> None:
        kata_dir = workspace_dir / "practice" / "file_escape"
        (kata_dir / ".skeleton").mkdir(parents=True)
        os.symlink(str(secret_file), kata_dir / ".skeleton" / "main.py")
        outcome = execute_script("reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir)
        self.assertNotEqual(outcome.returncode, 0)
        self.assertNotEqual(outcome.stderr.strip(), "")
        self.assertFalse((kata_dir / "main.py").exists())

        broken_kata = workspace_dir / "practice" / "broken_skel_link"
        (broken_kata / ".skeleton").mkdir(parents=True)
        os.symlink("/nonexistent/dangling/file", broken_kata / ".skeleton" / "main.py")
        broken_outcome = execute_script(
            "reset.sh", [str(broken_kata)], workspace_dir, temp_probe_dir
        )
        self.assertNotEqual(broken_outcome.returncode, 0)

    def _assert_skeleton_dir_symlink_blocked(
        self, workspace_dir: Path, temp_probe_dir: Path, outside_dir: Path
    ) -> None:
        dir_escape_root = workspace_dir / "dir_escape_workspace"
        kata_dir = dir_escape_root / "practice" / "dir_escape"
        kata_dir.mkdir(parents=True)
        os.symlink(str(outside_dir), kata_dir / ".skeleton")

        direct_outcome = execute_script(
            "reset.sh", [str(kata_dir)], dir_escape_root, temp_probe_dir
        )
        recursive_outcome = execute_script(
            "reset.sh", ["practice"], dir_escape_root, temp_probe_dir
        )
        self.assertNotEqual(direct_outcome.returncode, 0)
        self.assertNotEqual(recursive_outcome.returncode, 0)
        self.assertFalse((kata_dir / "leaked.py").exists())

        linked_kata = dir_escape_root / "practice" / "linked_kata"
        os.symlink(str(outside_dir), linked_kata)
        link_outcome = execute_script(
            "reset.sh", [str(linked_kata)], dir_escape_root, temp_probe_dir
        )
        self.assertNotEqual(link_outcome.returncode, 0)

    def _assert_destination_dir_symlink_replaced_safely(
        self, workspace_dir: Path, temp_probe_dir: Path, outside_dir: Path
    ) -> None:
        before_entries = sorted(os.listdir(outside_dir))
        kata_dir = workspace_dir / "practice" / "dest_dir_link_kata"
        (kata_dir / ".skeleton").mkdir(parents=True)
        (kata_dir / ".skeleton" / "main.py").write_text("safe = 1\n", encoding="utf-8")
        os.symlink(str(outside_dir), kata_dir / "main.py")
        outcome = execute_script("reset.sh", [str(kata_dir)], workspace_dir, temp_probe_dir)
        self.assertEqual(outcome.returncode, 0, outcome.stderr)
        self.assertEqual(sorted(os.listdir(outside_dir)), before_entries)
        self.assertFalse((kata_dir / "main.py").is_symlink())
        self.assertEqual((kata_dir / "main.py").read_text(encoding="utf-8"), "safe = 1\n")

    def _assert_readonly_kata_dir_fails_cleanly(
        self, workspace_dir: Path, temp_probe_dir: Path
    ) -> None:
        readonly_kata = workspace_dir / "practice" / "readonly_kata"
        (readonly_kata / ".skeleton").mkdir(parents=True)
        (readonly_kata / ".skeleton" / "main.py").write_text("new\n", encoding="utf-8")
        (readonly_kata / "main.py").write_text("old\n", encoding="utf-8")
        readonly_kata.chmod(0o555)
        try:
            outcome = execute_script(
                "reset.sh", [str(readonly_kata)], workspace_dir, temp_probe_dir
            )
            self.assertNotEqual(outcome.returncode, 0)
            self.assertIn("쓰기 권한", outcome.stderr)
            self.assertEqual(
                (readonly_kata / "main.py").read_text(encoding="utf-8"), "old\n"
            )
            self.assertEqual(list(readonly_kata.glob(".reset.*")), [])
        finally:
            readonly_kata.chmod(0o755)

    def test_fifo_nonblocking_missing_runtime_and_sigpipe(self) -> None:
        """Verify FIFO files never block scripts and missing compilers fail cleanly without leaks."""
        with tempfile.TemporaryDirectory() as temp_root:
            workspace_dir = Path(temp_root)
            temp_probe_dir = workspace_dir / "temp_probe"
            temp_probe_dir.mkdir()
            kata_dir = workspace_dir / "practice" / "fifo_kata"
            skeleton_dir = kata_dir / ".skeleton"
            skeleton_dir.mkdir(parents=True)
            (skeleton_dir / "main.py").write_text("# @snippet fifo_ok\n", encoding="utf-8")
            os.mkfifo(skeleton_dir / "blocked_pipe")
            os.mkfifo(kata_dir / "top_pipe")

            reset_outcome = execute_script(
                "reset.sh",
                [str(kata_dir)],
                workspace_dir,
                temp_probe_dir,
                RunOptions(timeout_seconds=4.0),
            )
            self.assertEqual(reset_outcome.returncode, 0, reset_outcome.stderr)
            locate_outcome = execute_script(
                "locate.sh",
                ["fifo_ok"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(timeout_seconds=4.0),
            )
            self.assertEqual(locate_outcome.returncode, 0, locate_outcome.stderr)
            self.assertIn("fifo_ok", locate_outcome.stdout)
            snippets_outcome = execute_script(
                "snippets.sh",
                ["fifo_ok"],
                workspace_dir,
                temp_probe_dir,
                RunOptions(timeout_seconds=4.0),
            )
            self.assertEqual(snippets_outcome.returncode, 0, snippets_outcome.stderr)
            self.assertIn("fifo_ok", snippets_outcome.stdout)

            cpp_dir = workspace_dir / "practice" / "missing_cxx"
            cpp_dir.mkdir(parents=True)
            (cpp_dir / "main.cpp").write_text("int main(){return 0;}\n", encoding="utf-8")
            empty_bin = workspace_dir / "empty_bin"
            empty_bin.mkdir()
            missing_cxx = execute_script(
                "run.sh",
                [str(cpp_dir)],
                workspace_dir,
                temp_probe_dir,
                RunOptions(minimal_path_without=f"{empty_bin}:/bin"),
            )
            self.assertNotEqual(missing_cxx.returncode, 0)
            self.assertIn("clang++", missing_cxx.stderr)
            self.assertEqual(os.listdir(temp_probe_dir), [])


if __name__ == "__main__":
    sys.exit(unittest.main())

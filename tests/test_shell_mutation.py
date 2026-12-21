# ---
# title: tests/test_shell_mutation.py
# description: scripts/*.sh 6종의 60종 변이체(MT-01~MT-60) 실제 행동 unittest 스위트 변이 실행기
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] 기존 private 프로브(`MUTATION_PROBES`) 순환 검증을 제거하고, `override_scripts_dir` 샌드박스
#   리다이렉션을 통해 `tests/test_*.py`의 실제 `unittest.TestCase` 행동 테스트를 변이된 셸 스크립트에
#   직접 실행함으로써 60종 비등가 변이체(MT-01~MT-60, 기존 42종 + 12개 생존 공백 18종)의 100% 사살을 보증한다.
#   출처: Papadakis et al. 2019 (DOI:10.1016/bs.adcom.2018.03.015), Jia & Harman(2011) Mutation Testing,
#   OpenJDK JEP 330 (https://openjdk.org/jeps/330), ISO/IEC/IEEE 29119-4,
#   ISTQB CTFL v4.0.1 §4.3, 『유닛 테스팅 단위 테스트』 Ch.4,
#   『리팩터링 2판』 Ch.6(모듈 추출·클래스 추출), 『클린 소프트웨어』(SRP),
#   『읽기 쉬운 코드』 Ch.2–3, 『Code Complete 2』 Ch.7·8·11, PEP 257,
#   MITRE CWE-22/CWE-59/CWE-367, POSIX.1-2024 Ch.12.2, Google Shell Style Guide.
# [동작] 입력: `SHELL_MUTANTS`(60종) → 처리: (1) 모든 킬러 테스트 ID가 비순환 실제 `test_*.py` 행동
#   테스트임을 검증하고 원본 `scripts/` 기준 전수 통과 확인 (2) 격리 샌드박스에 `scripts/`를 복제한 뒤
#   각 변이체의 실행 코드 지정 출현 1줄만 치환해 `override_scripts_dir` 하에서 실제 `unittest` 스위트를 실행
#   (3) 원본 복원 → 출력: 기준 통과 및 60/60(100%) 실제 스위트 사살 단언
# [확인] `python3 -B -m unittest tests/test_shell_mutation.py`, `pytest -p no:cacheprovider`,
#   `arch-fitness.py --strict tests`, `ruff check --no-cache tests`, `source-header lint --strict scripts tests` 통과.
# [한계] 변이 테스트는 핵심 보안·자원·정확성 불변식 60종을 실제 행동 스위트로 사살하며,
#   전체 AST 연산자 조합의 무작위 전수 생성은 포함하지 않는다.
"""Real-suite mutation testing runner enforcing a 100% kill rate without private probes."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from collections.abc import Sequence
from pathlib import Path

from tests.mutation_probes import (
    SHELL_MUTANTS,
    ShellMutantSpec,
    validate_real_behavioral_test_id,
)
from tests.script_test_harness import SCRIPTS_DIR, override_scripts_dir


class TestShellMutationTesting(unittest.TestCase):
    """Execute declarative shell mutations against real behavioral unittest tests."""

    def _mutate_executable_code_only(
        self,
        original_text: str,
        target_snippet: str,
        replacement_snippet: str,
        occurrence: int = 1,
    ) -> str:
        mutated_lines: list[str] = []
        seen_matches = 0
        replaced = False
        for line in original_text.splitlines(keepends=True):
            is_code = not line.lstrip().startswith("#")
            if is_code and target_snippet in line:
                seen_matches += 1
                if seen_matches == occurrence:
                    mutated_lines.append(line.replace(target_snippet, replacement_snippet, 1))
                    replaced = True
                    continue
            mutated_lines.append(line)
        self.assertTrue(
            replaced,
            f"executable snippet occurrence {occurrence} not found: {target_snippet!r}",
        )
        return "".join(mutated_lines)

    def _run_real_behavioral_tests(
        self, test_case_ids: Sequence[str], *, failfast: bool
    ) -> unittest.TestResult:
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        for test_case_id in test_case_ids:
            validate_real_behavioral_test_id(test_case_id)
            suite.addTests(loader.loadTestsFromName(test_case_id))
        result = unittest.TestResult()
        result.failfast = failfast
        suite.run(result)
        return result

    def _evaluate_single_mutant(
        self, sandbox_scripts: Path, mutant: ShellMutantSpec
    ) -> bool:
        target_script = sandbox_scripts / mutant.script_name
        original_text = target_script.read_text(encoding="utf-8")
        mutated_text = self._mutate_executable_code_only(
            original_text,
            mutant.target_snippet,
            mutant.replacement_snippet,
            occurrence=mutant.occurrence,
        )
        target_script.write_text(mutated_text, encoding="utf-8")
        target_script.chmod(0o755)
        try:
            with override_scripts_dir(sandbox_scripts):
                mutant_result = self._run_real_behavioral_tests(
                    mutant.killer_test_ids, failfast=True
                )
        finally:
            target_script.write_text(original_text, encoding="utf-8")
            target_script.chmod(0o755)
        return not mutant_result.wasSuccessful()

    def test_shell_mutation_score_one_hundred_percent(self) -> None:
        """Verify every declared shell mutant in SHELL_MUTANTS is killed by real tests."""
        unique_killer_ids = list(
            dict.fromkeys(
                test_id
                for mutant in SHELL_MUTANTS
                for test_id in mutant.killer_test_ids
            )
        )
        baseline_result = self._run_real_behavioral_tests(
            unique_killer_ids, failfast=False
        )
        self.assertTrue(
            baseline_result.wasSuccessful(),
            f"baseline real behavioral tests failed: "
            f"failures={baseline_result.failures} errors={baseline_result.errors}",
        )

        killed_count = 0
        survivors: list[str] = []
        with tempfile.TemporaryDirectory() as sandbox_root:
            sandbox_scripts = Path(sandbox_root) / "scripts"
            shutil.copytree(SCRIPTS_DIR, sandbox_scripts)
            for mutant in SHELL_MUTANTS:
                if self._evaluate_single_mutant(sandbox_scripts, mutant):
                    killed_count += 1
                else:
                    survivors.append(f"{mutant.mutant_id}:{mutant.script_name}")

        mutation_score = (killed_count / len(SHELL_MUTANTS)) * 100.0
        self.assertEqual(
            survivors,
            [],
            f"Real-suite mutation score {mutation_score:.1f}% < 100%; survivors={survivors}",
        )


if __name__ == "__main__":
    sys.exit(unittest.main())

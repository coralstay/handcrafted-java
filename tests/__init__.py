# ---
# title: tests/__init__.py
# description: handcrafted-java 스크립트 테스트 패키지 초기화 마커
# authors: [coralstay]
# license: AGPL-3.0-only
# status: draft
# created_date: '2026-12-12'
# updated_date: '2026-12-12'
# ---
# [왜] `python3 -B -m unittest` 기본 탐색, `pytest`, `arch-fitness.py`가 `tests/` 하위 모듈을
#   일관된 패키지 그래프(`tests.*`)로 인식하도록 패키지 경계를 명시한다.
#   출처: 『클린 소프트웨어』(SRP·ADP), 『리팩터링 2판』 Ch.6(모듈 추출),
#   『읽기 쉬운 코드』 Ch.2, 『Code Complete 2』 Ch.7, PEP 257, POSIX.1-2024, Google Shell Style Guide.
# [동작] 패키지 경계만 선언하며 런타임 부작용·외부 의존성 없이 빈 초기화로 종료한다.
# [확인] `python3 -B -m unittest`, `pytest -p no:cacheprovider`, `arch-fitness.py --strict tests`,
#   `ruff check tests`, `source-header lint --strict tests` 통과.
# [한계] 동적 테스트 등록 로직은 포함하지 않으며 각 `test_*.py` 모듈이 독립적으로 테스트를 선언한다.
"""Test package for handcrafted-java canonical track scripts."""

# ruff: noqa: ERA001 -- source-header YAML frontmatter comments trigger ERA001 false positives.

from __future__ import annotations

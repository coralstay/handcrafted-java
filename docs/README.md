---
title: handcrafted-java-docs-index
description: coralstay/handcrafted-java 학습 트랙 전체 문서 색인 및 역할별 안내
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

<!-- [왜] handcrafted-java 학습 트랙의 실습 안내, 1:1 미러링 규격, 검증 리포트, 참고 자료를 단일 색인으로 묶어 진입 경로를 단순화한다. -->
<!-- [동작] 루트 문서(README.md, PRACTICE_GUIDE.md, PROJECT_STRUCTURE.md), 트랙 매니페스트(.doctree-track.yaml), docsync 산출물(VERIFICATION.md, facts.v1.json, evidence.v1.json), 참고 자료(references/README.md)를 역할별 표로 연결한다. -->
<!-- [확인] ~/githubs/bin/docsync check --strict . 및 ~/githubs/bin/source-header lint --strict docs/README.md 통과로 상대 링크·표·머리말 정합성을 검증한다. -->
<!-- [한계] 개별 도서 전사 중간 산출물(content_data/) 및 실습 패키지(practice/**/README.md)는 .gitignore 격리 대상이므로 본 정적 색인에 수록하지 않는다. -->

# 문서 색인 (`coralstay/handcrafted-java`)

| 구분 | 문서 | 경로 | 설명 |
| :--- | :--- | :--- | :--- |
| **대문** | 저장소 루트 안내 | [`README.md`](../README.md) | 5단 요약 카드, 핵심 구조, 디렉터리 트리, 빠른 시작 명령 |
| **실습** | 수련(Kata) 실습 가이드 | [`PRACTICE_GUIDE.md`](../PRACTICE_GUIDE.md) | 실행·테스트·초기화·역추적·스니펫 명령 6종 안내 |
| **규격** | 디렉터리 및 미러링 규격 | [`PROJECT_STRUCTURE.md`](../PROJECT_STRUCTURE.md) | `doctree scaffold handcrafted` 6대 디렉터리 1:1 미러링 규칙 |
| **출처** | 참고 규격 및 원서·오픈소스 | [`references/README.md`](../references/README.md) | Java/JVM 명세, 20권 원서 코퍼스, 고정 오픈소스 7종 목록 |
| **검증** | 표준 기계 실측 리포트 | [`docs/docsync/VERIFICATION.md`](docsync/VERIFICATION.md) | `docsync` 오프라인 검증 판정 및 무결성 확인 명령 |
| **원장** | 사실 원장 · 증거 매니페스트 | [`docs/docsync/facts.v1.json`](docsync/facts.v1.json) | `VERIFICATION.md` 생성에 쓰이는 JSON 원장 (`evidence.v1.json` 연동) |
| **설정** | 트랙 메타데이터 매니페스트 | [`.doctree-track.yaml`](../.doctree-track.yaml) | 트랙 식별자(`handcrafted-java`), 대상 언어(`java`, `kotlin`) 정의 |
| **도구** | 실행·채점·복원 스크립트 | [`scripts/`](../scripts/) | `run.sh`, `test.sh`, `reset.sh`, `locate.sh`, `snippets.sh`, `help.sh` |

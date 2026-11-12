---
title: PRACTICE_GUIDE
description: 실습 실행·단위 테스트·함정 점검·원문 역추적·스니펫 조회 순서를 안내하는 수련(Kata) 실습 가이드
authors: [coralstay]
license: AGPL-3.0-only
status: draft
created_date: '2026-11-06'
updated_date: '2026-11-06'
---
# handcrafted-java 수련(Kata) 실습 가이드

1. 실습 코드 실행: `./scripts/run.sh practice/<트랙_또는_분류>/<도서_슬러그>/<장>/<절>`
2. 단위 테스트 검증: `./scripts/test.sh practice/<트랙_또는_분류>/<도서_슬러그>/<장>/<절>`
3. 실패 조건 및 함정 점검: 각 절 폴더의 `PITFALLS.md`에서 경계값·오답 패턴·성능 유의사항 확인
4. 원문 페이지 역추적: `./scripts/locate.sh <키워드_또는_경로>`
5. 핵심 스니펫 조회: `./scripts/snippets.sh`

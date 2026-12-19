---
title: handcrafted-java
description: Java 25 언어 명세·JVM·동시성·Spring·영속성 원서 코퍼스를 수련 과제(Kata)와 단위 테스트로 전환해 축적하는 freeride 핸드크래프트 트랙
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-11-06'
updated_date: '2026-12-19'
---

<!-- [왜] Java·Kotlin·JVM·Spring 원서 코퍼스를 정적 메모에 그치지 않고 1:1 미러링 구조와 실행·채점·복원 스크립트 기반의 수련 과제로 축적하고, docsync v2 learning_track 규격으로 문서 일관성을 유지한다. -->
<!-- [동작] 상단 5단 요약 카드와 통일 5절(핵심 구조, 저장소 구조, 빠른 시작, 문서 지도, 적용 경계 및 라이선스)로 트랙 구조·실행 명령·필수 문서를 연결한다. -->
<!-- [확인] ~/githubs/bin/docsync check --strict ., ~/githubs/bin/source-header lint --strict README.md, python3 -m unittest discover -s tests -t . 통과로 검증한다. -->
<!-- [한계] contents/ 원서 20권의 전사 산출물(content_data/) 및 실습 패키지(practice/)는 아직 스캐폴딩 전 단계이며 .gitignore 격리 대상이다. -->

# handcrafted-java

- **소개**: `Java 25` 언어 명세(`Java Language Specification`), 자바 가상 머신(`Java Virtual Machine`) 내부 구조, 동시성·`Spring`·영속성 원서 코퍼스를 직접 구현하고 단위 테스트로 검증하는 수련 과제(`Kata`)로 전환해 축적하는 [`freeride`](https://github.com/coralstay/freeride) 핸드크래프트 트랙 저장소입니다. 도서 스냅샷·전사·스캐폴딩 자동화는 [`doctree`](https://github.com/coralstay/doctree)가 담당하며, 거시 목표는 [`coralstay` 프로필 대문(실험 1 · 지식의 코드화)](https://github.com/coralstay/coralstay)을 따릅니다.
- **실측 · 특징**: 로컬 `contents/` 원서 `20`권, `.opensource/` 고정 오픈소스 `7`종(`spring-framework v6.2.1` · `spring-boot v3.4.1` · `spring-security 6.4.2` · `hibernate-orm 6.6.4` · `tomcat 10.1.34` · `junit5 r5.11.4` · `kotlin v2.1.0`), `scripts/` 실행·채점·복원·역추적 도구 `6`종, `tests/` 테스트 모듈 `7`종을 갖추고 있습니다. 현재 `content_data/`·`practice/`·`tips/` 파생 산출물은 생성 전 초기 상태입니다.
- **트랙 · 실습 실행**: [실습 진행 안내 (`PRACTICE_GUIDE.md`)](PRACTICE_GUIDE.md) · [`./scripts/help.sh`](scripts/help.sh) · [`./scripts/run.sh`](scripts/run.sh) · [`./scripts/test.sh`](scripts/test.sh)
- **규격 · 문서 지도**: [트랙 · 미러링 규격 (`PROJECT_STRUCTURE.md`)](PROJECT_STRUCTURE.md) · [전체 문서 (`docs/README.md`)](docs/README.md)
- **검증 · 출처**: [실측 검증 리포트 (`VERIFICATION.md`)](docs/docsync/VERIFICATION.md) · [참고 자료 (`references/README.md`)](references/README.md)

---

## 1. 핵심 구조

```text
contents/<도서명>/  ──(파싱·전사)──► content_data/<도서명>/ ──(실습화)──► practice/<도서명>/<장>/<절>/
  원본 도서 PDF                         index.json · *-Npage.txt             README.md · PITFALLS.md · main.* · test.*
```

| 디렉터리 | 미러링 및 역할 | 추적 경계 |
| :--- | :--- | :--- |
| `contents/` | 원본 도서 `PDF` 및 2단 시각-언어 모델(`Vision-Language Model`) 전처리 산출물 | `.gitignore` 격리 |
| `content_data/` | `contents/<도서명>/`를 1:1 미러링한 페이지별 텍스트 중간 표현(`index.json`, `*-Npage.txt`, `assets/`) | `.gitignore` 격리 |
| `practice/` | `<도서명>/<장>/<절>` 4대 표준 파일(`README.md`, `PITFALLS.md`, `main.*`, `test.*`) 및 `.skeleton/` | 코드·테스트 추적 (`README.md`·`assets/`·`.skeleton/` 제외) |
| `scripts/` | 실습 실행(`run.sh`)·채점(`test.sh`)·초기화(`reset.sh`)·역추적(`locate.sh`)·스니펫(`snippets.sh`)·안내(`help.sh`) | Git 추적 |
| `tips/` | `@snippet` / `[[snippet]]` 추출 레지스트리(`snippets_registry.json`), 대시보드(`snippets.md`), 초안(`posts/`) | Git 추적 |
| `.opensource/` · `.book-sources/` | 참고용 고정 오픈소스 심볼릭 링크 `7`종 및 도서 부록 코드(`Pro-Spring-7`) | 심볼릭 링크·부록 로컬 관리 |

---

## 2. 저장소 구조

```text
handcrafted-java/
├── .docsync.json               # docsync v2 선언적 매니페스트 (project_type: learning_track)
├── .doctree-track.yaml         # 트랙 메타데이터 (target_lang: java, content_langs: java, kotlin)
├── PRACTICE_GUIDE.md           # 실습 진행 안내 (실행·채점·복원·역추적·스니펫)
├── PROJECT_STRUCTURE.md        # doctree scaffold handcrafted 6대 디렉터리 1:1 미러링 규격
├── docs/                       # 문서 색인(README.md) 및 docsync 산출물(facts·evidence·VERIFICATION)
├── references/                 # 공식 명세·원서 코퍼스·고정 오픈소스 출처(README.md)
├── scripts/                    # 6종 실습 자동화 셸 스크립트 (run, test, reset, locate, snippets, help)
├── tests/                      # 스크립트 멱등성·격리·보안 경계·아키텍처 피트니스 검증 스위트
├── contents/                   # 원본 도서 코퍼스 20권 (.gitignore 격리)
├── content_data/               # 페이지별 파싱 중간 산출물 (.gitignore 격리)
├── practice/                   # 장·절 단위 수련 과제 및 테스트 패키지
└── tips/                       # 검증 스니펫 레지스트리 및 포스트 초안
```

---

## 3. 빠른 시작

```bash
./scripts/help.sh                                   # 실습 도구 6종 치트시트 출력
./scripts/run.sh practice/<도서명>/<장>/<절>        # 실습 코드 실행 (단일 파일 Java/Python/C/C++/SQL 지원)
./scripts/test.sh practice/<도서명>/<장>/<절>       # 단위 테스트 채점 실행
./scripts/reset.sh practice/<도서명>/<장>/<절>      # .skeleton/ 초기 상태로 원자적 복원
./scripts/locate.sh <키워드_또는_경로>              # practice/·content_data/ 원문 위치 역추적
python3 -m unittest discover -s tests -t . -v       # 트랙 스크립트 안전성·아키텍처 피트니스 검증
~/githubs/bin/docsync check --strict .              # 문서 매트릭스 및 README 포맷 엄격 검증
```

---

## 4. 문서 지도

| 문서 | 경로 | 내용 |
| :--- | :--- | :--- |
| **실습 진행 안내** | [`PRACTICE_GUIDE.md`](PRACTICE_GUIDE.md) | `scripts/*.sh` 실행·채점·복원·역추적·스니펫 사용 요약 |
| **디렉터리 · 미러링 규격** | [`PROJECT_STRUCTURE.md`](PROJECT_STRUCTURE.md) | `doctree scaffold handcrafted` 6대 디렉터리 및 1:1 미러링 규칙 |
| **전체 문서 색인** | [`docs/README.md`](docs/README.md) | 저장소 내 모든 문서·매니페스트·스크립트 역할별 색인 |
| **참고 자료 및 출처** | [`references/README.md`](references/README.md) | Java/JVM 명세, `.opensource/MANIFEST.json` 7종, 원서 20종 목록 |
| **기계 실측 검증 리포트** | [`docs/docsync/VERIFICATION.md`](docs/docsync/VERIFICATION.md) | `docsync` 사실 원장(`facts.v1.json`) 기반 검증 요약 |
| **트랙 설정 매니페스트** | [`.doctree-track.yaml`](.doctree-track.yaml) | 트랙 이름과 지원 언어(`java`, `kotlin`) 정의 |

---

## 5. 적용 경계 및 라이선스

- **적용 경계**: 이 저장소는 원서 기반 수련 과제(`Kata`)와 오프라인 실행·채점 스크립트를 제공하며, 원서 PDF 전사·스캐폴딩 엔진 자체는 [`doctree`](https://github.com/coralstay/doctree)가 담당합니다. 저작권이 있는 원본 도서 PDF(`contents/`)와 대용량 외부 소스(`.book-sources/`)는 Git 저장소에 포함하지 않습니다.
- **라이선스**: 직접 작성한 코드와 문서는 `GNU AGPL-3.0-only`([`LICENSE`](LICENSE))를 따르며, Gradle Wrapper 관련 항목은 `Apache-2.0` 라이선스를 따릅니다.

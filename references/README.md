---
title: handcrafted-java-references
description: coralstay/handcrafted-java 학습 트랙의 공식 언어·가상 머신 명세, 도서 코퍼스 및 연동 오픈소스 참고 자료 목록
authors: [coralstay, ai-antigravity]
license: AGPL-3.0-only
status: draft
created_date: '2026-12-19'
updated_date: '2026-12-19'
---

<!-- [왜] handcrafted-java 트랙의 수련 과제와 실행 스크립트가 근거로 삼는 공식 언어·가상 머신 명세, 원서 코퍼스, 고정 오픈소스 및 툴체인 출처를 추적 가능하게 정리한다. -->
<!-- [동작] 공식 표준 명세, .opensource/MANIFEST.json 기준 연동 오픈소스 7종, contents/ 원서 코퍼스 20종 범주, freeride·doctree 툴체인 연계를 표와 목록으로 제공한다. -->
<!-- [확인] ~/githubs/bin/docsync check --strict . 및 ~/githubs/bin/source-header lint --strict references/README.md 통과로 링크·표·머리말 규격 준수를 확인한다. -->
<!-- [한계] 저작권이 있는 원서 PDF(contents/)와 대용량 오픈소스 심볼릭 링크(.opensource/, .book-sources/)는 Git 추적에서 제외되며 로컬 매니페스트 메타데이터만 참조한다. -->

# 참고 자료 및 출처 (`coralstay/handcrafted-java`)

## 1. 공식 언어 · 가상 머신 · 표준 명세

| 영역 | 명세 및 표준 | 활용 범위 |
| :--- | :--- | :--- |
| **Java 언어 명세** | Java Language Specification (Java SE 25) | 문법·타입·변환·제네릭·동시성·패턴 매칭 학습 기준 |
| **Java 가상 머신 명세** | Java Virtual Machine Specification (Java SE 25) | 클래스 파일 구조·바이트코드·메모리 모델·실행 엔진 학습 기준 |
| **Java 확장 제안** | OpenJDK JEP 293 / JEP 330 (`@argfile` 및 단일 파일 실행) | `scripts/run.sh`·`scripts/test.sh` 단일 파일 실행 계약 |
| **셸 스크립트 계약** | POSIX.1-2024 Ch.12.2 · Google Shell Style Guide · `no-color.org` | `scripts/*.sh` 6종 옵션·보안·무색상 출력 규약 |

## 2. 버전 고정 연동 오픈소스 (`.opensource/MANIFEST.json` 기준 7종)

로컬 `.opensource/` 심볼릭 링크와 `.opensource/MANIFEST.json` 및 `.opensource/BOOK_OSS_MAP.json`은 도서 코퍼스 20권과 아래 7개 오픈소스 저장소 버전을 연결합니다.

| 슬러그 | 고정 버전 | 연결 경로 | 업스트림 역할 |
| :--- | :--- | :--- | :--- |
| `spring-framework` | `v6.2.1` | `.opensource/spring-framework` | Core IoC, AOP, Web MVC, Transaction 내부 구조 참고 |
| `spring-boot` | `v3.4.1` | `.opensource/spring-boot` | 자동 구성·실행 가능 애플리케이션 구조 참고 |
| `spring-security` | `6.4.2` | `.opensource/spring-security` | 인증·인가 필터 체인 및 보안 아키텍처 참고 |
| `hibernate-orm` | `6.6.4` | `.opensource/hibernate-orm` | 영속성 컨텍스트·엔티티 매핑·지연 로딩 참고 |
| `tomcat` | `10.1.34` | `.opensource/tomcat` | 서블릿 컨테이너·커넥터·동시성 처리 참고 |
| `junit5` | `r5.11.4` | `.opensource/junit5` | 단위 테스트 실행기 및 단언(Assertion) 계약 참고 |
| `kotlin` | `v2.1.0` | `.opensource/kotlin` | Kotlin 언어 명세 및 표준 라이브러리 참고 |

## 3. 원서 코퍼스 범주 (`contents/` 20권 · `.gitignore` 격리)

- **Java 언어 · JVM · 트러블슈팅**: `이펙티브-자바-3편`, `모던-자바-인-액션`, `모던-자바-동시성-프로그래밍`, `JAVA-CONCURRENCY-IN-PRACTICE`, `JVM-밑바닥까지-파헤치기`, `Trouble-shooting-java`
- **Kotlin**: `Atomic-Kotlin`, `이펙티브-코틀린`
- **Spring · 웹 · 서블릿/JSP**: `토비의-스프링-1`, `토비의-스프링-2`, `전문가를위한-스프링-5`, `스프링-5레시피-1`, `스프링-5-레시피-2`, `스프링으로-하는-마이크로서비스-구축`, `자바-웹-프로그래밍-Next-Step`, `자바-웹-개발-워크북`, `성낙현의-JSP-자바-웹-프로그래밍-2판`, `짧고-굵게-배우는-JSP-웹-프로그래밍과-스프링-프레임워크`
- **영속성 · JPA · Hibernate**: `Java-Persistence-with-Spring-Data-and-Hibernate`, `Persistence-Best-Practice-for-Java-Application`

## 4. 트랙 스캐폴딩 · 상위 체계

- **트랙 구조 규격**: [`PROJECT_STRUCTURE.md`](../PROJECT_STRUCTURE.md) (`doctree scaffold handcrafted` 6대 디렉터리 규격)
- **실습 진행 안내**: [`PRACTICE_GUIDE.md`](../PRACTICE_GUIDE.md) (`scripts/run.sh`, `scripts/test.sh`, `scripts/reset.sh`, `scripts/locate.sh`, `scripts/snippets.sh`)
- **상위 툴체인 · 연합 저장소**: [`freeride`](https://github.com/coralstay/freeride) · [`doctree`](https://github.com/coralstay/doctree) · [`coralstay`](https://github.com/coralstay/coralstay)

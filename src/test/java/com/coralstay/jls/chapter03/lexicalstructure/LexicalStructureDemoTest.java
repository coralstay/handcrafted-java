// ---
// title: LexicalStructureDemoTest
// description: LexicalStructureDemo의 JLS 3장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter03.lexicalstructure;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 3: Lexical Structure — LexicalStructureDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된 경계값과
 * 예외 케이스까지 포함해서 검증한다. §3.10.5, §3.10.6은 JLS가 번호를 매긴
 * Example(3.10.5-1, 3.10.6-1~4)의 요점을 그대로 검증하면 된다.
 */
class LexicalStructureDemoTest {

    @Test
    @Disabled("TODO: JLS §3.1 Unicode - 모든 케이스 검증 필요")
    void unicode() {
        // TODO: JLS §3.1 Unicode의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.2 Lexical Translations - 모든 케이스 검증 필요")
    void lexicalTranslations() {
        // TODO: JLS §3.2 Lexical Translations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.3 Unicode Escapes - 모든 케이스 검증 필요")
    void unicodeEscapes() {
        // TODO: JLS §3.3 Unicode Escapes의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.4 Line Terminators - 모든 케이스 검증 필요")
    void lineTerminators() {
        // TODO: JLS §3.4 Line Terminators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.5 Input Elements and Tokens - 모든 케이스 검증 필요")
    void inputElementsAndTokens() {
        // TODO: JLS §3.5 Input Elements and Tokens의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.6 White Space - 모든 케이스 검증 필요")
    void whiteSpace() {
        // TODO: JLS §3.6 White Space의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.7 Comments - 모든 케이스 검증 필요")
    void comments() {
        // TODO: JLS §3.7 Comments의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.8 Identifiers - 모든 케이스 검증 필요")
    void identifiers() {
        // TODO: JLS §3.8 Identifiers의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.9 Keywords - 모든 케이스 검증 필요")
    void keywords() {
        // TODO: JLS §3.9 Keywords의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.1 Integer Literals - 모든 케이스 검증 필요")
    void integerLiterals() {
        // TODO: JLS §3.10.1 Integer Literals의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.2 Floating-Point Literals - 모든 케이스 검증 필요")
    void floatingPointLiterals() {
        // TODO: JLS §3.10.2 Floating-Point Literals의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.3 Boolean Literals - 모든 케이스 검증 필요")
    void booleanLiterals() {
        // TODO: JLS §3.10.3 Boolean Literals의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.4 Character Literals - 모든 케이스 검증 필요")
    void characterLiterals() {
        // TODO: JLS §3.10.4 Character Literals의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.5 String Literals (JLS Example 3.10.5-1) - 모든 케이스 검증 필요")
    void stringLiterals() {
        // TODO: JLS §3.10.5 String Literals, Example 3.10.5-1의 모든 요점(경계값, 예외 포함)을 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.6 Text Blocks (JLS Example 3.10.6-1, 3.10.6-2, 3.10.6-3, 3.10.6-4) - 모든 케이스 검증 필요")
    void textBlocks() {
        // TODO: JLS §3.10.6 Text Blocks, Example 3.10.6-1~4의 모든 요점(경계값, 예외 포함)을 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.7 Escape Sequences - 모든 케이스 검증 필요")
    void escapeSequences() {
        // TODO: JLS §3.10.7 Escape Sequences의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.10.8 The Null Literal - 모든 케이스 검증 필요")
    void nullLiteral() {
        // TODO: JLS §3.10.8 The Null Literal의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.11 Separators - 모든 케이스 검증 필요")
    void separators() {
        // TODO: JLS §3.11 Separators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §3.12 Operators - 모든 케이스 검증 필요")
    void operators() {
        // TODO: JLS §3.12 Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }
}

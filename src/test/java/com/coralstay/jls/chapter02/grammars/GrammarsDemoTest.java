// ---
// title: GrammarsDemoTest
// description: GrammarsDemo의 JLS 2장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter02.grammars;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 2: Grammars — GrammarsDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class GrammarsDemoTest {

    @Test
    @Disabled("TODO: JLS §2.1 Context-Free Grammars (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void contextFreeGrammars() {
        // TODO: JLS §2.1 Context-Free Grammars의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §2.2 The Lexical Grammar (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void theLexicalGrammar() {
        // TODO: JLS §2.2 The Lexical Grammar의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §2.3 The Syntactic Grammar (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void theSyntacticGrammar() {
        // TODO: JLS §2.3 The Syntactic Grammar의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §2.4 Grammar Notation (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void grammarNotation() {
        // TODO: JLS §2.4 Grammar Notation의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

// ---
// title: NamesDemoTest
// description: NamesDemo의 JLS 6장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter06.names;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 6: Names — NamesDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class NamesDemoTest {

    @Test
    @Disabled("TODO: JLS §6.1 Declarations (JLS Example 6.1-1, 6.1-2, 6.1-3, 6.1-4) - 모든 케이스 검증 필요")
    void declarations() {
        // TODO: JLS §6.1 Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.2 Names and Identifiers (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void namesAndIdentifiers() {
        // TODO: JLS §6.2 Names and Identifiers의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.3 Scope of a Declaration (JLS Example 6.3-1, 6.3-2) - 모든 케이스 검증 필요")
    void scopeOfADeclaration() {
        // TODO: JLS §6.3 Scope of a Declaration의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.4 Shadowing and Obscuring (JLS Example 6.4-1, 6.4.1-1, 6.4.1-2) - 모든 케이스 검증 필요")
    void shadowingAndObscuring() {
        // TODO: JLS §6.4 Shadowing and Obscuring의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.5 Determining the Meaning of a Name (JLS Example 6.5.2-1, 6.5.5.1-1, 6.5.5.2-1, 6.5.6.1-1, 6.5.6.1-2, 6.5.6.1-3, 6.5.6.2-1, 6.5.6.2-2, 6.5.7.1-1) - 모든 케이스 검증 필요")
    void determiningTheMeaningOfAName() {
        // TODO: JLS §6.5 Determining the Meaning of a Name의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.6 Access Control (JLS Example 6.6-1, 6.6-2, 6.6-3, 6.6-4, 6.6-5, 6.6.2-1) - 모든 케이스 검증 필요")
    void accessControl() {
        // TODO: JLS §6.6 Access Control의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §6.7 Fully Qualified Names and Canonical Names (JLS Example 6.7-1, 6.7-2) - 모든 케이스 검증 필요")
    void fullyQualifiedNamesAndCanonicalNames() {
        // TODO: JLS §6.7 Fully Qualified Names and Canonical Names의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

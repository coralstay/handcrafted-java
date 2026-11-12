// ---
// title: ConversionsAndContextsDemoTest
// description: ConversionsAndContextsDemo의 JLS 5장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter05.conversionsandcontexts;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 5: Conversions and Contexts — ConversionsAndContextsDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ConversionsAndContextsDemoTest {

    @Test
    @Disabled("TODO: JLS §5.1 Kinds of Conversion (JLS Example 5.1.2-1, 5.1.3-1, 5.1.3-2) - 모든 케이스 검증 필요")
    void kindsOfConversion() {
        // TODO: JLS §5.1 Kinds of Conversion의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.2 Assignment Contexts (JLS Example 5.2-1, 5.2-2, 5.2-3) - 모든 케이스 검증 필요")
    void assignmentContexts() {
        // TODO: JLS §5.2 Assignment Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.3 Invocation Contexts (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void invocationContexts() {
        // TODO: JLS §5.3 Invocation Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.4 String Contexts (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void stringContexts() {
        // TODO: JLS §5.4 String Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.5 Casting Contexts (JLS Example 5.5-1, 5.5-2, 5.5-3) - 모든 케이스 검증 필요")
    void castingContexts() {
        // TODO: JLS §5.5 Casting Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.6 Numeric Contexts (JLS Example 5.6-1, 5.6-2) - 모든 케이스 검증 필요")
    void numericContexts() {
        // TODO: JLS §5.6 Numeric Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §5.7 Testing Contexts (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void testingContexts() {
        // TODO: JLS §5.7 Testing Contexts의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

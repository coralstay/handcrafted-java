// ---
// title: ArraysDemoTest
// description: ArraysDemo의 JLS 10장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter10.arrays;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 10: Arrays — ArraysDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ArraysDemoTest {

    @Test
    @Disabled("TODO: JLS §10.1 Array Types (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void arrayTypes() {
        // TODO: JLS §10.1 Array Types의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.2 Array Variables (JLS Example 10.2-1, 10.2-2) - 모든 케이스 검증 필요")
    void arrayVariables() {
        // TODO: JLS §10.2 Array Variables의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.3 Array Creation (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void arrayCreation() {
        // TODO: JLS §10.3 Array Creation의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.4 Array Access (JLS Example 10.4-1) - 모든 케이스 검증 필요")
    void arrayAccess() {
        // TODO: JLS §10.4 Array Access의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.5 Array Store Exception (JLS Example 10.5-1) - 모든 케이스 검증 필요")
    void arrayStoreException() {
        // TODO: JLS §10.5 Array Store Exception의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.6 Array Initializers (JLS Example 10.6-1) - 모든 케이스 검증 필요")
    void arrayInitializers() {
        // TODO: JLS §10.6 Array Initializers의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.7 Array Members (JLS Example 10.7-1, 10.7-2) - 모든 케이스 검증 필요")
    void arrayMembers() {
        // TODO: JLS §10.7 Array Members의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.8 Class Objects for Arrays (JLS Example 10.8-1, 10.8-2) - 모든 케이스 검증 필요")
    void classObjectsForArrays() {
        // TODO: JLS §10.8 Class Objects for Arrays의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §10.9 An Array of Characters Is Not a String (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void anArrayOfCharactersIsNotAString() {
        // TODO: JLS §10.9 An Array of Characters Is Not a String의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

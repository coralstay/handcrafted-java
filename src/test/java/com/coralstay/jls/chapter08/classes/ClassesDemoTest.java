// ---
// title: ClassesDemoTest
// description: ClassesDemo의 JLS 8장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter08.classes;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 8: Classes — ClassesDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ClassesDemoTest {

    @Test
    @Disabled("TODO: JLS §8.1 Class Declarations (JLS Example 8.1.1.1-1, 8.1.1.1-2, 8.1.2-1, 8.1.2-2, 8.1.3-1, 8.1.3-2, 8.1.4-1, 8.1.4-2, 8.1.4-3, 8.1.5-1, 8.1.5-2, 8.1.5-3, 8.1.5-4) - 모든 케이스 검증 필요")
    void classDeclarations() {
        // TODO: JLS §8.1 Class Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.2 Class Members (JLS Example 8.2-1, 8.2-2, 8.2-3, 8.2-4, 8.2-5) - 모든 케이스 검증 필요")
    void classMembers() {
        // TODO: JLS §8.2 Class Members의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.3 Field Declarations (JLS Example 8.3-1, 8.3-2, 8.3.1.1-1, 8.3.1.1-2, 8.3.1.1-3, 8.3.1.3-1, 8.3.1.4-1, 8.3.2-1, 8.3.2-2, 8.3.3-1) - 모든 케이스 검증 필요")
    void fieldDeclarations() {
        // TODO: JLS §8.3 Field Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.4 Method Declarations (JLS Example 8.4.2-1, 8.4.3.1-1, 8.4.3.1-2, 8.4.3.6-1, 8.4.3.6-2, 8.4.6-1, 8.4.8-1, 8.4.8.1-1, 8.4.8.1-2, 8.4.8.2-1, 8.4.8.3-1, 8.4.8.3-2, 8.4.8.3-3, 8.4.8.3-4, 8.4.8.4-1, 8.4.9-1, 8.4.9-2) - 모든 케이스 검증 필요")
    void methodDeclarations() {
        // TODO: JLS §8.4 Method Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.5 Member Class and Interface Declarations (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void memberClassAndInterfaceDeclarations() {
        // TODO: JLS §8.5 Member Class and Interface Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.6 Instance Initializers (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void instanceInitializers() {
        // TODO: JLS §8.6 Instance Initializers의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.7 Static Initializers (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void staticInitializers() {
        // TODO: JLS §8.7 Static Initializers의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.8 Constructor Declarations (JLS Example 8.8-1, 8.8.7-1, 8.8.7.1-1, 8.8.7.1-2, 8.8.9-1, 8.8.9-2, 8.8.10-1) - 모든 케이스 검증 필요")
    void constructorDeclarations() {
        // TODO: JLS §8.8 Constructor Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.9 Enum Classes (JLS Example 8.9.2-1, 8.9.2-2, 8.9.3-1, 8.9.3-2, 8.9.3-3, 8.9.3-4) - 모든 케이스 검증 필요")
    void enumClasses() {
        // TODO: JLS §8.9 Enum Classes의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §8.10 Record Classes (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void recordClasses() {
        // TODO: JLS §8.10 Record Classes의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

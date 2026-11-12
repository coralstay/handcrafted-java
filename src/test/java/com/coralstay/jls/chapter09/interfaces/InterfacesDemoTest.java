// ---
// title: InterfacesDemoTest
// description: InterfacesDemo의 JLS 9장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter09.interfaces;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 9: Interfaces — InterfacesDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class InterfacesDemoTest {

    @Test
    @Disabled("TODO: JLS §9.1 Interface Declarations (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void interfaceDeclarations() {
        // TODO: JLS §9.1 Interface Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.2 Interface Members (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void interfaceMembers() {
        // TODO: JLS §9.2 Interface Members의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.3 Field (Constant) Declarations (JLS Example 9.3-1, 9.3-2, 9.3.1-1) - 모든 케이스 검증 필요")
    void fieldConstantDeclarations() {
        // TODO: JLS §9.3 Field (Constant) Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.4 Method Declarations (JLS Example 9.4.2-1) - 모든 케이스 검증 필요")
    void methodDeclarations() {
        // TODO: JLS §9.4 Method Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.5 Member Class and Interface Declarations (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void memberClassAndInterfaceDeclarations() {
        // TODO: JLS §9.5 Member Class and Interface Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.6 Annotation Interfaces (JLS Example 9.6.1-1, 9.6.1-2, 9.6.1-3, 9.6.2-1, 9.6.3-1, 9.6.3-2, 9.6.3-3) - 모든 케이스 검증 필요")
    void annotationInterfaces() {
        // TODO: JLS §9.6 Annotation Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.7 Annotations (JLS Example 9.7.1-1, 9.7.2-1, 9.7.3-1) - 모든 케이스 검증 필요")
    void annotations() {
        // TODO: JLS §9.7 Annotations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.8 Functional Interfaces (JLS Example 9.8-1, 9.8-2, 9.8-3) - 모든 케이스 검증 필요")
    void functionalInterfaces() {
        // TODO: JLS §9.8 Functional Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §9.9 Function Types (JLS Example 9.9-1, 9.9-2) - 모든 케이스 검증 필요")
    void functionTypes() {
        // TODO: JLS §9.9 Function Types의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

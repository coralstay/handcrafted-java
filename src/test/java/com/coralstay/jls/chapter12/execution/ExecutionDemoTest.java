// ---
// title: ExecutionDemoTest
// description: ExecutionDemo의 JLS 12장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter12.execution;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 12: Execution — ExecutionDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ExecutionDemoTest {

    @Test
    @Disabled("TODO: JLS §12.1 Java Virtual Machine Startup (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void javaVirtualMachineStartup() {
        // TODO: JLS §12.1 Java Virtual Machine Startup의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.2 Loading of Classes and Interfaces (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void loadingOfClassesAndInterfaces() {
        // TODO: JLS §12.2 Loading of Classes and Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.3 Linking of Classes and Interfaces (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void linkingOfClassesAndInterfaces() {
        // TODO: JLS §12.3 Linking of Classes and Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.4 Initialization of Classes and Interfaces (JLS Example 12.4.1-1, 12.4.1-2, 12.4.1-3) - 모든 케이스 검증 필요")
    void initializationOfClassesAndInterfaces() {
        // TODO: JLS §12.4 Initialization of Classes and Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.5 Creation of New Class Instances (JLS Example 12.5-1, 12.5-2, 12.5-3) - 모든 케이스 검증 필요")
    void creationOfNewClassInstances() {
        // TODO: JLS §12.5 Creation of New Class Instances의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.6 Finalization of Class Instances (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void finalizationOfClassInstances() {
        // TODO: JLS §12.6 Finalization of Class Instances의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.7 Unloading of Classes and Interfaces (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void unloadingOfClassesAndInterfaces() {
        // TODO: JLS §12.7 Unloading of Classes and Interfaces의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §12.8 Program Exit (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void programExit() {
        // TODO: JLS §12.8 Program Exit의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

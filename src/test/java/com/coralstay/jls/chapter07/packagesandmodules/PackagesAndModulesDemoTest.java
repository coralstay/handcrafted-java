// ---
// title: PackagesAndModulesDemoTest
// description: PackagesAndModulesDemo의 JLS 7장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter07.packagesandmodules;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 7: Packages and Modules — PackagesAndModulesDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class PackagesAndModulesDemoTest {

    @Test
    @Disabled("TODO: JLS §7.1 Package Members (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void packageMembers() {
        // TODO: JLS §7.1 Package Members의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.2 Host Support for Modules and Packages (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void hostSupportForModulesAndPackages() {
        // TODO: JLS §7.2 Host Support for Modules and Packages의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.3 Compilation Units (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void compilationUnits() {
        // TODO: JLS §7.3 Compilation Units의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.4 Package Declarations (JLS Example 7.4.2-1) - 모든 케이스 검증 필요")
    void packageDeclarations() {
        // TODO: JLS §7.4 Package Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.5 Import Declarations (JLS Example 7.5.1-1, 7.5.1-2, 7.5.1-3, 7.5.1-4, 7.5.2-1, 7.5.5-1, 7.5.5-2, 7.5.5-3) - 모든 케이스 검증 필요")
    void importDeclarations() {
        // TODO: JLS §7.5 Import Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.6 Top Level Class and Interface Declarations (JLS Example 7.6-1, 7.6-2, 7.6-3) - 모든 케이스 검증 필요")
    void topLevelClassAndInterfaceDeclarations() {
        // TODO: JLS §7.6 Top Level Class and Interface Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §7.7 Module Declarations (JLS Example 7.7.1-1 (본문 오탈자로 7.1.1-1로 표기됨)) - 모든 케이스 검증 필요")
    void moduleDeclarations() {
        // TODO: JLS §7.7 Module Declarations의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

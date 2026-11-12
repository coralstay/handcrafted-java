// ---
// title: TypeInferenceDemoTest
// description: TypeInferenceDemo의 JLS 18장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter18.typeinference;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 18: Type Inference — TypeInferenceDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class TypeInferenceDemoTest {

    @Test
    @Disabled("TODO: JLS §18.1 Concepts and Notation (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void conceptsAndNotation() {
        // TODO: JLS §18.1 Concepts and Notation의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §18.2 Reduction (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void reduction() {
        // TODO: JLS §18.2 Reduction의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §18.3 Incorporation (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void incorporation() {
        // TODO: JLS §18.3 Incorporation의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §18.4 Resolution (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void resolution() {
        // TODO: JLS §18.4 Resolution의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §18.5 Uses of Inference (JLS Example 18.5.5-1) - 모든 케이스 검증 필요")
    void usesOfInference() {
        // TODO: JLS §18.5 Uses of Inference의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

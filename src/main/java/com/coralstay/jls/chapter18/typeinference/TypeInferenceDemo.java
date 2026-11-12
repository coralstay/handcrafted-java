// ---
// title: TypeInferenceDemo
// description: JLS 18장 Type Inference 절별 실습 데모로 절마다 TODO 스텁을 두고 main이 목차 순서로 호출하는 단독 실행 진입점
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter18.typeinference;

/**
 * Chapter 18: Type Inference — 독립 실행 가능한 데모 진입점.
 *
 * <p>이 장의 절(section)마다 private static 메서드를 하나씩 두고, {@code main}에서
 * 순서대로 호출한다. 절을 공부할 때마다 해당 메서드 안을 직접 실습 코드로 채운다.
 * JLS 본문이 번호를 매긴 "Example X.Y-N"이 있는 절은 메서드 Javadoc에 그 번호를
 * 적어뒀다 — 그 예제를 그대로 타이핑해서 재현하면 된다. 번호가 없는 절은 본문
 * 설명만 있고 스펙이 별도로 박아둔 예제 코드는 없다는 뜻이다. 다른 장과
 * 무관하게 단독 실행 가능: {@code java --enable-preview -cp build/classes/java/main
 * com.coralstay.jls.chapter18.typeinference.TypeInferenceDemo}
 */
public final class TypeInferenceDemo {

    private TypeInferenceDemo() {  // ---- 1
    }

    public static void main(String[] args) {  // ---- 2
        System.out.println("=== Chapter 18: Type Inference ===");
        conceptsAndNotation();
        reduction();
        incorporation();
        resolution();
        usesOfInference();
    }

    /** JLS §18.1 Concepts and Notation — 공식 Example 번호 없음. */
    private static void conceptsAndNotation() {
        // TODO: 18.1 Concepts and Notation 내용 실습 코드 작성
        System.out.println("  §18.1 Concepts and Notation - TODO");
    }

    /** JLS §18.2 Reduction — 공식 Example 번호 없음. */
    private static void reduction() {
        // TODO: 18.2 Reduction 내용 실습 코드 작성
        System.out.println("  §18.2 Reduction - TODO");
    }

    /** JLS §18.3 Incorporation — 공식 Example 번호 없음. */
    private static void incorporation() {
        // TODO: 18.3 Incorporation 내용 실습 코드 작성
        System.out.println("  §18.3 Incorporation - TODO");
    }

    /** JLS §18.4 Resolution — 공식 Example 번호 없음. */
    private static void resolution() {
        // TODO: 18.4 Resolution 내용 실습 코드 작성
        System.out.println("  §18.4 Resolution - TODO");
    }

    /** JLS §18.5 Uses of Inference — JLS Example 18.5.5-1. */
    private static void usesOfInference() {
        // TODO: 18.5 Uses of Inference 내용 실습 코드 작성
        System.out.println("  §18.5 Uses of Inference - TODO");
    }

}

// ======== 노트 ========
// 1 인스턴스화 금지
//   설명: 정적 main과 절별 정적 메서드만 담는 실습 홀더라서 private 생성자로 new를 막는다. 상태가 없는 클래스임을 코드로 못 박는 것이다.
// 2 장 단독 진입점
//   설명: 다른 장 클래스에 의존하지 않고 java -cp 로 이 클래스만 실행할 수 있어야 한다. main이 절 메서드를 JLS 목차 순서대로 호출하므로 출력 순서가 곧 목차 순서이고, 순서가 어긋나면 절을 빠뜨렸다는 신호다.
//   개념: 실습 스텁(TODO 메서드)

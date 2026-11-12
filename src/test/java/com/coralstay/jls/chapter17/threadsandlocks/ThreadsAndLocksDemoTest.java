// ---
// title: ThreadsAndLocksDemoTest
// description: ThreadsAndLocksDemo의 JLS 17장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter17.threadsandlocks;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 17: Threads and Locks — ThreadsAndLocksDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ThreadsAndLocksDemoTest {

    @Test
    @Disabled("TODO: JLS §17.1 Synchronization (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void synchronization() {
        // TODO: JLS §17.1 Synchronization의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.2 Wait Sets and Notification (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void waitSetsAndNotification() {
        // TODO: JLS §17.2 Wait Sets and Notification의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.3 Sleep and Yield (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void sleepAndYield() {
        // TODO: JLS §17.3 Sleep and Yield의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.4 Memory Model (JLS Example 17.4-1, 17.4.5-1, 17.4.8-1) - 모든 케이스 검증 필요")
    void memoryModel() {
        // TODO: JLS §17.4 Memory Model의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.5 final Field Semantics (JLS Example 17.5-1, 17.5-2, 17.5.3-1) - 모든 케이스 검증 필요")
    void finalFieldSemantics() {
        // TODO: JLS §17.5 final Field Semantics의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.6 Word Tearing (JLS Example 17.6-1) - 모든 케이스 검증 필요")
    void wordTearing() {
        // TODO: JLS §17.6 Word Tearing의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §17.7 Non-Atomic Treatment of double and long (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void nonAtomicTreatmentOfDoubleAndLong() {
        // TODO: JLS §17.7 Non-Atomic Treatment of double and long의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

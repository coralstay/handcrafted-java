// ---
// title: ExpressionsDemoTest
// description: ExpressionsDemo의 JLS 15장 절별 테스트 스텁으로 전부 @Disabled 상태이며 구현 시 해제한다
// authors: [coralstay]
// license: AGPL-3.0-only
// status: draft
// created_date: '2026-11-06'
// updated_date: '2026-11-06'
// ---
package com.coralstay.jls.chapter15.expressions;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Chapter 15: Expressions — ExpressionsDemo에 대응하는 절별 테스트.
 *
 * <p>절을 실제로 구현할 때 {@code @Disabled}를 지우고, JLS에 명시된
 * 경계값과 예외 케이스까지 포함해서 검증한다. Example 번호가 있는 절은
 * 그 예제가 보여주는 요점을 그대로 assertion으로 옮기면 된다.
 */
class ExpressionsDemoTest {

    @Test
    @Disabled("TODO: JLS §15.1 Evaluation, Denotation, and Result (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void evaluationDenotationAndResult() {
        // TODO: JLS §15.1 Evaluation, Denotation, and Result의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.2 Forms of Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void formsOfExpressions() {
        // TODO: JLS §15.2 Forms of Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.3 Type of an Expression (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void typeOfAnExpression() {
        // TODO: JLS §15.3 Type of an Expression의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.4 Floating-point Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void floatingPointExpressions() {
        // TODO: JLS §15.4 Floating-point Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.5 Expressions and Run-Time Checks (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void expressionsAndRunTimeChecks() {
        // TODO: JLS §15.5 Expressions and Run-Time Checks의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.6 Normal and Abrupt Completion of Evaluation (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void normalAndAbruptCompletionOfEvaluation() {
        // TODO: JLS §15.6 Normal and Abrupt Completion of Evaluation의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.7 Evaluation Order (JLS Example 15.7.1-1, 15.7.1-2, 15.7.1-3, 15.7.2-1, 15.7.4-1, 15.7.4-2) - 모든 케이스 검증 필요")
    void evaluationOrder() {
        // TODO: JLS §15.7 Evaluation Order의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.8 Primary Expressions (JLS Example 15.8.3-1) - 모든 케이스 검증 필요")
    void primaryExpressions() {
        // TODO: JLS §15.8 Primary Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.9 Class Instance Creation Expressions (JLS Example 15.9.4-1) - 모든 케이스 검증 필요")
    void classInstanceCreationExpressions() {
        // TODO: JLS §15.9 Class Instance Creation Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.10 Array Creation and Access Expressions (JLS Example 15.10.2-1, 15.10.2-2, 15.10.2-3, 15.10.4-1, 15.10.4-2, 15.10.4-3) - 모든 케이스 검증 필요")
    void arrayCreationAndAccessExpressions() {
        // TODO: JLS §15.10 Array Creation and Access Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.11 Field Access Expressions (JLS Example 15.11.1-1, 15.11.1-2, 15.11.2-1) - 모든 케이스 검증 필요")
    void fieldAccessExpressions() {
        // TODO: JLS §15.11 Field Access Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.12 Method Invocation Expressions (JLS Example 15.12.2-1, 15.12.2-2, 15.12.2-3, 15.12.4.1-1, 15.12.4.1-2, 15.12.4.4-1, 15.12.4.4-2, 15.12.4.5-1) - 모든 케이스 검증 필요")
    void methodInvocationExpressions() {
        // TODO: JLS §15.12 Method Invocation Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.13 Method Reference Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void methodReferenceExpressions() {
        // TODO: JLS §15.13 Method Reference Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.14 Postfix Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void postfixExpressions() {
        // TODO: JLS §15.14 Postfix Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.15 Unary Operators (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void unaryOperators() {
        // TODO: JLS §15.15 Unary Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.16 Cast Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void castExpressions() {
        // TODO: JLS §15.16 Cast Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.17 Multiplicative Operators (JLS Example 15.17.3-1, 15.17.3-2) - 모든 케이스 검증 필요")
    void multiplicativeOperators() {
        // TODO: JLS §15.17 Multiplicative Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.18 Additive Operators (JLS Example 15.18.1-1, 15.18.1-2) - 모든 케이스 검증 필요")
    void additiveOperators() {
        // TODO: JLS §15.18 Additive Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.19 Shift Operators (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void shiftOperators() {
        // TODO: JLS §15.19 Shift Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.20 Relational Operators (JLS Example 15.20.2-1) - 모든 케이스 검증 필요")
    void relationalOperators() {
        // TODO: JLS §15.20 Relational Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.21 Equality Operators (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void equalityOperators() {
        // TODO: JLS §15.21 Equality Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.22 Bitwise and Logical Operators (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void bitwiseAndLogicalOperators() {
        // TODO: JLS §15.22 Bitwise and Logical Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.23 Conditional-And Operator && (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void conditionalAndOperator() {
        // TODO: JLS §15.23 Conditional-And Operator &&의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.24 Conditional-Or Operator || (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void conditionalOrOperator() {
        // TODO: JLS §15.24 Conditional-Or Operator ||의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.25 Conditional Operator ?: (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void conditionalOperator() {
        // TODO: JLS §15.25 Conditional Operator ?:의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.26 Assignment Operators (JLS Example 15.26.1-1, 15.26.2-1, 15.26.2-2) - 모든 케이스 검증 필요")
    void assignmentOperators() {
        // TODO: JLS §15.26 Assignment Operators의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.27 Lambda Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void lambdaExpressions() {
        // TODO: JLS §15.27 Lambda Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.28 switch Expressions (공식 Example 번호 없음) - 모든 케이스 검증 필요")
    void switchExpressions() {
        // TODO: JLS §15.28 switch Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

    @Test
    @Disabled("TODO: JLS §15.29 Constant Expressions (JLS Example 15.29-1) - 모든 케이스 검증 필요")
    void constantExpressions() {
        // TODO: JLS §15.29 Constant Expressions의 모든 케이스(경계값, 예외, 컴파일 에러 포함)를 검증
        fail("not yet implemented");
    }

}

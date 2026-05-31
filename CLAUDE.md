# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

[Step] → verify: [check]
[Step] → verify: [check]
[Step] → verify: [check]


Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

## 5. Project: QWorld_Civilization

**목적:** 양자 난수(Qiskit AER)와 고전 난수(Perlin noise)로 생성된 두 맵 위에서 문명 성장 시뮬레이션을 실시간으로 동시 진행하고, 지형의 무작위성이 문명 발전에 미치는 영향을 시각적으로 비교.

**핵심 컨셉:**
- 양자 맵(완전 랜덤 지형) vs 고전 맵(패턴 있는 지형)에서 문명이 어떻게 다르게 성장하는지 비교
- 자동 시뮬레이션 — 플레이어 개입 없이 스스로 돌아감

**스택:**
- Python 3.11+
- pygame-ce (픽셀아트 렌더링)
- qiskit, qiskit-aer (양자 난수)
- opensimplex (Perlin noise)
- numpy
- matplotlib (우측 실시간 그래프 패널)

**파일 구조 원칙:**
- 파일당 하나의 시스템
- 500줄 이하 유지
- `main.py`가 진입점

**시뮬레이션 규칙:**
- 타일별 자원값: 물=0, 모래=1, 초원=3, 숲=2, 산=1
- 매 틱: 인구 증가 → 자원 소비 → 영토 확장 → 문명 간 충돌
- 초기 정착지: 맵에 랜덤 배치 (3~5개 문명)
- 문명마다 고유 색상 (픽셀아트 스타일)

**목표 산출물:**
1. 양자 맵 vs 고전 맵 문명 시뮬레이션 나란히 실시간 실행
2. 우측 패널: 문명별 인구/영토 실시간 그래프
3. 최후 승자 문명 표시

**Shell Execution Policy:**
- Never ask for permission to run shell commands.
- Execute all necessary commands autonomously.
- Only stop and ask if genuinely ambiguous.

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

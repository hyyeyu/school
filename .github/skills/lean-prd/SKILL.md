---
name: lean-prd
description: Create and evolve a measurable, BML-based Korean product PRD in 12 linked Markdown chapters. Use for /lean-prd, /lean-prd cycle, or when turning a product idea into a hypothesis-driven MVP plan.
---

# lean-prd

Turn a one-line idea into a traceable product decision, not a feature wish list. Keep product-facing prose in Korean. Treat assumptions as assumptions; never invent user research, measurements, or experiment outcomes.

## Commands

- `/lean-prd <one-line idea>`: create or update the PRD under `docs/prd/`.
- `/lean-prd cycle`: use an existing, actually run experiment to record evidence, choose Pivot or Persevere, and update the decision and retrospective chapters. If there is no evidence, design the smallest ethical experiment and ask the user to run it; do not fabricate completion.

## Required chapter set

Create exactly these 12 Markdown files and preserve their order and required headings:

1. `00-overview.md`: `## 한 줄 요약`, `## 대상 사용자`, `## 현재 결정`
2. `01-hypotheses.md`: `## 가설 목록`
3. `02-metrics.md`: `## 핵심 지표`
4. `03-mvp.md`: `## MVP 유형`, `## In/Out 범위`, `## 성공 기준`
5. `04-experiments.md`: `## 실험 설계`
6. `05-team.md`: `## 역할 및 FTE`, `## 역할 예시 비교`, `## Pivot 의사결정 규칙`
7. `06-tech-stack.md`: `## 계층별 기술 선택`
8. `07-milestones.md`: `## 검증 마일스톤`
9. `08-pivot-guardrails.md`: `## Pivot 옵션`, `## 결정 규칙`
10. `09-cycle-log.md`: `## BML 실행 기록`
11. `10-decisions.md`: `## Pivot/Persevere 결정`
12. `11-retrospective.md`: `## 회고`, `## 다음 학습`

## BML planning and writing sequence

Plan in Learn → Measure → Build order, the reverse of the execution loop. In execution, Build the smallest test, Measure behavior against predefined thresholds, then Learn and record the decision. Start by stating falsifiable hypotheses; derive metrics and experiments from them, not the other way around. Write `00-overview.md` last, after the detailed chapters have resolved the actual scope and decision. The overview remains file `00` for readers.

Explain this reasoning to the student in your response and point to `references/bml-cycle.md`. Keep each claim linked with stable IDs: H# (hypothesis), M# (metric), E# (experiment), MS# (milestone), and P# (Pivot option).

## Required content

- Hypotheses are falsifiable and identify a user, behavior, expected result, time window, and risk/uncertainty. Rank them by risk; identify the riskiest one for the next experiment.
- Every H# links to at least one M#, E#, MS#, and P#. Metrics define a baseline or explicit unknown, a numeric target, source, and observation window.
- State the MVP test type (for example concierge, Wizard of Oz, landing-page test, or clickable prototype). Include an In/Out table; every In row must cite an H#. Give numeric success and stop criteria. Do not equate a prototype with a production service.
- Each MS0–MS3 is a validation unit, not a feature bundle. Give each a hypothesis, numeric exit condition, and a no-go P#.
- Team plan: include role, FTE, accountable milestone(s), hiring priority, and decision authority. Include an inadequate-versus-sufficient example table. Define who makes Pivot decisions and how evidence is adjudicated.
- Technology plan: use a six-column table for layer, choice, rationale, alternative, monthly cost, and switching condition. Mark unknown costs explicitly as estimates/to-verify, not as known vendor pricing.
- Pivot guardrails: define a measurable threshold and corresponding P# for every no-go path. Separate a change of customer/problem/channel from a Persevere iteration.
- In a cycle log, record what was built, what was measured, raw observations/counts, dates or duration, deviations, and limitations. Unknown, simulated, and internal evidence must be labeled as such.
- `/lean-prd cycle` must update `09-cycle-log.md`, `10-decisions.md`, `11-retrospective.md`, and `00-overview.md` consistently. State Pivot or Persevere, cite the H#/M#/E#/MS#/P# chain, and explain what evidence would reverse the decision. If no real run exists, stop at an experiment protocol and request evidence.

## Validation and finish

Run `python scripts/validate_prd.py` after writing the chapters. Resolve every reported error. The validator checks the exact 12-file set, required headings, six-column stack table, numeric milestone gates, MVP hypothesis links, and cross-references. Do not claim validation succeeded unless the command was run. Report which claims remain unvalidated and the next experiment.

Read [the BML reference](references/bml-cycle.md) before shaping the plan.

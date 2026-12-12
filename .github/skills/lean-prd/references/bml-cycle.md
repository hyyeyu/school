# BML cycle reference

## The loop

Lean Startup's Build–Measure–Learn cycle treats product work as an experiment:

1. **Build** the smallest thing that can test a high-risk assumption. It may be a manual concierge or Wizard of Oz service; it need not be production software.
2. **Measure** observable behavior against thresholds chosen before the test. Prefer actions and outcomes over opinions alone. Record sample size, time window, and how the observation was collected.
3. **Learn** by comparing evidence with the threshold. Decide whether to persevere with a bounded iteration or pivot a product, customer, channel, or value hypothesis. Record disconfirming evidence as carefully as confirming evidence.

## Why planning runs backward

Execution learns in Build → Measure → Learn order. Planning should therefore start with the learning decision: **what must be learned, which measure would support that learning, and what smallest build can produce that measure?** This is Learn → Measure → Build planning, the reverse of execution. A feature list written before the learning question risks building work that produces no decision-quality evidence.

In the skill, this means: state hypotheses first, derive metrics, constrain the MVP, design the experiment, then assign people and technology to the test, schedule validation milestones, and define Pivot guardrails. Write the overview last so its summary reflects these choices.

## Evidence discipline

- Pre-register the hypothesis, threshold, audience, duration, and stop condition.
- Distinguish observed facts, participant quotes, interpretation, and assumptions.
- Never describe a plan, simulation, synthetic data, or one-person internal walkthrough as external customer validation.
- A Pivot/Persevere decision is provisional when the sample or test has limited power; specify what evidence would change it.
- If an experiment has not run, record `미실행` and leave the decision open. `/lean-prd cycle` must not manufacture results.

# agent-eval-lab

Reliability-first evaluation for AI agents. Pass@1 flatters agents;
production cares about **pass^k** — succeeding every time, at a known cost.

In 2026 everyone ships agents. Few measure them honestly. A single green
run proves almost nothing: the same agent on the same task can pass once
and fail twice. This lab runs repeated trials and reports the numbers
that matter, with confidence intervals instead of vibes.

## What it reports

- **Pass@1** with a 95% Wilson confidence interval
- **Pass^k** — share of tasks solved in *every* trial (reliability)
- **Cost per solved task**, not just cost per trial
- Mean time per trial

```python
from agent_eval_lab import Trial, evaluate

trials = [Trial("fix-login", True, cost_usd=0.42, seconds=95),
          Trial("fix-login", False, cost_usd=0.51, seconds=140),
          Trial("fix-login", True, cost_usd=0.39, seconds=88)]
print(evaluate(trials).to_markdown())
# Pass@1: 66.7% · Pass^3 (reliable): 0.0%
```

## Roadmap

- [ ] Trial runner: execute an agent command per task in a sandbox
- [ ] Task format (YAML) with deterministic verifiers — code grades state,
      LLM judges only what code cannot
- [ ] Compare two harnesses/models with paired statistics
- [ ] Failure mining: turn production corrections into regression tasks
- [ ] CI gate: fail the build when pass^k drops below a threshold

MIT licensed.

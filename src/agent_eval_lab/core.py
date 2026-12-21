"""Reliability-first evaluation for AI agents.

Pass@1 flatters agents. Production cares about pass^k: succeeding every
time, at a known cost. This library turns repeated trial results into
those numbers, with confidence intervals instead of vibes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


@dataclass
class Trial:
    task_id: str
    passed: bool
    cost_usd: float = 0.0
    seconds: float = 0.0
    tokens: int = 0


@dataclass
class Report:
    tasks: int
    trials: int
    pass_at_1: float
    pass_caret_k: float
    k: int
    mean_cost_usd: float
    cost_per_solved_task: float
    mean_seconds: float
    ci95: tuple[float, float]

    def to_markdown(self) -> str:
        return (
            "## Agent eval report\n\n"
            f"- Tasks: {self.tasks} · Trials: {self.trials}\n"
            f"- Pass@1: {self.pass_at_1:.1%} (95% CI {self.ci95[0]:.1%}–{self.ci95[1]:.1%})\n"
            f"- Pass^{self.k} (reliable): {self.pass_caret_k:.1%}\n"
            f"- Mean cost/trial: ${self.mean_cost_usd:.4f} · Cost/solved task: ${self.cost_per_solved_task:.4f}\n"
            f"- Mean time/trial: {self.mean_seconds:.1f}s\n"
        )


def _wilson_ci(passes: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    z = 1.96
    p = passes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))


def evaluate(trials: list[Trial]) -> Report:
    if not trials:
        raise ValueError("no trials")
    by_task: dict[str, list[Trial]] = {}
    for t in trials:
        by_task.setdefault(t.task_id, []).append(t)

    k = min(len(v) for v in by_task.values())
    reliable = sum(1 for v in by_task.values() if all(t.passed for t in v[:k]))
    passes = sum(1 for t in trials if t.passed)
    total_cost = sum(t.cost_usd for t in trials)
    solved_tasks = sum(1 for v in by_task.values() if any(t.passed for t in v))

    return Report(
        tasks=len(by_task),
        trials=len(trials),
        pass_at_1=passes / len(trials),
        pass_caret_k=reliable / len(by_task),
        k=k,
        mean_cost_usd=total_cost / len(trials),
        cost_per_solved_task=total_cost / solved_tasks if solved_tasks else math.inf,
        mean_seconds=sum(t.seconds for t in trials) / len(trials),
        ci95=_wilson_ci(passes, len(trials)),
    )

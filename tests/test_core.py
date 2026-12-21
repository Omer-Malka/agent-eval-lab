from agent_eval_lab import Trial, evaluate


def test_pass_caret_k_punishes_flakiness():
    trials = [Trial("a", True), Trial("a", True), Trial("a", False),
              Trial("b", True), Trial("b", True), Trial("b", True)]
    r = evaluate(trials)
    assert r.pass_at_1 == 5 / 6
    assert r.pass_caret_k == 0.5 and r.k == 3


def test_cost_per_solved_task():
    trials = [Trial("a", True, cost_usd=0.30), Trial("a", False, cost_usd=0.30)]
    r = evaluate(trials)
    assert abs(r.cost_per_solved_task - 0.60) < 1e-9


def test_ci_brackets_pass_rate():
    r = evaluate([Trial(str(i), i % 2 == 0) for i in range(100)])
    assert r.ci95[0] < r.pass_at_1 < r.ci95[1]


def test_markdown_report():
    r = evaluate([Trial("a", True, cost_usd=0.1, seconds=12)])
    assert "Pass^1" in r.to_markdown()

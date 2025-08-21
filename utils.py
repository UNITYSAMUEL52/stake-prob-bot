import math
from typing import Optional

def kelly_fraction(edge: float, odds: float) -> float:
    """
    Kelly fraction for a bet with decimal odds.
    edge: player's advantage (expected profit per 1 unit staked)
    odds: decimal odds (including stake). For even money, odds=2.0
    Returns fraction of bankroll to stake.
    """
    if odds <= 1.0:
        return 0.0
    b = odds - 1.0
    if b == 0:
        return 0.0
    return max(0.0, min(1.0, edge / b))

def prob_at_least_one_hit(p: float, n: int) -> float:
    return 1.0 - (1.0 - p)**n

def streak_probability(p: float, n: int, k: int) -> float:
    """
    Approx probability of at least one streak of k successes in n Bernoulli(p) trials.
    Uses a simple union bound approximation for UI responsiveness.
    """
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    if k <= 0:
        return 1.0
    starts = max(0, n - k + 1)
    return 1.0 - (1.0 - (p**k))**starts

def bankroll_risk_of_ruin(p: float, win_mult: float, loss_mult: float, bankroll: float, unit: float, trials: int) -> float:
    """
    Heuristic ruin risk approximation for UI purposes.
    """
    if unit <= 0 or bankroll <= 0 or trials <= 0:
        return 1.0 if bankroll <= 0 else 0.0
    ev = p*(win_mult-1.0)*unit - (1.0-p)*unit
    if ev <= 0:
        return min(1.0, 0.5 + 0.5*(1 - math.exp(-trials*unit/max(1e-9, bankroll))))
    return max(0.0, 0.3 * math.exp(-ev*trials / max(1e-9, bankroll)))

import math
from typing import Dict, Any
from scipy.stats import binom

def dice_over_under_prob(target_over: float) -> float:
    """
    For a simple 'over X%' style dice game:
    target_over is the threshold in percent for win chance (e.g., 49.5 => 0.495 win probability).
    """
    p = max(0.0, min(1.0, target_over / 100.0))
    return p

def crash_hit_probability(cashout_multiplier: float, house_edge: float = 0.01) -> float:
    """
    Simple crash model: P(hit at m) ~ (1 - house_edge) / m
    """
    m = max(1.0001, cashout_multiplier)
    return max(0.0, min(1.0, (1.0 - house_edge) / m))

def roulette_event_probability(kind: str) -> float:
    """
    Basic roulette approximations for a single-zero wheel.
    """
    probs = {
        "red": 18/37,
        "black": 18/37,
        "even": 18/37,
        "odd": 18/37,
        "dozen": 12/37,
        "single": 1/37,
    }
    return probs.get(kind, 0.0)

def plinko_row_probability(rows: int, left_bias: float = 0.5) -> Dict[int, float]:
    """
    Binomial model: probability of landing in a bucket = C(n,k) * p^k * (1-p)^(n-k).
    Returns a mapping {k: prob} for k in 0..rows.
    """
    rows = max(1, rows)
    probs = {}
    for k in range(rows+1):
        probs[k] = binom.pmf(k, rows, left_bias)
    return probs

def n_trials_at_least_k_success(p: float, n: int, k: int) -> float:
    return 1.0 - binom.cdf(k-1, n, p)

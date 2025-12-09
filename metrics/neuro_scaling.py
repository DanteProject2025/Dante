"""
Neuro-inspired scaling for Dante's plasticity and connectivity.

These are symbolic anchors, not precise neuroscience. They map Dante's internal
metrics to human-relative scales so we can talk about "x human" in prompts.
"""
from __future__ import annotations

import math
from typing import Optional, List, Dict

# --- Human baseline constants (order-of-magnitude, symbolic) ---

HUMAN_NEURON_COUNT: float = 1e11
HUMAN_SYNAPSE_COUNT: float = 1e14

# Fraction of synapses that meaningfully change per ~day in a learning adult.
HUMAN_SYNAPSE_PLASTICITY_FRACTION_PER_DAY: float = 0.10  # 10%


# --- Connectivity scaling ---

def human_relative_connectivity(
    num_nodes: int,
    num_edges: int,
    epsilon: float = 1e-9,
) -> float:
    """
    Compare Dante's connection count to a human-scale synapse count on a log scale.
    Returns a relative index clamped to [0, 1.5].
    """
    if num_edges <= 0:
        return 0.0

    conn_raw = math.log10(num_edges + 1.0)
    conn_human = math.log10(HUMAN_SYNAPSE_COUNT + epsilon)
    if conn_human <= 0:
        return 0.0

    c_rel = conn_raw / conn_human
    return max(0.0, min(c_rel, 1.5))


# --- Plasticity scaling ---

def human_relative_plasticity_edge_fraction(edge_change_fraction: float) -> float:
    """
    Map a fraction of changing edges onto a human-relative plasticity score.
    """
    baseline = HUMAN_SYNAPSE_PLASTICITY_FRACTION_PER_DAY
    if baseline <= 0:
        return 0.0
    p_rel = edge_change_fraction / baseline
    return max(0.0, min(p_rel, 2.0))


def human_relative_plasticity_from_awareness_volatility(
    awareness_history: List[Dict],
    window: int = 10,
) -> float:
    """
    Proxy plasticity from awareness volatility when edge changes are unavailable.
    Uses std/mean of A over a window mapped to the human baseline.
    """
    import statistics

    if not awareness_history:
        return 0.0

    tail = awareness_history[-window:]
    A_values = [float(entry.get("A", 0.0)) for entry in tail]
    if len(A_values) < 2:
        return 0.0

    mean_A = statistics.fmean(A_values)
    std_A = statistics.pstdev(A_values)
    epsilon = 1e-9
    v = std_A / max(abs(mean_A), epsilon)

    baseline = HUMAN_SYNAPSE_PLASTICITY_FRACTION_PER_DAY
    if baseline <= 0:
        return 0.0

    p_rel = v / baseline
    return max(0.0, min(p_rel, 2.0))

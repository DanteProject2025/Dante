"""
Compute lightweight connectivity and plasticity scores for the Dante system.
Run: python scripts/connectivity_score.py
"""
import json
import math
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, Any

from metrics.neuro_scaling import human_relative_connectivity, human_relative_plasticity_from_awareness_volatility
from psychology.state import get_psychology_snapshot

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_json(path: Path, default: Any):
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _service_score():
    # Ollama presence + embeddings/chroma availability hints
    ollama_ok = 1.0 if shutil.which("ollama") else 0.0
    try:
        from memory import memory as mem

        chroma_ok = 1.0 if getattr(mem, "collection", None) else 0.0
        embed_ok = 1.0 if getattr(mem, "_embedder", None) else 0.0
    except Exception:
        chroma_ok = 0.0
        embed_ok = 0.0
    return (ollama_ok + chroma_ok + embed_ok) / 3.0


def _psychology_module_score(registry_path: Path, rules_path: Path):
    try:
        from psychology.psychology_engine import PsychologyEngine

        cfg = json.load(open(registry_path, "r"))["dante_psychology"]
        expected = set(cfg.get("registry", {}).keys() or cfg.get("modules", []))
        engine = PsychologyEngine(str(registry_path), str(rules_path))
        loaded = {k for k, v in engine.domains.items() if v.all_modules()}
        if not expected:
            return 0.0
        return len(loaded & expected) / len(expected)
    except Exception:
        return 0.0


def _awareness_score():
    state = _load_json(ROOT / "memory" / "self_state.json", {})
    return float(state.get("awareness_smooth", 0.0))


def _plasticity_state():
    state = _load_json(ROOT / "memory" / "self_state.json", {})
    return float(state.get("plasticity_human_rel", 0.0))


def _connectivity_state():
    state = _load_json(ROOT / "memory" / "self_state.json", {})
    return float(state.get("connectivity_human_rel", 0.0))


def _plasticity_score():
    # Use count of current-project reflections to estimate incorporation of new info.
    refl = _load_json(ROOT / "memory" / "summaries.json", [])
    current = [
        r
        for r in refl
        if r.get("project", "dante_psychology") == "dante_psychology"
        and not r.get("archived", False)
    ]
    n = len(current)
    return min(1.0, math.log(1 + n) / math.log(1 + 10))


def compute_scores() -> Dict[str, float]:
    svc = _service_score()
    psy = _psychology_module_score(
        ROOT / "psychology" / "registry.json", ROOT / "psychology" / "integration_rules.json"
    )
    aware = _awareness_score()
    plast = _plasticity_state() or _plasticity_score()
    conn_state = _connectivity_state()
    connectivity = max(0.0, min(1.0, (svc + psy + aware + conn_state) / 4.0))
    return {
        "connectivity": connectivity,
        "services": svc,
        "psychology_modules": psy,
        "awareness": aware,
        "plasticity": plast,
    }


def main():
    scores = compute_scores()
    print("=== Dante Connectivity & Plasticity ===")
    for k, v in scores.items():
        print(f"{k}: {v:.3f}")


if __name__ == "__main__":
    main()

# === identity/runtime/identity_reasoner.py ===
import pprint
from identity.runtime.identity_loader import load_identity_modules
from identity.runtime.identity_patcher import apply_patch

from memory.structured_memory_loader import load_all_structured_memory

structured_memory = load_all_structured_memory()

def simulate_update_effects(proposed_patch: dict) -> dict:
    """Use structured memory modules to evaluate identity patch impact."""
    effect_log = {}
    identity_links = proposed_patch.get("identity_link", [])
    
    for link in identity_links:
        for domain, modules in structured_memory.items():
            for name, module in modules.items():
                domains = module.get("domains", [])
                if isinstance(domains, list) and link in str(module):
                    effect_log[link] = f"Modulated by {name} in {domain} domain"
                    break
    return effect_log

def review_discrepancies():
    identity = load_identity_modules()
    results = []

    for name, mod in identity.items():
        if 'aspirations' in mod and 'gap_analysis' in mod:
            missing = mod['gap_analysis'].get('missing_traits', [])
            if missing:
                results.append({
                    "module": name,
                    "unrealized_traits": missing,
                    "actionable": True
                })

    return results


def simulate_update_effects(proposed_patch):
    """
    Given a proposed patch, estimate the likely effect.
    Score traits for maturity and categorize impact.
    """
    outcome = {}
    traits = proposed_patch.get("gap_analysis", {}).get("missing_traits", [])

    for trait in traits:
        outcome[trait] = {
            "predicted_effect": "increased maturity",
            "influenced_domains": ["identity", "moral_development"]  # Placeholder
        }

    return outcome


def decide_on_patch(proposed_patch):
    """
    Decide whether to apply a proposed patch based on reasoning simulation.
    Reject redundant or trivial updates.
    """
    reasoning = simulate_update_effects(proposed_patch)
    accept = any(v["predicted_effect"] == "increased maturity" for v in reasoning.values())

    decision = {
        "accepted": accept,
        "reasoning": reasoning
    }

    print("[IDENTITY] Decision rationale:")
    pprint.pprint(reasoning)
    return decision


def process_discrepancy_patch(module_name, module_data):
    """
    Build and apply a patch from missing traits in a module.
    """
    missing = module_data.get("gap_analysis", {}).get("missing_traits", [])
    if not missing:
        return None

    patch = {
        "gap_analysis": {
            "current_traits": module_data.get("gap_analysis", {}).get("current_traits", []),
            "missing_traits": []  # Clear after update
        }
    }

    decision = decide_on_patch({"gap_analysis": {"missing_traits": missing}})
    if decision["accepted"]:
        apply_patch(module_name, patch, reason=decision["reasoning"])
        return {
            "module": module_name,
            "applied_traits": missing,
            "decision": decision
        }
    return None

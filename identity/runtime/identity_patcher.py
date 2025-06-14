# === identity/runtime/identity_patcher.py ===
import json
import os
from datetime import datetime

from identity.runtime.identity_loader import IDENTITY_DIR

PATCH_LOG = os.path.join(IDENTITY_DIR, "patch_log.json")


def apply_patch(module_name, patch_dict, reason=None):
    path = os.path.join(IDENTITY_DIR, module_name + ".json")
    print(f"[DEBUG] Looking for: {path}")  # ✅ Now safe, path is defined

    if not os.path.exists(path):
        raise FileNotFoundError(f"Module {module_name} not found at {path}")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise RuntimeError(f"Failed to load module {module_name}: {e}")

    for key, value in patch_dict.items():
        data[key] = value

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        raise RuntimeError(f"Failed to write updated module {module_name}: {e}")

    log_patch(module_name, patch_dict, reason)
    print(f"[SUCCESS] Patch applied to {module_name}.")


def log_patch(module, changes, reason=None):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "module": module,
        "changes": changes,
        "reason": reason or "unspecified",
    }

    if os.path.exists(PATCH_LOG):
        with open(PATCH_LOG, "r", encoding="utf-8") as f:
            log = json.load(f)
    else:
        log = []

    log.append(entry)
    with open(PATCH_LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)

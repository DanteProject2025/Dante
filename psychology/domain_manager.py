import glob
import json
import os
from pathlib import Path

from .development_module import DevelopmentModule
# domain-specific subclasses
from .learning_module import LearningModule
from .memory_module import MemoryModule
from .module import Module


class DomainManager:
    def __init__(self, domain_name: str, pattern: str):
        self.domain = domain_name
        self.pattern = pattern
        self.modules = {}
        self._load_modules()

    def _load_modules(self):
        # Support multiple path patterns for flexibility
        patterns = set()
        orig = self.pattern
        patterns.update(
            {
                orig,
                orig.replace("/", os.sep),
                os.path.normpath(orig),
                orig.replace(f"dante{os.sep}", "").replace("dante/", ""),
            }
        )
        # Also normalize the no-dante variant
        no_dante = orig.replace(f"dante{os.sep}", "").replace("dante/", "")
        patterns.update(
            {
                no_dante,
                no_dante.replace("/", os.sep),
                os.path.normpath(no_dante),
            }
        )

        # Map domains to specific Module subclasses
        from .development_module import DevelopmentModule
        from .encoding_module import EncodingModule
        from .learning_module import LearningModule
        from .memory_module import MemoryModule
        from .memory_strategies_module import MemoryStrategiesModule
        from .memory_types_module import MemoryTypesModule
        from .retrieval_module import RetrievalModule
        from .working_memory_module import WorkingMemoryModule

        # Primary mapping by domain
        if self.domain == "learning":
            default_cls = LearningModule
        elif self.domain == "development":
            default_cls = DevelopmentModule
        elif self.domain == "memory":
            # choose subclass by JSON filename for memory subdomains
            mem_map = {
                "encoding": EncodingModule,
                "working_memory": WorkingMemoryModule,
                "memory_strategies": MemoryStrategiesModule,
                "memory_types": MemoryTypesModule,
                "retrieval": RetrievalModule,
            }
            # default fallback
            default_cls = MemoryModule
        else:
            default_cls = Module

        for pat in patterns:
            for path in glob.glob(pat):
                try:
                    cfg = json.load(open(path, "r"))
                    name = Path(path).stem
                    # select subclass: for memory domain, possibly specialized
                    if self.domain == "memory":
                        module_cls = mem_map.get(name, default_cls)
                    else:
                        module_cls = default_cls
                    # Instantiate the appropriate subclass
                    self.modules[name] = module_cls(cfg)
                except Exception:
                    continue
            for path in glob.glob(pat):
                try:
                    cfg = json.load(open(path, "r"))
                    name = Path(path).stem
                    # Instantiate the appropriate subclass
                    self.modules[name] = module_cls(cfg)
                except Exception:
                    continue

    def get_module(self, name: str) -> Module:
        return self.modules.get(name)

    def all_modules(self):
        return list(self.modules.values())

    def all_modules(self):
        return list(self.modules.values())

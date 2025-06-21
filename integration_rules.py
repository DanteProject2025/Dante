   # === integration_rules.py ===
   """
   Module for managing integration rules.
   """

   import json
   import os
   from typing import Dict, List, Any

   class IntegrationRulesManager:
       def __init__(self, path: str):
           self._path = path

       def load(self) -> Dict[str, Any]:
           if not os.path.exists(self._path):
               return {"rules": []}
           with open(self._path, "r", encoding="utf-8") as f:
               return json.load(f)

   class IntegrationRule:
       @property
       def _action(self) -> Dict[str, Any]:
           raise NotImplementedError("Subclasses must implement this property.")

   class SpecificIntegrationRule(IntegrationRule):
       def __init__(self, rule_dict: Dict[str, Any]):
           self._rule_dict = rule_dict

       @property
       def _action(self) -> Dict[str, Any]:
           action_dict = self._rule_dict.get("action")
           return {k: v for k, v in action_dict.items() if k != "update_identity_component"}

   class IdentityManager:
       def apply_integration_rule(self, rule: IntegrationRule):
           rule.apply_to_identity(self._identity)

       # Example implementation:
       # from identity.identity import load_identity, save_identity
       # _identity = load_identity()
       # ...

   def apply_specific_integration_rules_to_identity(identity: Any, rules: List[SpecificIntegrationRule]) -> None:
       for rule in rules:
           IdentityManager().apply_integration_rule(rule)

   # === main.py ===
   from integration_rules import IntegrationRulesManager, SpecificIntegrationRule

   def load_specific_integration_rules(path: str) -> List[SpecificIntegrationRule]:
       manager = IntegrationRulesManager(path)
       rules = [SpecificIntegrationRule(rule) for rule in manager.load()["rules"]]
       return rules
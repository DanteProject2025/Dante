   class Rule:
       def __init__(self, condition, action):
           self.condition = condition
           self.action = action

   RULES = [Rule(condition, action) for rule in rules_list]

   def check_rule(rule):
       return rule.action if rule.condition else None

   def apply_rules(input_data):
       for rule in RULES:
           if check_rule(rule):
               return rule.action
       return "No matching rule found"
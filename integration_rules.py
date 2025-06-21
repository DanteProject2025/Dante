def check_rule(condition, action):
    return action if condition else None

def apply_rules(input_data):
    for rule in RULES:
        if check_rule(rule['condition'], input_data):
            return rule['action']
    return "No matching rule found"

In this refactored code, we have separated the condition checking and action application into separate functions. This makes the code more readable as each function serves a single purpose. Additionally, if new rules need to be added in the future, it will be easier to maintain since the logic for evaluating conditions and applying actions is separated.
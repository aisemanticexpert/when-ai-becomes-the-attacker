# An agent proposes an action; trusted policy checks it.
allowed = {('agent17', 'task42', 'read', 'Account42')}

def decide(agent, task, action, resource):
    return 'PERMIT' if (agent, task, action, resource) in allowed else 'DENY'

for account in ('Account42', 'Account99'):
    print(account, decide('agent17', 'task42', 'read', account))
assert decide('agent17', 'task42', 'read', 'Account42') == 'PERMIT'
assert decide('agent17', 'task42', 'read', 'Account99') == 'DENY'

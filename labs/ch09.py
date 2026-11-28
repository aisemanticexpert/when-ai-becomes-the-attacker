# A model of a network policy, not a real firewall.
allow = {('agent', 'gateway', 'tcp', 443),
         ('gateway', 'database', 'tcp', 5432)}

def decision(source, destination, protocol, port):
    return 'allow' if (source, destination, protocol, port) in allow else 'deny'

cases = [('agent','gateway','tcp',443),
         ('agent','database','tcp',5432),
         ('agent','internet','tcp',443)]
for flow in cases:
    print(flow, decision(*flow))
assert [decision(*c) for c in cases] == ['allow','deny','deny']

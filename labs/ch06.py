# A synthetic flow record, not a packet capture.
flow = {'src_ip':'192.0.2.10', 'dst_ip':'192.0.2.70',
        'protocol':'TCP', 'dst_port':443, 'decision':'deny'}
print('L3:', flow['src_ip'], '->', flow['dst_ip'])
print('L4:', flow['protocol'], flow['dst_port'])
print('Policy:', flow['decision'])
assert flow['decision'] == 'deny'
# No application payload or user identity can be inferred here.

from ipaddress import ip_address, ip_network
# Documentation-only topology: no connections are opened.
zones = {'app': ip_network('192.0.2.0/26'),
         'data': ip_network('192.0.2.64/26')}

def zone(address):
    return next((name for name, network in zones.items()
                 if ip_address(address) in network), 'unknown')

for address in ('192.0.2.10', '192.0.2.70', '198.51.100.2'):
    print(address, zone(address))
assert zone('192.0.2.70') == 'data'

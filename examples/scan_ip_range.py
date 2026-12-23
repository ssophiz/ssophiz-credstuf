#!/usr/bin/env python3
"""Generate IP ranges from Docker networks"""

import subprocess
import ipaddress

def get_docker_networks():
    """Get all Docker network subnets"""
    result = subprocess.run(
        ['docker', 'network', 'ls', '--format', '{{.Name}}\t{{.ID}}'],
        capture_output=True, text=True
    )
    
    networks = []
    for line in result.stdout.strip().split('\n'):
        if not line:
            continue
        parts = line.split('\t')
        if len(parts) >= 2:
            name, net_id = parts[0], parts[1]
            
            # Get network details
            inspect = subprocess.run(
                ['docker', 'network', 'inspect', net_id],
                capture_output=True, text=True
            )
            
            try:
                import json
                data = json.loads(inspect.stdout)
                for net in data:
                    if 'IPAM' in net and 'Config' in net['IPAM']:
                        for config in net['IPAM']['Config']:
                            if 'Subnet' in config:
                                networks.append({
                                    'name': name,
                                    'subnet': config['Subnet'],
                                    'gateway': config.get('Gateway', '')
                                })
            except:
                pass
    
    return networks

def generate_ips_from_subnet(subnet):
    """Generate IPs from subnet (excluding network and broadcast)"""
    network = ipaddress.ip_network(subnet, strict=False)
    ips = []
    for i, ip in enumerate(network):
        # Skip network and broadcast addresses
        if i == 0 or i == len(list(network)) - 1:
            continue
        ips.append(str(ip))
    return ips

if __name__ == '__main__':
    networks = get_docker_networks()
    
    print("# Docker Network IP Ranges")
    print(f"# Found {len(networks)} networks")
    print()
    
    all_ips = []
    for net in networks:
        print(f"Network: {net['name']}")
        print(f"Subnet: {net['subnet']}")
        ips = generate_ips_from_subnet(net['subnet'])
        all_ips.extend(ips)
        print(f"IPs: {len(ips)}")
        print()
    
    # Save all IPs
    with open('ip_range_targets.txt', 'w') as f:
        for ip in all_ips:
            f.write(ip + '\n')
    
    print(f"Total IPs: {len(all_ips)}")
    print(f"Saved to ip_range_targets.txt")

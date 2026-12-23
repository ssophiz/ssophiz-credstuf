#!/bin/bash
# Auto-generate Docker targets from running containers

echo "# Docker container targets - Generated $(date)" > docker_targets.txt
echo "# Format: IP_ADDRESS" >> docker_targets.txt

# Get container IPs
docker ps -a --format "{{.Names}}\t{{.ID}}" | while read name id; do
    ip=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$id" 2>/dev/null)
    if [ -n "$ip" ] && [ "$ip" != "<no value>" ]; then
        echo "$ip" >> docker_targets.txt
        echo "Found: $name -> $ip"
    fi
done

echo ""
echo "Targets saved to docker_targets.txt"
wc -l docker_targets.txt

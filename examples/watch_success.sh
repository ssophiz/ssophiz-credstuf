#!/bin/bash
# Watch for SUCCESS_*.txt files and trigger alerts

COORD_DIR="${1:-/tmp/stuffer_coord}"

echo "Watching for success files in $COORD_DIR..."
mkdir -p "$COORD_DIR"

while true; do
    for f in "$COORD_DIR"/SUCCESS_*.txt; do
        if [ -f "$f" ]; then
            # Check if file is recent (last 10 seconds)
            if [ $(($(date +%s) - $(stat -f %m "$f" 2>/dev/null || stat -c %Y "$f" 2>/dev/null))) -lt 10 ]; then
                echo "========================================"
                echo "NEW SUCCESS: $(basename "$f")"
                echo "========================================"
                tail -1 "$f"
                echo ""
                
                # Trigger alert (customize as needed)
                # curl -X POST "https://hooks.slack.com/services/XXX" -d "Success: $(basename "$f")"
                # echo "Success alert" | mail -s "Credential Stuffer Success" admin@example.com
                
                # Mark as processed
                mv "$f" "${f}.processed"
            fi
        fi
    done
    sleep 5
done

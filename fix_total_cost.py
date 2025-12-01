#!/usr/bin/env python3
"""Script pour remplacer total_cost par total_amount dans test_phase2_endpoints.py"""

import re

file_path = "/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/backend/tests/test_phase2_endpoints.py"

with open(file_path, 'r') as f:
    content = f.read()

# Remplacer total_cost= par total_amount=
content = content.replace('total_cost=', 'total_amount=')

# Remplacer aussi dans les assertions
content = content.replace('["total_cost"]', '["total_amount"]')

with open(file_path, 'w') as f:
    f.write(content)

print("✅ Toutes les occurrences de 'total_cost' ont été remplacées par 'total_amount'")

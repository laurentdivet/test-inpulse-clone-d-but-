#!/usr/bin/env python3
"""Script pour corriger reference/notes → source/comment dans StockMovement"""

import re

files_to_fix = [
    "/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/backend/api/internal/routers/inventory_management.py",
    "/Users/lolo/code/laurentdivet/dotfiles/nouveauprojet/site/test_inpulse_clone/backend/api/internal/routers/purchases_workflow.py"
]

for file_path in files_to_fix:
    print(f"\n📝 Traitement de {file_path.split('/')[-1]}...")
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Compter les occurrences avant
    ref_count = content.count('reference=')
    notes_count = content.count('notes=')
    
    # Remplacer dans les créations de StockMovement
    content = re.sub(r'\breference\s*=', 'source=', content)
    content = re.sub(r'\bnotes\s*=', 'comment=', content)
    
    with open(file_path, 'w') as f:
        f.write(content)
    
    print(f"   ✅ {ref_count} 'reference=' → 'source='")
    print(f"   ✅ {notes_count} 'notes=' → 'comment='")

print("\n✅ Toutes les corrections ont été appliquées!")

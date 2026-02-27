import json
from collections import defaultdict
from datetime import datetime

# Load the data
with open('all_data.json', 'r') as f:
    data = json.load(f)

# Group by model
models = defaultdict(list)
for item in data:
    models[item['model']].append(item)

# Create markdown content
md_content = f"""# Contenu de la Base de Données - WeWa Platform

**Date d'export:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}  
**Total des enregistrements:** {len(data)}

---

## Table des Matières

"""

# Generate table of contents
for model in sorted(models.keys()):
    model_name = model.replace('.', '_')
    count = len(models[model])
    md_content += f"- [{model}](#{model_name}) ({count} enregistrements)\n"

md_content += "\n---\n\n"

# Generate detailed sections for each model
for model in sorted(models.keys()):
    items = models[model]
    model_name = model.replace('.', '_')
    
    md_content += f"## {model}\n\n"
    md_content += f"**Nombre d'enregistrements:** {len(items)}\n\n"
    
    # Get all field names from first item
    if items:
        fields = list(items[0].get('fields', {}).keys())
        
        # Create table header
        if fields:
            md_content += "| ID | " + " | ".join(fields) + " |\n"
            md_content += "|" + "---|" * (len(fields) + 1) + "\n"
            
            # Add rows
            for item in items[:50]:  # Limit to first 50 items per model
                pk = item.get('pk', 'N/A')
                row_data = [str(pk)]
                for field in fields:
                    value = item.get('fields', {}).get(field, 'N/A')
                    # Truncate long values
                    if isinstance(value, str) and len(value) > 50:
                        value = value[:47] + "..."
                    elif value is None:
                        value = "null"
                    row_data.append(str(value))
                md_content += "| " + " | ".join(row_data) + " |\n"
            
            if len(items) > 50:
                md_content += f"\n*... et {len(items) - 50} autres enregistrements*\n"
        
    md_content += "\n---\n\n"

# Write to file
with open('../database_export.md', 'w', encoding='utf-8') as f:
    f.write(md_content)

print("✓ Fichier database_export.md créé avec succès!")
print(f"✓ {len(models)} modèles exportés")
print(f"✓ {len(data)} enregistrements au total")

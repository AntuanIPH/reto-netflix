"""
Convierte keys.json (credenciales de Firebase) al formato que necesita
pegarse dentro de .streamlit/secrets.toml, bajo el encabezado [firebase].

Uso:
    python json_to_secrets.py
"""
import json

with open("keys.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("\n[firebase]")
for key, value in data.items():
    # json.dumps re-escapa correctamente saltos de línea (\n dentro de
    # private_key) y comillas, de forma 100% compatible con TOML.
    print(f"{key} = {json.dumps(value)}")
print()
"""Patch wraps.py to accept plaintext passwords"""
import re

filepath = "/app/api/controllers/console/wraps.py"

with open(filepath, "r") as f:
    content = f.read()

# Replace the decrypt_field function to try base64 first, then fallback to plaintext
old = '''    encoded_value = payload[field_name]
    decoded_value = FieldEncryption.decrypt_field(encoded_value)
    if decoded_value is None:'''

new = '''    encoded_value = payload[field_name]
    # Try base64 decode first, fallback to plaintext
    try:
        decoded_value = __import__('base64').b64decode(encoded_value).decode('utf-8')
    except Exception:
        decoded_value = encoded_value
    if decoded_value is None:'''

if old in content:
    content = content.replace(old, new)
    with open(filepath, "w") as f:
        f.write(content)
    print("Patched OK")
else:
    print("Pattern not found, checking current state...")
    # Find the relevant lines
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'decoded_value = FieldEncryption.decrypt_field' in line:
            print(f"Line {i+1}: {line}")

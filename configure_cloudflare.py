#!/usr/bin/env python3
"""Configure Cloudflare Pages domain for ai-digest.costafamily.ai"""
import requests, os, re

def get_cf_token():
    config_path = os.path.expandvars(r"C:\Users\SERVER\.wrangler\config\default.toml")
    with open(config_path, 'r') as f:
        content = f.read()
    match = re.search(r'oauth_token = "([^"]+)"', content)
    return match.group(1) if match else None

cf_token = get_cf_token()
account_id = "8ec63a92b3427dd90b9562b9f6c81af2"

headers = {"Authorization": f"Bearer {cf_token}", "Content-Type": "application/json"}

# 1. Get all zones to find costafamily.ai
print("=== Checking DNS zones ===")
resp = requests.get("https://api.cloudflare.com/client/v4/zones", headers=headers)
zones = resp.json()
zone_id = None
for z in zones.get('result', []):
    print(f"  Zone: {z['name']} (id: {z['id'][:10]}...)")
    if z['name'] == 'costafamily.ai':
        zone_id = z['id']
        print(f"  ✅ Encontrado!")

if not zone_id:
    print("\n❌ costafamily.ai não encontrado nas zonas Cloudflare")
    print("Domain pode estar em outra conta ou não configurado")
else:
    # 2. Check DNS records for costafamily.ai
    print(f"\n=== DNS records for costafamily.ai ===")
    resp = requests.get(f"https://api.cloudflare.com/client/v4/zones/{zone_id}/dns_records", headers=headers)
    for r in resp.json().get('result', []):
        print(f"  {r['type']:5s} {r['name']:40s} -> {r['content']}")

# 3. Check Pages project domains (using cf token)
print(f"\n=== Pages domains ===")
resp = requests.get(f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects/ai-digest/domains", headers=headers)
if resp.json().get('success'):
    for d in resp.json().get('result', []):
        print(f"  {d['name']} - status: {d['status']}")
else:
    print(f"  Error: {resp.json()}")
#!/usr/bin/env python3
"""Fix Cloudflare API calls and configure costafamily.ai domain."""
import requests, json, os, re

def get_cf_tokens():
    config_path = os.path.expandvars(r"C:\Users\SERVER\.wrangler\config\default.toml")
    with open(config_path, 'r') as f:
        content = f.read()
    oauth_token = re.search(r'oauth_token = "([^"]+)"', content)
    refresh_token = re.search(r'refresh_token = "([^"]+)"', content)
    return {
        'oauth_token': oauth_token.group(1) if oauth_token else None,
        'refresh_token': refresh_token.group(1) if refresh_token else None,
    }

tokens = get_cf_tokens()
cf_token = tokens['oauth_token']
headers = {"Authorization": f"Bearer {cf_token}", "Content-Type": "application/json"}

# 1. Get account info first (to find correct account ID)
print("=== Getting account info ===")
resp = requests.get("https://api.cloudflare.com/client/v4/accounts", headers=headers)
accounts = resp.json()
print(f"Accounts API: {resp.status_code} - success: {accounts.get('success')}")
if accounts.get('result'):
    for a in accounts['result']:
        print(f"  Account: {a.get('name')} (id: {a.get('id')})")
        print(f"    Enrichment: {a.get('enrichment')}")

# Try with the account from the token
account_id = "8ec63a92b3427dd90b9562b9f6c81af2"

# 2. List zones (global endpoint)
print("\n=== Listing zones (global) ===")
resp = requests.get("https://api.cloudflare.com/client/v4/zones", headers=headers, params={"per_page": 100})
zones = resp.json()
print(f"Zones: {resp.status_code} - success: {zones.get('success')}")
if not zones.get('success'):
    print(f"  Errors: {zones.get('errors')}")
else:
    for z in zones.get('result', []):
        print(f"  Zone: {z['name']} (id: {z['id'][:10]}..., status: {z['status']})")
        if z['name'] == 'costafamily.ai':
            zone_id = z['id']
            print(f"  ✅ FOUND!")

# 3. Check Pages project domains
print("\n=== Pages project domains ===")
resp = requests.get(f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects/ai-digest", headers=headers)
proj = resp.json()
print(f"Project API: {resp.status_code}")
if proj.get('success'):
    result = proj.get('result', {})
    domains = result if isinstance(result, list) else [result]
    for d in domains:
        if isinstance(d, dict):
            name = d.get('name', d.get('domain_name', 'N/A'))
            status = d.get('status', 'N/A')
            print(f"  {name} - status: {status}")
            print(f"    verification: {d.get('verification_data', {}).get('status', 'N/A')}")
            print(f"    Validation: {d.get('validation_data', {}).get('status', 'N/A')}")
            if 'validation_data' in d and d['validation_data'].get('status') == 'pending_confirmation':
                val = d['validation_data']
                print(f"    Method: {val.get('method')}")
                if 'hostnames' in val:
                    print(f"    Hostname needed: {val.get('hostnames')}")
                if 'port' in val:
                    print(f"    Port needed: {val.get('port')}")
elif proj.get('errors'):
    for e in proj['errors']:
        print(f"  Error {e.get('code')}: {e.get('message')}")

# 4. If we found zone_id, add costafamily.ai as Pages domain
if 'zone_id' in dir() if 'zone_id' in locals() else False:
    print(f"\n=== Adding costafamily.ai as Pages domain ===")
    resp = requests.post(
        f"https://api.cloudflare.com/client/v4/accounts/{account_id}/pages/projects/ai-digest/domains",
        headers=headers,
        json={"name": "costafamily.ai"}
    )
    result = resp.json()
    print(f"Add domain: {resp.status_code} - success: {result.get('success')}")
    if result.get('result'):
        d = result['result']
        print(f"  Domain: {d['name']}")
        print(f"  Status: {d['status']}")
        print(f"  Verification: {d.get('verification_data', {}).get('status')}")
        print(f"  Validation method: {d.get('validation_data', {}).get('method')}")
        if d.get('validation_data', {}).get('hostnames'):
            print(f"  ⚠️  DNS TXT needed at: {d['validation_data']['hostnames']}")
    elif result.get('errors'):
        for e in result['errors']:
            print(f"  Error: {e}")

# Save all responses for debugging
with open(r"C:\hermes-ai\digest-site\cf_api_responses.json", "w") as f:
    json.dump({"accounts": accounts.get('result', []), "zones": zones.get('result', []), "project": proj}, f, indent=2, default=str)
print("\n=== Responses saved to cf_api_responses.json ===")

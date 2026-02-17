import msal
from datetime import datetime
import time
import jwt

client_id = "your-client-id"  # UPDATE THIS!
client_secret = "your-client-secret"  # UPDATE THIS!
tenant_id = "your-tenant-id"  # UPDATE THIS!

def get_token_info():
    """Get token with fresh MSAL instance"""
    app = msal.ConfidentialClientApplication(
        client_id,
        authority=f"https://login.microsoftonline.com/{tenant_id}",
        client_credential=client_secret,
        token_cache=None
    )
    
    result = app.acquire_token_for_client(
        scopes=["https://graph.microsoft.com/.default"]
    )
    
    return result

print("="*70)
print("🚀 SUPER QUICK TEST - Just 3 Minutes!")
print("="*70)
print("\nApproach: Test immediately, wait 3 min, test again")
print("Even if cache is longer, we'll see the pattern!")
print("="*70)

print("\n[TEST 1] Get initial token:")
result1 = get_token_info()

if 'access_token' in result1:
    decoded = jwt.decode(result1['access_token'], options={"verify_signature": False})
    exp_time = datetime.fromtimestamp(decoded.get('exp'))
    iat_time = datetime.fromtimestamp(decoded.get('iat'))
    print(f"✓ Token acquired")
    print(f"  Issued:  {iat_time.strftime('%H:%M:%S')}")
    print(f"  Expires: {exp_time.strftime('%H:%M:%S')}")
else:
    print(f"✗ Failed: {result1.get('error')}")
    exit(1)

print("\n" + "="*70)
print("[STEP 2] DELETE SECRET NOW")
print("="*70)
input("Press ENTER after deleting...")

print("\n[TEST 2] Immediate test (0 seconds after deletion):")
result2 = get_token_info()
if 'access_token' in result2:
    print(f"  ✓ Still works")
else:
    print(f"  ✗ Failed: {result2.get('error')}")
    print("  (Unexpected - should work immediately due to cache)")

print("\n[TEST 3] Waiting 3 minutes...")
for i in range(180, 0, -10):
    print(f"  ⏱️  {i // 60}:{i % 60:02d} remaining...", end='\r')
    time.sleep(10)

print("\n\n[TEST 4] Testing after 3 minutes:")
result3 = get_token_info()

if 'access_token' in result3:
    print(f"  ✓ Still works")
    print("\n⚠️  Cache duration is LONGER than 3 minutes")
    print("     (Microsoft docs say 57 min for standard tokens)")
else:
    print(f"  ✗ Failed!")
    print(f"     Error: {result3.get('error')}")
    print(f"     Description: {result3.get('error_description')[:100]}")
    print("\n✅ Secret deletion took effect within 3 minutes!")

print("\n" + "="*70)
print("KEY INSIGHT:")
print("="*70)
print("If still works: Cache is longer than 3 min (likely ~57 min)")
print("If fails: Deletion propagated faster than expected")
print("="*70)
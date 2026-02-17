# Azure Entra ID Secret Revocation Testing

A practical cybersecurity exercise demonstrating real-world credential revocation behavior in Azure Entra ID (formerly Azure Active Directory).

## Overview

This repository contains Python scripts to test and measure the actual propagation delay when deleting client secrets in Azure Entra ID. Through systematic testing, we discovered that **secret deletion takes approximately 3 minutes to fully propagate**, not the commonly assumed instant revocation.

## Key Finding

**Azure AD credential revocation is NOT instant.** Deleted client secrets continue to work for approximately **3 minutes** due to server-side caching in Azure's authentication infrastructure.

### Security Implications

- **Incident Response:** Compromised credentials remain valid for ~3 minutes after deletion
- **Zero Trust:** Cannot rely on instant credential revocation
- **Compliance:** Organizations must account for this window in security procedures
- **Credential Rotation:** Plan for overlap during zero-downtime rotations

## Test Methodology

1. Acquire an access token using valid client credentials
2. Delete the client secret in Azure Portal
3. Immediately attempt to acquire a new token → ✅ **Still works** (cached)
4. Wait 3 minutes and retry → ❌ **Fails** with `invalid_client` error

## Prerequisites

- Python 3.7+
- Azure Entra ID tenant
- App registration with client secret
- Required Python packages:
  ```bash
  pip install msal pyjwt requests
  ```

## Setup

### 1. Create App Registration in Azure Portal

- Navigate to: Azure Portal → Entra ID → App registrations
- Create new registration
- Note the `Application (client) ID` and `Directory (tenant) ID`
- Create a client secret under "Certificates & secrets"

### 2. Configure API Permissions

For the scripts to work, grant the following permissions:

**For `use_token.py`:**
- `Organization.Read.All` (Application permission)
- `User.Read.All` (Application permission)

**Steps:**
1. Go to: API permissions → Add a permission
2. Select: Microsoft Graph → Application permissions
3. Search and add the permissions above
4. Click: "Grant admin consent" (required for app-only permissions)

### 3. Update Script Credentials

Replace placeholders in each Python file:

```python
client_id = "your-client-id-here"      # Application (client) ID
client_secret = "your-client-secret-here"  # Secret value
tenant_id = "your-tenant-id-here"      # Directory (tenant) ID
```

## Repository Files

### Core Scripts

#### `aquire_token.py` - Basic Token Acquisition
Simple script demonstrating how to acquire an OAuth 2.0 access token using client credentials flow.

**Purpose:**
- Learn basic MSAL authentication
- Understand token structure
- Verify credentials are working

**Usage:**
```bash
python3 aquire_token.py
```

**Output:**
```
Success! Token acquired.
Token type: Bearer
Expires in: 3599 seconds
Access token (first 50 chars): eyJ0eXAiOiJKV1QiLCJub25jZSI6IjRoQU15...
```

---

#### `stale_session.py` - Secret Revocation Test
**⭐ Main research script** - Tests the actual propagation delay of secret deletion.

**Purpose:**
- Measure credential revocation timing
- Understand Azure's caching behavior
- Demonstrate security implications

**Usage:**
```bash
python3 stale_session.py
```

**Test Flow:**
1. Acquires initial token (validates credentials work)
2. Pauses and prompts you to delete the secret in Azure Portal
3. Tests immediately after deletion → Should still work (cached)
4. Waits 3 minutes
5. Tests again → Should fail (cache expired, secret deleted)

**Sample Output:**
```
[TEST 1] Get initial token:
✓ Token acquired
  Issued:  19:21:14
  Expires: 20:26:14

[STEP 2] DELETE SECRET NOW
Press ENTER after deleting...

[TEST 2] Immediate test (0 seconds after deletion):
  ✓ Still works

[TEST 3] Waiting 3 minutes...
  ⏱️  0:00 remaining...

[TEST 4] Testing after 3 minutes:
  ✗ Failed!
     Error: invalid_client
     Description: AADSTS7000215: Invalid client secret provided
✅ Secret deletion took effect within 3 minutes!
```

---

#### `use_token.py` - API Usage Demonstration
Shows how to use an acquired token to call Microsoft Graph API.

**Purpose:**
- Demonstrate token usage with real API calls
- Query organization information
- List users in the tenant

**Features:**
- Fetches organization details
- Two modes:
  - **Mode 1:** List all users (requires `User.Read.All`)
  - **Mode 2:** Get single user (demonstrates permission differences)

**Usage:**
```bash
python3 use_token.py
```

**Sample Output:**
```
✅ Token acquired successfully!

📊 Organization Information:
   Display Name: Contoso Corporation
   Tenant ID: 724b8f33-b149-4387-94a9-4e30c0c8b65d
   Verified Domains: 3

📧 Choose mode:
1. All users (needs User.Read.All App permission)
2. Single user (User.Read App - will likely fail, demo purpose)
Enter 1 or 2: 1

📊 All Users:
   Total: 42
   1. John Doe (john@contoso.com)
      Job: Software Engineer
   2. Jane Smith (jane@contoso.com)
      Job: Product Manager
   ... more
```

---

## Technical Details

### Authentication Flow
- Uses **OAuth 2.0 Client Credentials Flow**
- Direct app-to-app authentication (no user context)
- No refresh tokens involved (only access tokens)
- Tokens valid for ~60 minutes by default

### Caching Behavior
- Azure caches authentication decisions **server-side**
- Cache invalidation occurs **~3 minutes** after secret deletion
- Each MSAL instance maintains its own **in-memory token cache**
- Fresh MSAL instances force new authentication requests

### Why Not Instant?
- **Performance optimization:** Azure caches to reduce authentication overhead
- **Distributed systems:** Propagation across global infrastructure takes time
- **Consistency model:** Azure prioritizes availability over immediate consistency

### Token Structure (JWT)
Access tokens are JSON Web Tokens containing:
- **Header:** Algorithm and token type
- **Payload:** Claims (user/app info, permissions, expiration)
- **Signature:** Cryptographic verification

Decode with:
```python
import jwt
decoded = jwt.decode(token, options={"verify_signature": False})
print(decoded)
```

## Comparison with Documentation

Microsoft documentation states tokens are "cached until 3 minutes before expiration." This refers to **token refresh timing**, not **credential revocation timing**. Our testing reveals the actual revocation propagation window is the critical ~3-minute period.

**Documentation says:** Cache until 3 min before token expiry (57 min for 60-min token)  
**Reality shows:** Secret deletion propagates in ~3 minutes regardless of token age

## Real-World Applications

### Incident Response Playbook
```
1. Detect credential compromise
2. Delete secret in Azure Portal immediately
3. ⚠️ Assume 3-minute window of continued access
4. Monitor logs for suspicious activity during window
5. Block IP addresses if needed
6. Verify new authentication attempts fail after 3 min
7. Generate and securely store new secret
8. Update applications with new credentials
9. Document incident and timeline
```

### Secure Credential Rotation
```
1. Create new secret (Secret B) in Azure Portal
2. Update applications to use Secret B
3. Verify all services work with new secret
4. Delete old secret (Secret A)
5. ⚠️ Wait 3+ minutes for propagation
6. Monitor logs to confirm no errors
7. Verify old secret is invalid with test script
8. Document rotation in security log
```

### Zero-Downtime Deployment
```
1. Always maintain 2 active secrets during deployment
2. Deploy new version with Secret B
3. Verify deployment success
4. Delete Secret A only after 100% traffic on new version
5. Wait propagation period before final verification
```

## Security Best Practices

### ⚠️ Never Commit Secrets to Git

**Before pushing code:**
```bash
# Check for secrets
grep -r "client_secret\s*=\s*\"[^y]" .
git diff

# Use .gitignore
echo "*.env" >> .gitignore
echo ".env.local" >> .gitignore
echo "secrets.py" >> .gitignore
```

### Use Environment Variables (Recommended)

**Install python-dotenv:**
```bash
pip install python-dotenv
```

**Create `.env` file (DO NOT commit):**
```bash
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-secret
AZURE_TENANT_ID=your-tenant-id
```

**Update scripts:**
```python
import os
from dotenv import load_dotenv

load_dotenv()

client_id = os.getenv('AZURE_CLIENT_ID')
client_secret = os.getenv('AZURE_CLIENT_SECRET')
tenant_id = os.getenv('AZURE_TENANT_ID')
```

### Rotate Exposed Credentials

If you accidentally expose secrets:
1. ✅ Delete them in Azure Portal **immediately**
2. ✅ Create new secrets
3. ✅ Update local configuration
4. ✅ Clean Git history if committed
5. ✅ Document the incident

## Troubleshooting

### Common Errors

**AADSTS7000215: Invalid client secret provided**
- Secret was deleted or expired
- Wrong secret copied (check for extra spaces)
- Using secret ID instead of secret value

**AADSTS700016: Application not found**
- Wrong tenant ID
- App registration deleted
- Wrong client ID

**Insufficient privileges to complete the operation**
- API permissions not granted
- Admin consent not provided
- Using delegated permissions instead of application permissions

**401 Unauthorized when calling Graph API**
- Token expired (tokens live ~60 minutes)
- Wrong scope requested
- Permissions not granted to the app

### Debug Tips

**View token details:**
```python
import jwt
decoded = jwt.decode(token, options={"verify_signature": False})
print("Issued at:", decoded.get('iat'))
print("Expires:", decoded.get('exp'))
print("Roles:", decoded.get('roles'))
```

**Test with curl:**
```bash
curl -X GET \
  "https://graph.microsoft.com/v1.0/organization" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

## Contributing

This research was conducted as a hands-on cybersecurity learning exercise. Contributions welcome:

- Additional test cases for other cloud platforms (AWS, GCP)
- Performance benchmarks with different Azure regions
- Automated testing frameworks
- Documentation improvements

**How to contribute:**
1. Fork the repository
2. Create a feature branch
3. Test your changes
4. Submit a pull request with clear description

## Research Credits

**Primary Research:** anup.bangalore@gmx.de  
**Testing Date:** February 2026  
**Azure Entra ID Version:** Current production as of Feb 2026

## License

MIT License - Free for educational and security research purposes.

## Further Reading

### Official Documentation
- [Microsoft Entra ID Documentation](https://learn.microsoft.com/en-us/entra/identity/)
- [OAuth 2.0 Client Credentials Flow](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-client-creds-grant-flow)
- [Microsoft Graph API Reference](https://learn.microsoft.com/en-us/graph/api/overview)
- [Azure API Management Credentials](https://learn.microsoft.com/en-us/azure/api-management/credentials-overview#security-considerations)

### Security Resources
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [Azure Security Best Practices](https://learn.microsoft.com/en-us/azure/security/fundamentals/best-practices-and-patterns)
- [NIST Digital Identity Guidelines](https://pages.nist.gov/800-63-3/)

### Related Research
- Token lifetime and caching behaviors across cloud providers
- Credential revocation timing in distributed systems
- Security implications of eventual consistency

## Changelog

**v1.0.0** (February 2026)
- Initial release
- Core test scripts (acquire, test, use)
- Documentation of 3-minute revocation window
- Real-world security implications

---

## Disclaimer

This research is for **educational and security research purposes only**. Always:
- Follow your organization's security policies
- Use test tenants for experimentation
- Practice responsible disclosure
- Respect Azure's terms of service
- Never test on production systems without authorization

**⚠️ Security Notice:** All credentials in this repository are placeholders. Never commit real secrets to version control. Rotate any credentials that may have been exposed during testing.

# Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up Azure App Registration

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to: **Entra ID** → **App registrations** → **New registration**
3. Name: `Secret-Revocation-Test` (or any name)
4. Click: **Register**

## Step 3: Get Your Credentials

After registration, note these values:

- **Application (client) ID** - Copy this
- **Directory (tenant) ID** - Copy this

Then:
1. Go to: **Certificates & secrets**
2. Click: **New client secret**
3. Description: `Test secret`
4. Expires: `6 months` (or your preference)
5. Click: **Add**
6. **Copy the secret VALUE immediately** (you can't see it again!)

## Step 4: Grant API Permissions

1. Go to: **API permissions**
2. Click: **Add a permission**
3. Select: **Microsoft Graph** → **Application permissions**
4. Search and add:
   - `Organization.Read.All`
   - `User.Read.All`
5. Click: **Grant admin consent for [Your Org]**
6. Confirm the green checkmarks appear

## Step 5: Configure Scripts

Edit each Python file and replace:
```python
client_id = "your-client-id"
client_secret = "your-client-secret"
tenant_id = "your-tenant-id"
```

## Step 6: Test!

```bash
# Test basic authentication
python3 aquire_token.py

# Use the token to call Graph API
python3 use_token.py

# Run the secret revocation test (takes 3 minutes)
python3 stale_session.py
```

## Troubleshooting

**"Invalid client secret provided"**
- Check you copied the secret VALUE, not the secret ID
- Ensure no extra spaces when pasting

**"Insufficient privileges"**
- Grant API permissions and admin consent
- Wait 2-3 minutes for propagation

## Security Reminders

- 🔒 Never commit real secrets to Git
- 🔒 Delete test secrets after experiments
- 🔒 Rotate any exposed credentials immediately

Happy testing! 🚀

import msal

# Define your credentials
# Your credentials copied from azure entra application registration

client_id = "your-client-id"  # UPDATE THIS!
client_secret = "your-client-secret"  # UPDATE THIS!
tenant_id = "your-tenant-id"  # UPDATE THIS!

# Construct the authority URL
# This tells MSAL which Azure AD tenant to authenticate against
authority = f"https://login.microsoftonline.com/{tenant_id}"

# Initialize the confidential client application
# This creates an MSAL client that can authenticate using client credentials
app = msal.ConfidentialClientApplication(
    client_id,
    authority=authority,
    client_credential=client_secret
)

# Acquire a token for the Microsoft Graph API
# The ".default" scope means "use all the permissions granted to this app"
result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])

# Check if we successfully got a token
if "access_token" in result:
    print("Success! Token acquired.")
    print(f"Token type:{result.get('token_type')}")
    print(f"Expires in:{result.get('expires_in')} seconds")
    print(f"Access token (first 50 chars):{result['access_token'][:50]}...")
else:
    print(f"Error:{result.get('error')}")
    print(f"Error description:{result.get('error_description')}")
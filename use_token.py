import msal
import requests

# Your credentials copied from azure entra application registration

client_id = "your-client-id"  # UPDATE THIS!
client_secret = "your-client-secret"  # UPDATE THIS!
tenant_id = "your-tenant-id"  # UPDATE THIS!


# Get the token
authority = f"https://login.microsoftonline.com/{tenant_id}"
app = msal.ConfidentialClientApplication(
    client_id,
    authority=authority,
    client_credential=client_secret
)
result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])

if "access_token" in result:
    token = result['access_token']
    print("✅ Token acquired successfully!\n")

    # Now USE the token to call Microsoft Graph API
    # Let's get information about the organization
    headers = {
        "Authorization": f"Bearer{token}",  # This is how we include the token!
        "Content-Type": "application/json"
    }

    # Call Microsoft Graph API to get organization info
    response = requests.get(
        "https://graph.microsoft.com/v1.0/organization",
        headers=headers
    )

    if response.status_code == 200:
        org_data = response.json()
        print("📊 Organization Information:")
        print(f"   Display Name:{org_data['value'][0].get('displayName', 'N/A')}")
        print(f"   Tenant ID:{org_data['value'][0].get('id', 'N/A')}")
        print(f"   Verified Domains:{len(org_data['value'][0].get('verifiedDomains', []))}")
    else:
        print(f"❌ API call failed:{response.status_code}")
        print(f"   Error:{response.text}")  


    # ... (keep token, headers, organization unchanged)

    print("\n🔧 Choose mode:")
    print("1. All users (needs User.Read.All App permission)")
    print("2. Single user (User.Read App - will likely fail, demo purpose)")
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        # ALL USERS (User.Read.All)
        all_users = []
        url = "https://graph.microsoft.com/v1.0/users?$select=displayName,userPrincipalName,mail,userType,jobTitle,mobilePhone,officeLocation,preferredLanguage,surname"
        while url:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data = response.json()
                all_users.extend(data.get('value', []))
                url = data.get('@odata.nextLink')
            else:
                print(f"❌ All Users failed: {response.status_code}")
                print(f"   Error: {response.text}")
                break
        if all_users:
            print("📊 All Users:")
            print(f"   Total: {len(all_users)}")
            for i, user in enumerate(all_users[:5], 1):
                print(f"   {i}. {user.get('displayName', 'N/A')} ({user.get('userPrincipalName', 'N/A')})")
                print(f"      Job: {user.get('jobTitle', 'N/A')}")
            if len(all_users) > 5: print("   ... more")
        else:
            print("   No users.")
    elif choice == "2":
        # SINGLE USER DEMO (User.Read App - expects failure)
        user_id = input("Enter user ID (or press Enter for example): ").strip()
        if not user_id:
            user_id = "724b8f33-b149-4387-94a9-4e30c0c8b65d"  # Fallback
        response = requests.get(
            f"https://graph.microsoft.com/v1.0/users/{user_id}?$select=displayName,userPrincipalName,mail,jobTitle",
            headers=headers
        )
        if response.status_code == 200:
            user = response.json()
            print("📊 Single User:")
            print(f"   Name: {user.get('displayName', 'N/A')}")
            print(f"   UPN: {user.get('userPrincipalName', 'N/A')}")
            print(f"   Mail: {user.get('mail', 'N/A')}")
        else:
            print(f"❌ Single User failed ({response.status_code}):")
            print(f"   Error: {response.text}")
            print("   💡 User.Read unavailable for app-only (no user context)!")
    else:
        print("Invalid choice.")


else:
    print(f"❌ Failed to acquire token:{result.get('error_description')}")
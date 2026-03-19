# Search Campaign Platform Setup Guide

This guide provides step-by-step instructions for connecting your search advertising platform and configuring API access.

---

## Platform: Google Ads

### Prerequisites

- Active Google Ads account with billing enabled
- Google Cloud Project with Ads API enabled
- Administrator or Standard access level

### Step 1: Create Google Cloud Project

1. Navigate to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a Project" → "New Project"
3. Enter project name: `search-campaign-automation`
4. Click "Create"

### Step 2: Enable Google Ads API

1. In Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Google Ads API"
3. Click "Enable"

### Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Configure consent screen:
   - User Type: Internal (for personal use) or External (for production)
   - App name: `Search Campaign Automation`
   - Scopes: Add `https://www.googleapis.com/auth/adwords`
4. Application type: **Desktop app**
5. Name: `campaign-automation-client`
6. Click "Create"
7. **Download JSON** and save as `google-ads-credentials.json`

### Step 4: Get Developer Token

1. Log into Google Ads at [ads.google.com](https://ads.google.com)
2. Navigate to: Tools & Settings → Setup → API Center
3. Click "Apply for access" (if first time)
4. Once approved, copy your **Developer Token**

### Step 5: Find Customer ID

1. In Google Ads, your Customer ID is at the top right (10-digit number)
2. Format without dashes: `1234567890`

### Step 6: Generate Refresh Token

Run the authentication script:

```bash
python authenticate.py
```

This will:
1. Open browser for Google login
2. Request permission for API access
3. Generate a refresh token
4. Save credentials to `google-ads.yaml`

---

## Configuration File Format

Create `google-ads.yaml` in your project root:

```yaml
# Google Ads API Configuration
developer_token: "YOUR_DEVELOPER_TOKEN"
client_id: "YOUR_CLIENT_ID.apps.googleusercontent.com"
client_secret: "YOUR_CLIENT_SECRET"
refresh_token: "YOUR_REFRESH_TOKEN"
login_customer_id: "1234567890"  # Your Customer ID (no dashes)
```

---

## Alternative Platform: Microsoft Ads (Bing)

### Prerequisites

- Microsoft Advertising account
- Azure AD application

### Step 1: Register Application

1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to Azure Active Directory → App registrations
3. Click "New registration"
4. Name: `Search Campaign Automation`
5. Supported account types: Multitenant
6. Redirect URI: `https://login.microsoftonline.com/common/oauth2/nativeclient`

### Step 2: Get Credentials

1. Copy **Application (client) ID**
2. Go to "Certificates & secrets" → "New client secret"
3. Copy the secret value (save immediately—won't show again)

### Step 3: Enable API Access

1. Go to [Microsoft Advertising Developer Portal](https://developers.ads.microsoft.com)
2. Request API access
3. Note your **Developer Token**

### Configuration File: `microsoft-ads.yaml`

```yaml
# Microsoft Ads Configuration
client_id: "YOUR_APP_CLIENT_ID"
client_secret: "YOUR_CLIENT_SECRET"
developer_token: "YOUR_DEV_TOKEN"
customer_id: "YOUR_ACCOUNT_ID"
tenant_id: "common"
```

---

## Security Best Practices

### Never Commit Credentials

Add to `.gitignore`:

```
google-ads-credentials.json
google-ads.yaml
microsoft-ads.yaml
*.env
.env.*
```

### Use Environment Variables (Production)

For production deployments, prefer environment variables:

```bash
export GOOGLE_ADS_DEVELOPER_TOKEN="xyz"
export GOOGLE_ADS_CLIENT_ID="..."
export GOOGLE_ADS_CLIENT_SECRET="..."
export GOOGLE_ADS_REFRESH_TOKEN="..."
export GOOGLE_ADS_LOGIN_CUSTOMER_ID="1234567890"
```

Script will auto-detect environment variables if config file is missing.

---

## Testing Connection

Run the connection test script:

```bash
python test_connection.py
```

Expected output:

```
✓ Authentication successful
✓ API access confirmed
✓ Customer account accessible
✓ Ready to create campaigns
```

---

## Troubleshooting

### "Invalid developer token"
- Verify token from API Center in Google Ads
- Check for extra spaces/linebreaks when copying

### "Customer not found"
- Use 10-digit Customer ID without dashes
- Ensure you have access to the account

### "Insufficient permissions"
- Check user role in Google Ads (need Standard or Admin)
- Verify OAuth scope includes `adwords` scope

### "Refresh token expired"
- Re-run `authenticate.py` to generate new token

---

## Next Steps

1. Verify connection using `test_connection.py`
2. Configure campaign settings in `campaign-config.yaml`
3. Run dry-run validation: `python create_campaign.py --dry-run`
4. Execute campaign creation: `python create_campaign.py`

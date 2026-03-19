# Search Campaign Automation Toolkit

Complete technical setup package for creating and managing search advertising campaigns via API.

**Platform Support:** Google Ads (primary), Microsoft Ads (Bing) - documentation included

---

## 📦 What's Included

1. **Platform Setup Guide** (`PLATFORM_SETUP.md`)  
   Step-by-step instructions for API access, OAuth configuration, and credential management

2. **Campaign Configuration Template** (`campaign-config.yaml`)  
   Comprehensive YAML template with all campaign settings: targeting, keywords, ads, bidding, extensions

3. **Automation Script** (`create_campaign.py`)  
   Production-ready Python script to create campaigns from config with dry-run validation

4. **Validation Checklist** (`VALIDATION_CHECKLIST.md`)  
   Pre-launch checklist covering platform setup, config review, tracking, compliance, and post-launch monitoring

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Platform Access

Follow `PLATFORM_SETUP.md` to:
- Create Google Cloud project
- Enable Google Ads API
- Generate OAuth credentials
- Get developer token
- Generate refresh token

Result: `google-ads.yaml` file with credentials

### 3. Customize Campaign Config

Edit `campaign-config.yaml`:
- Campaign name and budget
- Keywords and ad groups
- Ad creative (headlines & descriptions)
- Geographic and language targeting
- Bidding strategy

### 4. Validate Configuration

```bash
python create_campaign.py --dry-run
```

This checks:
- Config syntax and structure
- Character limits for ads
- Required fields
- Budget thresholds

### 5. Create Campaign

```bash
python create_campaign.py
```

Creates:
- Campaign with specified budget
- Ad groups with CPC bids
- Keywords (positive and negative)
- Responsive search ads
- Geographic and language targeting

Campaign starts in **PAUSED** status for review before activation.

---

## 📋 File Structure

```
search-campaign-setup/
├── README.md                      # This file
├── PLATFORM_SETUP.md             # API setup instructions
├── VALIDATION_CHECKLIST.md       # Pre-launch checklist
├── campaign-config.yaml          # Campaign configuration template
├── create_campaign.py            # Automation script
├── requirements.txt              # Python dependencies
├── google-ads.yaml.template      # Credentials template (DO NOT commit actual file)
└── .gitignore                    # Exclude credentials from version control
```

---

## ⚙️ Configuration Reference

### Campaign Config (`campaign-config.yaml`)

Key sections:

- **campaign**: Name, budget, dates, status
- **ad_groups**: Groupings with CPC bids and keywords
- **ads**: Responsive search ads with headlines/descriptions
- **targeting**: Geographic, language, demographic, device
- **bidding**: Strategy (Manual CPC, Target CPA, Maximize Conversions)
- **conversions**: Tracking and optimization goals
- **extensions**: Sitelinks, callouts, structured snippets

### Credentials (`google-ads.yaml`)

```yaml
developer_token: "YOUR_DEVELOPER_TOKEN"
client_id: "YOUR_CLIENT_ID.apps.googleusercontent.com"
client_secret: "YOUR_CLIENT_SECRET"
refresh_token: "YOUR_REFRESH_TOKEN"
login_customer_id: "1234567890"  # No dashes
```

---

## 🔐 Security Best Practices

1. **Never commit credentials to Git**  
   Add `google-ads.yaml` and `*.env` to `.gitignore`

2. **Use environment variables in production**  
   Script auto-detects env vars if config file is missing

3. **Rotate tokens regularly**  
   Regenerate refresh tokens every 90 days

4. **Limit OAuth scope**  
   Request minimum required permissions

5. **Store in password manager**  
   Use 1Password, LastPass, or similar for team access

---

## 🧪 Testing

### Dry Run (Recommended First Step)

```bash
python create_campaign.py --dry-run
```

Validates configuration without API calls:
- Checks all required fields
- Validates character limits
- Verifies structure
- Reports warnings

### Test Connection

```bash
# Create test_connection.py (see PLATFORM_SETUP.md)
python test_connection.py
```

Verifies:
- API credentials valid
- Customer account accessible
- OAuth tokens fresh

---

## 📊 Campaign Structure

### Recommended Hierarchy

```
Campaign: "Product Launch Q2 2024"
├── Budget: $50/day
├── Ad Group: "Product Core Terms"
│   ├── Keywords: 10-15 (exact, phrase, broad)
│   ├── Negative Keywords: 5-10
│   ├── CPC Bid: $2.50
│   └── Ads: 3 responsive search ads
└── Ad Group: "Brand Terms"
    ├── Keywords: 5-8
    ├── CPC Bid: $1.50
    └── Ads: 2 responsive search ads
```

### Ad Group Best Practices

- **10-20 keywords per ad group** (tight theme)
- **3+ ads per ad group** (for testing)
- **Mix match types** (exact for control, phrase for reach, broad for discovery)
- **Add negative keywords** (filter irrelevant searches)
- **Set realistic bids** (based on industry benchmarks)

---

## 📈 Performance Benchmarks

### Typical Search Campaign Metrics

| Metric | Good | Average | Needs Work |
|--------|------|---------|------------|
| CTR | >3% | 1-3% | <1% |
| Quality Score | 7-10 | 5-6 | 1-4 |
| Conversion Rate | >5% | 2-5% | <2% |
| CPC | Below target | At target | Above target |

*Benchmarks vary by industry*

---

## 🛠️ Troubleshooting

### "Invalid developer token"

- Verify token from Google Ads API Center
- Check for copy/paste errors (no extra spaces)
- Ensure token is approved (not in test mode)

### "Customer not found"

- Use 10-digit Customer ID without dashes
- Verify you have access to the account
- Check `login_customer_id` in `google-ads.yaml`

### "Insufficient permissions"

- User must have Standard or Admin access in Google Ads
- Verify OAuth scope includes `adwords` permission
- Re-run authentication flow if needed

### "Budget too low"

- Minimum budget: $1/day (1,000,000 micros)
- Recommended: $20+ for meaningful data
- Budget should support expected click volume

### Campaign created but no impressions

- Check campaign status (must be ENABLED)
- Verify bids are competitive for your keywords
- Expand targeting if too narrow
- Review quality score (low QS = limited delivery)

---

## 🔄 Updates & Modifications

### To Update Campaign Budget

Edit `campaign-config.yaml`:
```yaml
budget:
  amount_micros: 75000000  # $75/day
```

Re-run script (will update existing campaign if name matches).

### To Add Keywords

Edit `campaign-config.yaml` under `ad_groups`:
```yaml
keywords:
  - text: "new keyword phrase"
    match_type: "PHRASE"
```

### To Test New Ads

Add ads to `campaign-config.yaml`:
```yaml
responsive_search_ads:
  - ad_group: "Product Core Terms"
    headlines:
      - "New Test Headline"
      ...
```

---

## 📚 Additional Resources

### Google Ads Resources

- [Google Ads API Documentation](https://developers.google.com/google-ads/api/docs/start)
- [Best Practices Guide](https://support.google.com/google-ads/answer/6167118)
- [Keyword Planner](https://ads.google.com/home/tools/keyword-planner/)
- [Policy Center](https://support.google.com/adspolicy)

### Learning Materials

- [Google Skillshop](https://skillshop.withgoogle.com/) - Free certification courses
- [PPC University](https://www.wordstream.com/ppc-university) - Comprehensive guides
- [Search Engine Land](https://searchengineland.com/) - Industry news

---

## 🤝 Support

### For Technical Issues

1. Check `PLATFORM_SETUP.md` for configuration steps
2. Review `VALIDATION_CHECKLIST.md` for common issues
3. Run dry-run to validate config: `python create_campaign.py --dry-run`
4. Check Google Ads API [error reference](https://developers.google.com/google-ads/api/docs/best-practices/error-codes)

### For Campaign Strategy

1. Review industry benchmarks for your vertical
2. Use Google Keyword Planner for keyword research
3. A/B test ad variations
4. Monitor search term reports for optimization opportunities

---

## 📝 License

This toolkit is provided as-is for search advertising automation.

**Note:** Google Ads API usage is subject to [Google Ads API Terms](https://developers.google.com/google-ads/api/terms).

---

## 🎯 Next Steps

1. ✓ Complete `VALIDATION_CHECKLIST.md`
2. ✓ Run `python create_campaign.py --dry-run`
3. ✓ Review output for warnings
4. ✓ Execute `python create_campaign.py`
5. ✓ Review campaign in Google Ads UI
6. ✓ Activate campaign (change status to ENABLED)
7. ✓ Monitor daily for first week
8. ✓ Optimize based on performance data

---

**Built for scalable search campaign automation** 🚀

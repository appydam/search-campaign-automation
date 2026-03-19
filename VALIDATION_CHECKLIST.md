# Pre-Launch Validation Checklist

Complete this checklist before activating your search campaign.

---

## ✓ Platform Setup

- [ ] Google Ads account created and billing enabled
- [ ] Google Cloud project configured
- [ ] Google Ads API enabled
- [ ] OAuth credentials created and downloaded
- [ ] Developer token obtained and approved
- [ ] Customer ID identified
- [ ] Refresh token generated
- [ ] `google-ads.yaml` file created and populated
- [ ] Connection test passed (`python test_connection.py`)

---

## ✓ Configuration Review

### Campaign Basics

- [ ] Campaign name is descriptive and follows naming convention
- [ ] Budget amount is appropriate for goals
- [ ] Start/end dates are correct (or null for open-ended)
- [ ] Campaign status is set to `PAUSED` for review before launch

### Ad Groups & Keywords

- [ ] At least 1 ad group created
- [ ] Ad groups have descriptive names
- [ ] Each ad group has 5-20 relevant keywords
- [ ] Mix of exact, phrase, and broad match keywords
- [ ] Negative keywords added to filter irrelevant searches
- [ ] CPC bids are set for each ad group
- [ ] Bids align with budget and expected traffic

### Ad Creative

- [ ] At least 3 responsive search ads per ad group
- [ ] Each ad has 3-15 headlines (recommended: 8-10)
- [ ] Each ad has 2-4 descriptions (recommended: 3-4)
- [ ] All headlines are ≤30 characters
- [ ] All descriptions are ≤90 characters
- [ ] Headlines include keywords for relevance
- [ ] Clear call-to-action in descriptions
- [ ] Path elements (path1/path2) are relevant
- [ ] Final URLs are correct and working
- [ ] Landing pages are mobile-friendly
- [ ] Landing page content matches ad copy

### Targeting

- [ ] Geographic locations specified (countries/regions/cities)
- [ ] Language targeting matches target audience
- [ ] Device bid modifiers set if needed
- [ ] Demographic targeting configured (if applicable)
- [ ] No unintended audience exclusions

### Bidding & Budget

- [ ] Bidding strategy selected (Manual CPC / Target CPA / Maximize Conversions)
- [ ] Enhanced CPC enabled if using Manual CPC
- [ ] Target CPA set if using automated bidding
- [ ] Daily budget is realistic for bid levels and expected clicks
- [ ] Budget delivery method chosen (Standard recommended)

### Conversion Tracking

- [ ] Conversion tracking installed on website
- [ ] Conversion actions created in Google Ads
- [ ] Test conversions fired successfully
- [ ] Primary conversion goal identified
- [ ] Conversion value set (if applicable)

---

## ✓ Dry Run Testing

- [ ] Dry run executed successfully: `python create_campaign.py --dry-run`
- [ ] No configuration warnings
- [ ] All ad groups mapped correctly
- [ ] Keyword counts validated
- [ ] Ad character limits verified

---

## ✓ API Permissions

- [ ] User has Admin or Standard access to Google Ads account
- [ ] OAuth scope includes `https://www.googleapis.com/auth/adwords`
- [ ] API quota is sufficient for campaign creation
- [ ] Rate limits understood (10 requests/second for standard access)

---

## ✓ Landing Page Readiness

- [ ] Landing page loads in <3 seconds
- [ ] Page is mobile-responsive
- [ ] Clear value proposition above the fold
- [ ] Strong call-to-action button/form
- [ ] Contact/checkout process tested
- [ ] Analytics/tracking installed (Google Analytics, Facebook Pixel, etc.)
- [ ] Privacy policy and terms linked
- [ ] SSL certificate active (HTTPS)

---

## ✓ Tracking & Measurement

- [ ] UTM parameters configured (optional)
- [ ] Google Analytics linked to Google Ads
- [ ] Conversion tracking verified
- [ ] Phone call tracking enabled (if using call extensions)
- [ ] ROI/ROAS goals defined

---

## ✓ Ad Extensions

- [ ] Sitelinks added (recommended: 4-6)
- [ ] Callouts added (recommended: 4-6)
- [ ] Structured snippets configured
- [ ] Call extension added (if applicable)
- [ ] Location extension added (if applicable)
- [ ] Extensions have relevant URLs and descriptions

---

## ✓ Compliance & Policy

- [ ] Ad copy complies with Google Ads policies
- [ ] No prohibited content (gambling, adult, misleading claims, etc.)
- [ ] Trademark usage cleared (if applicable)
- [ ] Landing page meets quality standards
- [ ] Business verification completed (if required)

---

## ✓ Budget & Billing

- [ ] Credit card on file and valid
- [ ] Billing threshold understood
- [ ] Budget alerts configured
- [ ] Spending limits set (if needed)

---

## ✓ Post-Launch Plan

- [ ] Daily monitoring scheduled for first week
- [ ] Performance benchmarks defined (CTR, CPC, conversion rate)
- [ ] Bid adjustment plan ready
- [ ] A/B testing plan for ad variations
- [ ] Weekly review meeting scheduled
- [ ] Escalation process defined for budget overruns

---

## ✓ Documentation

- [ ] Campaign naming convention documented
- [ ] Access credentials stored securely (password manager)
- [ ] Campaign objectives documented
- [ ] Key stakeholders informed
- [ ] Reporting cadence defined

---

## Launch Approval

**Approved by:** ________________  
**Date:** ________________  
**Campaign ID:** ________________  

**Initial Status:** PAUSED (for manual review in UI)  
**Activation Date:** ________________  

---

## Post-Launch Monitoring (First 7 Days)

### Day 1
- [ ] Campaign activated in Google Ads UI
- [ ] Impressions generating
- [ ] Clicks recording
- [ ] No disapproved ads
- [ ] Budget pacing on track

### Day 3
- [ ] CTR above 1% (search campaigns)
- [ ] Conversion tracking firing
- [ ] Cost per click within expected range
- [ ] Quality Score visible (check after 24 hours)
- [ ] No policy violations

### Day 7
- [ ] At least 1 conversion recorded (if expected)
- [ ] CPA within target range
- [ ] Search term report reviewed
- [ ] Negative keywords added as needed
- [ ] Bid adjustments made
- [ ] Performance reported to stakeholders

---

## Troubleshooting Reference

### Common Issues

**No impressions:**
- Check campaign status (should be ENABLED)
- Verify bids are competitive
- Expand targeting or keywords
- Check budget is not exhausted

**High impressions, low clicks:**
- Improve ad copy relevance
- Add more specific keywords
- Increase ad strength (add more headlines/descriptions)

**High CPC:**
- Lower bids or adjust bidding strategy
- Improve quality score (landing page, ad relevance, expected CTR)
- Add negative keywords to reduce irrelevant clicks

**No conversions:**
- Verify conversion tracking is working
- Check landing page conversion rate
- Review keyword intent (informational vs. transactional)
- Adjust targeting to higher-intent users

---

## Next Steps After Validation

1. Run dry-run one final time
2. Execute campaign creation: `python create_campaign.py`
3. Review campaign in Google Ads UI
4. Manually activate campaign (change status from PAUSED to ENABLED)
5. Begin daily monitoring
6. Adjust bids and budgets based on performance

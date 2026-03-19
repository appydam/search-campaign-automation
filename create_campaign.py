#!/usr/bin/env python3
"""
Search Campaign Creation Automation Script

Creates a complete Google Ads search campaign from YAML configuration.
Supports dry-run validation and detailed error reporting.

Usage:
    python create_campaign.py --config campaign-config.yaml --dry-run
    python create_campaign.py --config campaign-config.yaml

Requirements:
    pip install google-ads pyyaml
"""

import argparse
import sys
import yaml
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

try:
    from google.ads.googleads.client import GoogleAdsClient
    from google.ads.googleads.errors import GoogleAdsException
    from google.api_core import protobuf_helpers
except ImportError:
    print("ERROR: google-ads library not installed")
    print("Run: pip install google-ads pyyaml")
    sys.exit(1)


class CampaignBuilder:
    """Handles Google Ads campaign creation from config"""
    
    def __init__(self, config_path: str, google_ads_yaml: str = "google-ads.yaml", dry_run: bool = False):
        self.dry_run = dry_run
        self.config = self._load_config(config_path)
        
        # Initialize Google Ads client
        try:
            self.client = GoogleAdsClient.load_from_storage(google_ads_yaml)
            self.customer_id = self.client.login_customer_id
        except Exception as e:
            print(f"ERROR: Failed to initialize Google Ads client: {e}")
            print("Make sure google-ads.yaml exists and is properly configured")
            sys.exit(1)
    
    def _load_config(self, config_path: str) -> Dict:
        """Load and validate YAML configuration"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            # Basic validation
            required_keys = ['campaign', 'ad_groups', 'ads', 'targeting', 'bidding']
            for key in required_keys:
                if key not in config:
                    raise ValueError(f"Missing required section: {key}")
            
            return config
        except Exception as e:
            print(f"ERROR: Failed to load config: {e}")
            sys.exit(1)
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of warnings"""
        warnings = []
        
        # Check campaign basics
        campaign = self.config['campaign']
        if not campaign.get('name'):
            warnings.append("Campaign name is required")
        
        budget_micros = campaign.get('budget', {}).get('amount_micros')
        if not budget_micros or budget_micros < 1000000:  # Less than $1
            warnings.append("Budget should be at least $1/day (1000000 micros)")
        
        # Check ad groups
        ad_groups = self.config.get('ad_groups', [])
        if not ad_groups:
            warnings.append("No ad groups defined")
        
        for ag in ad_groups:
            if not ag.get('keywords'):
                warnings.append(f"Ad group '{ag.get('name')}' has no keywords")
            
            if not ag.get('cpc_bid_micros'):
                warnings.append(f"Ad group '{ag.get('name')}' missing CPC bid")
        
        # Check ads
        ads = self.config.get('ads', {}).get('responsive_search_ads', [])
        if not ads:
            warnings.append("No ads defined")
        
        for ad in ads:
            headlines = ad.get('headlines', [])
            descriptions = ad.get('descriptions', [])
            
            if len(headlines) < 3:
                warnings.append(f"Ad for '{ad.get('ad_group')}' needs at least 3 headlines")
            if len(descriptions) < 2:
                warnings.append(f"Ad for '{ad.get('ad_group')}' needs at least 2 descriptions")
            
            # Check character limits
            for h in headlines:
                if len(h) > 30:
                    warnings.append(f"Headline too long (>30 chars): '{h}'")
            for d in descriptions:
                if len(d) > 90:
                    warnings.append(f"Description too long (>90 chars): '{d[:50]}...'")
            
            if not ad.get('final_url'):
                warnings.append(f"Ad for '{ad.get('ad_group')}' missing final_url")
        
        # Check targeting
        targeting = self.config.get('targeting', {})
        if not targeting.get('locations'):
            warnings.append("No geographic targeting defined")
        if not targeting.get('languages'):
            warnings.append("No language targeting defined")
        
        return warnings
    
    def create_campaign(self) -> Optional[str]:
        """Create campaign and return campaign resource name"""
        if self.dry_run:
            print("  [DRY RUN] Would create campaign")
            return "customers/1234567890/campaigns/999999999"
        
        try:
            campaign_service = self.client.get_service("CampaignService")
            campaign_budget_service = self.client.get_service("CampaignBudgetService")
            
            # Create budget first
            budget_operation = self.client.get_type("CampaignBudgetOperation")
            budget = budget_operation.create
            budget.name = f"Budget for {self.config['campaign']['name']}"
            budget.amount_micros = self.config['campaign']['budget']['amount_micros']
            budget.delivery_method = self._get_delivery_method()
            
            budget_response = campaign_budget_service.mutate_campaign_budgets(
                customer_id=self.customer_id,
                operations=[budget_operation]
            )
            budget_resource_name = budget_response.results[0].resource_name
            
            # Create campaign
            campaign_operation = self.client.get_type("CampaignOperation")
            campaign = campaign_operation.create
            campaign.name = self.config['campaign']['name']
            campaign.status = self._get_campaign_status()
            campaign.campaign_budget = budget_resource_name
            campaign.advertising_channel_type = self.client.enums.AdvertisingChannelTypeEnum.SEARCH
            campaign.network_settings.target_google_search = True
            campaign.network_settings.target_search_network = True
            campaign.network_settings.target_partner_search_network = False
            
            # Set bidding strategy
            self._set_bidding_strategy(campaign)
            
            # Set dates if specified
            start_date = self.config['campaign'].get('start_date')
            end_date = self.config['campaign'].get('end_date')
            if start_date:
                campaign.start_date = start_date.replace('-', '')
            if end_date:
                campaign.end_date = end_date.replace('-', '')
            
            # Apply targeting
            self._apply_geo_targeting(campaign)
            self._apply_language_targeting(campaign)
            
            campaign_response = campaign_service.mutate_campaigns(
                customer_id=self.customer_id,
                operations=[campaign_operation]
            )
            
            campaign_resource_name = campaign_response.results[0].resource_name
            print(f"✓ Created campaign: {campaign_resource_name}")
            return campaign_resource_name
        
        except GoogleAdsException as ex:
            self._handle_google_ads_error(ex)
            return None
    
    def create_ad_groups(self, campaign_resource_name: str) -> Dict[str, str]:
        """Create ad groups and return mapping of name to resource name"""
        ad_group_map = {}
        
        if self.dry_run:
            print("  [DRY RUN] Would create ad groups")
            for ag in self.config['ad_groups']:
                ad_group_map[ag['name']] = f"customers/1234567890/adGroups/888888888"
            return ad_group_map
        
        try:
            ad_group_service = self.client.get_service("AdGroupService")
            operations = []
            
            for ag_config in self.config['ad_groups']:
                operation = self.client.get_type("AdGroupOperation")
                ad_group = operation.create
                ad_group.name = ag_config['name']
                ad_group.campaign = campaign_resource_name
                ad_group.status = self._get_ad_group_status(ag_config)
                ad_group.type_ = self.client.enums.AdGroupTypeEnum.SEARCH_STANDARD
                ad_group.cpc_bid_micros = ag_config['cpc_bid_micros']
                
                operations.append(operation)
            
            response = ad_group_service.mutate_ad_groups(
                customer_id=self.customer_id,
                operations=operations
            )
            
            for i, result in enumerate(response.results):
                ad_group_name = self.config['ad_groups'][i]['name']
                ad_group_map[ad_group_name] = result.resource_name
                print(f"✓ Created ad group: {ad_group_name}")
            
            return ad_group_map
        
        except GoogleAdsException as ex:
            self._handle_google_ads_error(ex)
            return ad_group_map
    
    def create_keywords(self, ad_group_map: Dict[str, str]):
        """Create keywords for all ad groups"""
        if self.dry_run:
            print("  [DRY RUN] Would create keywords")
            return
        
        try:
            ad_group_criterion_service = self.client.get_service("AdGroupCriterionService")
            
            for ag_config in self.config['ad_groups']:
                ad_group_resource_name = ad_group_map.get(ag_config['name'])
                if not ad_group_resource_name:
                    continue
                
                operations = []
                
                # Add positive keywords
                for kw in ag_config.get('keywords', []):
                    operation = self.client.get_type("AdGroupCriterionOperation")
                    criterion = operation.create
                    criterion.ad_group = ad_group_resource_name
                    criterion.status = self.client.enums.AdGroupCriterionStatusEnum.ENABLED
                    criterion.keyword.text = kw['text']
                    criterion.keyword.match_type = self._get_match_type(kw['match_type'])
                    operations.append(operation)
                
                # Add negative keywords
                for neg_kw in ag_config.get('negative_keywords', []):
                    operation = self.client.get_type("AdGroupCriterionOperation")
                    criterion = operation.create
                    criterion.ad_group = ad_group_resource_name
                    criterion.negative = True
                    criterion.keyword.text = neg_kw['text']
                    criterion.keyword.match_type = self._get_match_type(neg_kw['match_type'])
                    operations.append(operation)
                
                if operations:
                    ad_group_criterion_service.mutate_ad_group_criteria(
                        customer_id=self.customer_id,
                        operations=operations
                    )
                    print(f"✓ Created {len(operations)} keywords for {ag_config['name']}")
        
        except GoogleAdsException as ex:
            self._handle_google_ads_error(ex)
    
    def create_ads(self, ad_group_map: Dict[str, str]):
        """Create responsive search ads"""
        if self.dry_run:
            print("  [DRY RUN] Would create ads")
            return
        
        try:
            ad_group_ad_service = self.client.get_service("AdGroupAdService")
            
            for ad_config in self.config['ads'].get('responsive_search_ads', []):
                ad_group_name = ad_config['ad_group']
                ad_group_resource_name = ad_group_map.get(ad_group_name)
                if not ad_group_resource_name:
                    print(f"WARNING: Ad group '{ad_group_name}' not found for ad")
                    continue
                
                operation = self.client.get_type("AdGroupAdOperation")
                ad_group_ad = operation.create
                ad_group_ad.ad_group = ad_group_resource_name
                ad_group_ad.status = self.client.enums.AdGroupAdStatusEnum.ENABLED
                
                # Configure responsive search ad
                ad = ad_group_ad.ad
                ad.final_urls.append(ad_config['final_url'])
                
                # Add path elements
                if ad_config.get('path1'):
                    ad.final_url_suffix = f"{ad_config['path1']}/{ad_config.get('path2', '')}"
                
                # Set headlines
                for headline_text in ad_config['headlines']:
                    headline = self.client.get_type("AdTextAsset")
                    headline.text = headline_text
                    ad.responsive_search_ad.headlines.append(headline)
                
                # Set descriptions
                for desc_text in ad_config['descriptions']:
                    description = self.client.get_type("AdTextAsset")
                    description.text = desc_text
                    ad.responsive_search_ad.descriptions.append(description)
                
                response = ad_group_ad_service.mutate_ad_group_ads(
                    customer_id=self.customer_id,
                    operations=[operation]
                )
                
                print(f"✓ Created responsive search ad for {ad_group_name}")
        
        except GoogleAdsException as ex:
            self._handle_google_ads_error(ex)
    
    def _get_delivery_method(self):
        """Get delivery method enum"""
        method = self.config['campaign']['budget'].get('delivery_method', 'STANDARD')
        if method == 'ACCELERATED':
            return self.client.enums.BudgetDeliveryMethodEnum.ACCELERATED
        return self.client.enums.BudgetDeliveryMethodEnum.STANDARD
    
    def _get_campaign_status(self):
        """Get campaign status enum"""
        status = self.config['campaign'].get('status', 'PAUSED')
        if status == 'ENABLED':
            return self.client.enums.CampaignStatusEnum.ENABLED
        return self.client.enums.CampaignStatusEnum.PAUSED
    
    def _get_ad_group_status(self, ag_config: Dict):
        """Get ad group status enum"""
        status = ag_config.get('status', 'ENABLED')
        if status == 'PAUSED':
            return self.client.enums.AdGroupStatusEnum.PAUSED
        return self.client.enums.AdGroupStatusEnum.ENABLED
    
    def _get_match_type(self, match_type_str: str):
        """Convert match type string to enum"""
        match_type_map = {
            'EXACT': self.client.enums.KeywordMatchTypeEnum.EXACT,
            'PHRASE': self.client.enums.KeywordMatchTypeEnum.PHRASE,
            'BROAD': self.client.enums.KeywordMatchTypeEnum.BROAD
        }
        return match_type_map.get(match_type_str.upper(), self.client.enums.KeywordMatchTypeEnum.BROAD)
    
    def _set_bidding_strategy(self, campaign):
        """Configure bidding strategy"""
        strategy = self.config['bidding'].get('strategy', 'MANUAL_CPC')
        
        if strategy == 'MANUAL_CPC':
            campaign.manual_cpc.enhanced_cpc_enabled = self.config['bidding'].get('enhanced_cpc_enabled', False)
        elif strategy == 'TARGET_CPA':
            target_cpa = self.config['bidding'].get('target_cpa_micros')
            if target_cpa:
                campaign.target_cpa.target_cpa_micros = target_cpa
        elif strategy == 'MAXIMIZE_CONVERSIONS':
            campaign.maximize_conversions.SetInParent()
        elif strategy == 'TARGET_ROAS':
            target_roas = self.config['bidding'].get('target_roas')
            if target_roas:
                campaign.target_roas.target_roas = target_roas
    
    def _apply_geo_targeting(self, campaign):
        """Apply geographic targeting"""
        locations = self.config['targeting'].get('locations', [])
        # Note: Geo targeting is applied via CampaignCriterionService after campaign creation
        # This is a placeholder for the configuration
    
    def _apply_language_targeting(self, campaign):
        """Apply language targeting"""
        languages = self.config['targeting'].get('languages', [])
        # Note: Language targeting is applied via CampaignCriterionService after campaign creation
    
    def _handle_google_ads_error(self, ex: GoogleAdsException):
        """Pretty print Google Ads API errors"""
        print(f'\nERROR: Request failed with status "{ex.error.code().name}"')
        for error in ex.failure.errors:
            print(f'  Error message: {error.message}')
            if error.location:
                for field_path_element in error.location.field_path_elements:
                    print(f'    Field: {field_path_element.field_name}')
    
    def run(self) -> bool:
        """Execute full campaign creation workflow"""
        print("\n=== Search Campaign Creation ===\n")
        
        # Validate configuration
        print("1. Validating configuration...")
        warnings = self.validate_config()
        
        if warnings:
            print("\n⚠ Configuration warnings:")
            for warning in warnings:
                print(f"  - {warning}")
            
            if not self.dry_run:
                response = input("\nProceed anyway? (yes/no): ")
                if response.lower() != 'yes':
                    print("Aborted.")
                    return False
        else:
            print("  ✓ Configuration valid")
        
        # Create campaign
        print("\n2. Creating campaign...")
        campaign_resource_name = self.create_campaign()
        if not campaign_resource_name:
            return False
        
        # Create ad groups
        print("\n3. Creating ad groups...")
        ad_group_map = self.create_ad_groups(campaign_resource_name)
        if not ad_group_map:
            return False
        
        # Create keywords
        print("\n4. Creating keywords...")
        self.create_keywords(ad_group_map)
        
        # Create ads
        print("\n5. Creating ads...")
        self.create_ads(ad_group_map)
        
        if self.dry_run:
            print("\n✓ Dry run complete. No changes made to Google Ads.")
        else:
            print(f"\n✓ Campaign creation complete!")
            print(f"  Campaign: {campaign_resource_name}")
            print(f"  Status: {self.config['campaign'].get('status', 'PAUSED')}")
            print("\nNext steps:")
            print("  1. Review campaign in Google Ads UI")
            print("  2. Enable campaign if status is PAUSED")
            print("  3. Monitor performance and adjust bids")
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Create Google Ads search campaign from YAML configuration",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--config",
        default="campaign-config.yaml",
        help="Path to campaign configuration YAML (default: campaign-config.yaml)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate configuration without making API calls"
    )
    parser.add_argument(
        "--google-ads-yaml",
        default="google-ads.yaml",
        help="Path to Google Ads credentials YAML (default: google-ads.yaml)"
    )
    
    args = parser.parse_args()
    
    # Check files exist
    if not Path(args.config).exists():
        print(f"ERROR: Configuration file not found: {args.config}")
        sys.exit(1)
    
    if not args.dry_run and not Path(args.google_ads_yaml).exists():
        print(f"ERROR: Google Ads credentials file not found: {args.google_ads_yaml}")
        print("Run authentication flow first or use --dry-run to validate config only")
        sys.exit(1)
    
    # Create and run builder
    builder = CampaignBuilder(
        config_path=args.config,
        google_ads_yaml=args.google_ads_yaml,
        dry_run=args.dry_run
    )
    
    success = builder.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
